

# -*- coding: utf-8 -*-
"""Repair Part line with controlled Odoo Stock issue/return."""

import json
import math

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tools.float_utils import float_compare

from .common import _REPAIR_INTERNAL_TOKEN, require_repair_user

try:
    from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
except Exception:
    _LEDGER_CREATE_TOKEN = None


class FleetOneRepairPart(models.Model):
    _name = "fleetone.repair.part"
    _description = "FleetOne Repair Part"
    _order = "id"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, ondelete="cascade", index=True)
    job_id = fields.Many2one("fleetone.repair.job", required=True, ondelete="cascade", domain="[('repair_order_id','=',repair_order_id)]")
    company_id = fields.Many2one(related="repair_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="repair_order_id.vehicle_id", store=True, readonly=True, index=True)
    part_id = fields.Many2one("fleetone.part", required=True, ondelete="restrict", domain="[('state','=','active')]")
    product_id = fields.Many2one(related="part_id.product_id", store=True, readonly=True)
    uom_id = fields.Many2one(related="part_id.uom_id", store=True, readonly=True, string='Quantity Unit of Measure')
    source_location_id = fields.Many2one(
        "stock.location", ondelete="restrict",
        domain="[('usage','=','internal'),('fleetone_inventory_enabled','=',True)]",
    )
    available_quantity = fields.Float(
        string="Available", compute="_compute_inventory_snapshot", digits="Product Unit"
    )
    inventory_average_cost = fields.Float(
        string="Inventory Avg. Cost", compute="_compute_inventory_snapshot", digits="Product Price"
    )
    quantity = fields.Float(required=True, default=1.0, digits="Product Unit")
    unit_cost = fields.Monetary(currency_field="currency_id", required=True, default=0.0)
    subtotal = fields.Monetary(compute="_compute_subtotal", store=True, currency_field="currency_id")
    currency_id = fields.Many2one(related="repair_order_id.currency_id", store=True, readonly=True)
    from_vendor = fields.Boolean(string="Direct from Vendor")
    vendor_id = fields.Many2one("fleetone.vendor", ondelete="restrict", domain="[('active','=',True),('is_parts_supplier','=',True)]")
    warranty_part = fields.Boolean()
    warranty_snapshot_version = fields.Char(readonly=True, copy=False, string="Warranty Snapshot Version")
    warranty_days_snapshot = fields.Integer(readonly=True, copy=False, string="Warranty Days at Installation")
    warranty_distance_snapshot = fields.Float(readonly=True, copy=False, digits=(16, 2), string="Warranty Distance at Installation")
    warranty_hours_snapshot = fields.Float(readonly=True, copy=False, digits=(16, 2), string="Warranty Hours at Installation")
    warranty_guidance_snapshot = fields.Text(readonly=True, copy=False, string="Warranty Terms at Installation")
    warranty_install_date = fields.Date(readonly=True, copy=False, string="Part Installation Date")
    warranty_install_odometer = fields.Float(readonly=True, copy=False, digits=(16, 2), string="Installation Odometer")
    warranty_install_hours = fields.Float(readonly=True, copy=False, digits=(16, 2), string="Installation Hours")
    warranty_state = fields.Selection(
        [
            ("none", "No Warranty"),
            ("no_history", "No Prior Replacement"),
            ("active", "Potentially In Warranty"),
            ("expired", "Warranty Expired"),
            ("review", "Review Evidence"),
        ],
        string="Warranty Check",
        compute="_compute_warranty_evidence",
    )
    warranty_reference_line_id = fields.Many2one(
        "fleetone.repair.part",
        string="Prior Replacement",
        compute="_compute_warranty_evidence",
    )
    warranty_elapsed_days = fields.Integer(compute="_compute_warranty_evidence")
    warranty_distance_used = fields.Float(compute="_compute_warranty_evidence", digits=(16, 2))
    warranty_hours_used = fields.Float(compute="_compute_warranty_evidence", digits=(16, 2))
    warranty_message = fields.Text(compute="_compute_warranty_evidence")
    state = fields.Selection(
        [("draft", "Draft"), ("pending_issue", "Pending Issue"), ("issued", "Issued"), ("pending_return", "Pending Return"), ("returned", "Returned"), ("cancelled", "Cancelled")],
        default="draft", required=True, copy=False, index=True,
    )
    picking_id = fields.Many2one("stock.picking", readonly=True, copy=False, ondelete="restrict")
    stock_move_id = fields.Many2one("stock.move", readonly=True, copy=False, ondelete="restrict")
    note = fields.Text()
    part_date = fields.Date(default=fields.Date.context_today)
    description_snapshot = fields.Char()
    serial_reference = fields.Char(string="Serial / Lot Reference")
    freight_cost = fields.Monetary(currency_field="currency_id", default=0.0)
    markup_percent = fields.Float(default=0.0)
    taxable = fields.Boolean(default=True)
    inventory_cost = fields.Monetary(compute="_compute_subtotal", store=True, currency_field="currency_id")
    charge_amount = fields.Monetary(compute="_compute_subtotal", store=True, currency_field="currency_id")

    def _vendor_audit_values(self):
        self.ensure_one()
        return {"line_id": self.id, "repair_order_id": self.repair_order_id.id, "job_id": self.job_id.id, "part_id": self.part_id.id, "quantity": self.quantity,
                "unit_cost": self.unit_cost, "vendor_id": self.vendor_id.id, "freight_cost": self.freight_cost,
                "markup_percent": self.markup_percent, "taxable": self.taxable, "state": self.state}

    def _audit_vendor_change(self, event, before=None, after=None):
        from .common import _REPAIR_EVIDENCE_TOKEN
        for line in self:
            self.env["fleetone.repair.part.transaction"].with_context(_fleetone_repair_evidence_token=_REPAIR_EVIDENCE_TOKEN).create({
                "name": self.env["ir.sequence"].next_by_code("fleetone.repair.part.transaction") or "New",
                "repair_order_id": line.repair_order_id.id, "part_line_id": line.id, "job_id": line.job_id.id,
                "company_id": line.company_id.id, "vehicle_id": line.vehicle_id.id,
                "transaction_date": fields.Datetime.now(), "transaction_type": event, "part_id": line.part_id.id,
                "quantity": 0, "unit_cost": line.unit_cost, "amount": 0, "currency_id": line.currency_id.id,
                "vendor_id": line.vendor_id.id, "user_id": self.env.user.id,
                "before_values": json.dumps(before or {}, default=str), "after_values": json.dumps(after or {}, default=str)})

    def _lock_part(self):
        self.mapped("repair_order_id")._lock_repair()
        self.invalidate_recordset()
        if any(line.repair_order_id.state in ("closed", "cancelled") for line in self):
            raise AccessError(_("Reopen the Repair Order before changing stock evidence."))

    def action_reissue_returned(self):
        require_repair_user(self.env)
        self._lock_part()
        for line in self:
            if line.state != "returned":
                raise UserError(_("Only a Returned part can create a new reissue line."))
            values = {"repair_order_id": line.repair_order_id.id, "job_id": line.job_id.id,
                      "part_id": line.part_id.id, "quantity": line.quantity, "unit_cost": line.unit_cost,
                      "source_location_id": line.source_location_id.id, "from_vendor": line.from_vendor,
                      "vendor_id": line.vendor_id.id, "freight_cost": line.freight_cost,
                      "markup_percent": line.markup_percent, "taxable": line.taxable, "warranty_part": line.warranty_part,
                      "note": _("Reissue after return of line %s") % line.id}
            new = self.create(values)
            return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": new.id, "view_mode": "form"}



    def copy(self, default=None):
        self.ensure_one()
        values = self.copy_data(default or {})[0]
        for key in list(values):
            if key in {"state", "picking_id", "stock_move_id"} or (key.startswith("warranty_") and key != "warranty_part"):
                values.pop(key)
        return self.create(values)

    @api.depends(
        "part_id", "vehicle_id", "repair_order_id.open_date",
        "repair_order_id.odometer_snapshot", "repair_order_id.hour_snapshot",
        "warranty_days_snapshot", "warranty_distance_snapshot", "warranty_hours_snapshot",
    )
    def _compute_warranty_evidence(self):
        PartLine = self.env["fleetone.repair.part"]
        for record in self:
            record.warranty_state = "none"
            record.warranty_reference_line_id = False
            record.warranty_elapsed_days = 0
            record.warranty_distance_used = 0.0
            record.warranty_hours_used = 0.0
            record.warranty_message = False

            part = record.part_id
            order = record.repair_order_id
            if not part or not order:
                continue

            previous = PartLine.search(
                [
                    ("id", "!=", record.id),
                    ("part_id", "=", part.id),
                    ("vehicle_id", "=", order.vehicle_id.id),
                    ("state", "=", "issued"),
                    ("repair_order_id.state", "=", "closed"),
                ],
                order="repair_order_id desc, id desc",
                limit=1,
            )
            if not previous:
                if part.warranty_days or part.warranty_distance or part.warranty_hours:
                    record.warranty_state = "no_history"
                    record.warranty_message = _("No prior closed Repair replacement was found for this Unit and Part.")
                else:
                    record.warranty_message = _("This Part has no configured warranty limits.")
                continue

            record.warranty_reference_line_id = previous
            # New lines always own an immutable terms snapshot. The fallback is
            # only for pre-upgrade evidence if migration has not run yet.
            days_limit = previous.warranty_days_snapshot
            distance_limit = previous.warranty_distance_snapshot
            hours_limit = previous.warranty_hours_snapshot
            legacy_fallback = not previous.warranty_snapshot_version
            if legacy_fallback:
                days_limit = previous.part_id.warranty_days or 0
                distance_limit = previous.part_id.warranty_distance or 0.0
                hours_limit = previous.part_id.warranty_hours or 0.0

            if not (days_limit or distance_limit or hours_limit):
                record.warranty_message = _("The prior replacement has no warranty limits in its installation snapshot.")
                continue

            previous_order = previous.repair_order_id
            previous_date = previous.warranty_install_date or fields.Date.to_date(previous_order.close_date or previous_order.open_date)
            current_date = fields.Date.to_date(order.open_date or fields.Datetime.now())
            checks = []
            evidence_missing = False

            if days_limit:
                if previous_date and current_date:
                    elapsed_days = max((current_date - previous_date).days, 0)
                    record.warranty_elapsed_days = elapsed_days
                    checks.append(elapsed_days <= days_limit)
                else:
                    evidence_missing = True

            if distance_limit:
                old_distance = previous.warranty_install_odometer
                new_distance = order.odometer_snapshot
                if new_distance < old_distance:
                    evidence_missing = True
                else:
                    distance_used = max(new_distance - old_distance, 0.0)
                    record.warranty_distance_used = distance_used
                    checks.append(distance_used <= distance_limit)

            if hours_limit:
                old_hours = previous.warranty_install_hours
                new_hours = order.hour_snapshot
                if new_hours < old_hours:
                    evidence_missing = True
                else:
                    hours_used = max(new_hours - old_hours, 0.0)
                    record.warranty_hours_used = hours_used
                    checks.append(hours_used <= hours_limit)

            suffix = _(" (legacy terms fallback; upgrade migration should snapshot this line)") if legacy_fallback else ""
            if checks and not all(checks):
                record.warranty_state = "expired"
                record.warranty_message = _(
                    "Prior replacement exists, but at least one snapshotted warranty limit has been exceeded."
                ) + suffix
            elif evidence_missing:
                record.warranty_state = "review"
                record.warranty_message = _(
                    "Prior replacement exists and warranty may still apply, but meter/date evidence is incomplete. Review before replacement."
                ) + suffix
            else:
                record.warranty_state = "active"
                record.warranty_message = _(
                    "Potential warranty coverage detected from the prior replacement's installation terms snapshot. Review supplier/manufacturer terms before issuing the Part."
                ) + suffix

    @api.onchange("part_id", "repair_order_id")
    def _onchange_warranty_evidence(self):
        for record in self:
            record._compute_warranty_evidence()
            if record.warranty_state in ("active", "review"):
                return {
                    "warning": {
                        "title": _("Warranty Review Recommended"),
                        "message": record.warranty_message,
                    }
                }

    def action_check_warranty(self):
        self.ensure_one()
        self._compute_warranty_evidence()
        notification_type = "warning" if self.warranty_state in ("active", "review") else "info"
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Part Warranty Check"),
                "message": self.warranty_message or _("No warranty evidence is available."),
                "type": notification_type,
                "sticky": self.warranty_state in ("active", "review"),
            },
        }

    def action_open_prior_warranty_repair(self):
        self.ensure_one()
        self._compute_warranty_evidence()
        if not self.warranty_reference_line_id:
            raise UserError(_("No prior warranty-reference Repair Part line is available."))
        order = self.warranty_reference_line_id.repair_order_id
        return {
            "type": "ir.actions.act_window",
            "name": _("Prior Repair Order"),
            "res_model": "fleetone.repair.order",
            "res_id": order.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model
    def _prepare_warranty_terms_snapshot(self, values):
        vals = dict(values)
        if vals.get("part_id") and not vals.get("warranty_snapshot_version"):
            part = self.env["fleetone.part"].browse(vals["part_id"]).exists()
            if part:
                vals.setdefault("warranty_snapshot_version", "v1")
                vals.setdefault("warranty_days_snapshot", part.warranty_days or 0)
                vals.setdefault("warranty_distance_snapshot", part.warranty_distance or 0.0)
                vals.setdefault("warranty_hours_snapshot", part.warranty_hours or 0.0)
                vals.setdefault("warranty_guidance_snapshot", part.warranty_note or False)
        return vals

    def _ensure_warranty_install_snapshot(self):
        for rec in self:
            values = {}
            if not rec.warranty_snapshot_version:
                values.update({
                    "warranty_snapshot_version": "v1",
                    "warranty_days_snapshot": rec.part_id.warranty_days or 0,
                    "warranty_distance_snapshot": rec.part_id.warranty_distance or 0.0,
                    "warranty_hours_snapshot": rec.part_id.warranty_hours or 0.0,
                    "warranty_guidance_snapshot": rec.part_id.warranty_note or False,
                })
            if not rec.warranty_install_date:
                values["warranty_install_date"] = fields.Date.context_today(rec)
                values["warranty_install_odometer"] = rec.repair_order_id.odometer_snapshot or 0.0
                values["warranty_install_hours"] = rec.repair_order_id.hour_snapshot or 0.0
            if values:
                rec.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(values)
        return True

    @api.depends("part_id", "source_location_id", "company_id")
    def _compute_inventory_snapshot(self):
        Inventory = self.env["fleetone.inventory.master"]
        for rec in self:
            inventory = Inventory.search([
                ("company_id", "=", rec.company_id.id),
                ("part_id", "=", rec.part_id.id),
                ("location_id", "=", rec.source_location_id.id),
                ("active", "=", True),
            ], limit=1) if rec.company_id and rec.part_id and rec.source_location_id else Inventory.browse()
            rec.available_quantity = inventory.available_quantity if inventory else 0.0
            rec.inventory_average_cost = inventory.average_cost if inventory else 0.0

    @api.onchange("from_vendor", "job_id")
    def _onchange_from_vendor(self):
        for rec in self:
            if rec.from_vendor:
                rec.source_location_id = False
            else:
                operational = rec.job_id.repair_location_id or rec.repair_order_id.location_id
                location = operational._get_inventory_source_location(required=False) if operational else rec.company_id.fleetone_default_inventory_location_id
                if location and location.active and location.usage == "internal" and location.fleetone_inventory_enabled:
                    rec.source_location_id = location

    @api.onchange("part_id", "source_location_id")
    def _onchange_inventory_cost(self):
        for rec in self:
            rec._compute_inventory_snapshot()
            if rec.part_id and rec.source_location_id and not rec.unit_cost:
                rec.unit_cost = rec.inventory_average_cost

    @api.depends("quantity", "unit_cost", "state", "freight_cost", "markup_percent")
    def _compute_subtotal(self):
        for rec in self:
            net = rec.state not in ("returned", "cancelled")
            rec.inventory_cost = rec.quantity * rec.unit_cost if net else 0.0
            rec.subtotal = rec.inventory_cost + (rec.freight_cost if net else 0.0)
            rec.charge_amount = rec.subtotal * (1.0 + rec.markup_percent / 100.0)

    @api.model_create_multi
    def create(self, vals_list):
        require_repair_user(self.env)
        normalized = []
        for source in vals_list:
            if source.get("state", "draft") != "draft" or {"picking_id", "stock_move_id", "warranty_snapshot_version", "warranty_days_snapshot", "warranty_distance_snapshot", "warranty_hours_snapshot", "warranty_guidance_snapshot", "warranty_install_date", "warranty_install_odometer", "warranty_install_hours"}.intersection(source):
                raise AccessError(_("Part stock and installation evidence must come from owner workflows."))
            vals = self._prepare_warranty_terms_snapshot(source)
            job = self.env["fleetone.repair.job"].browse(vals.get("job_id")).exists()
            if job:
                vals.setdefault("repair_order_id", job.repair_order_id.id)
                if vals.get("from_vendor"):
                    vals.setdefault("vendor_id", job.vendor_id.id or job.repair_order_id.vendor_id.id or False)
                elif "source_location_id" not in vals:
                    operational = job.repair_location_id or job.repair_order_id.location_id
                    if operational:
                        vals["source_location_id"] = operational._get_inventory_source_location(required=True).id
                    else:
                        vals["source_location_id"] = job.company_id.fleetone_default_inventory_location_id.id or False
            part = self.env["fleetone.part"].browse(vals.get("part_id")).exists()
            vals.setdefault("description_snapshot", part.display_name if part else False)
            if "unit_cost" not in vals and part and vals.get("source_location_id"):
                profile = self.env["fleetone.inventory.master"].search([
                    ("part_id", "=", part.id), ("location_id", "=", vals["source_location_id"]),
                    ("company_id", "=", part.company_id.id)], limit=1)
                if profile:
                    vals["unit_cost"] = profile.average_cost
            order = self.env["fleetone.repair.order"].browse(vals.get("repair_order_id")).exists()
            if order.state in ("closed", "cancelled"):
                raise AccessError(_("Reopen the Repair Order before adding parts."))
            normalized.append(vals)
        records = super().create(normalized)
        records._validate_part()
        for rec in records:
            if rec.from_vendor:
                rec._audit_vendor_change("vendor_added", after=rec._vendor_audit_values())
            rec.repair_order_id._log_update("edited", _("Part line created: %s") % rec.id)
        return records

    def write(self, vals):
        internal = self.env.context.get("_fleetone_repair_internal_token") is _REPAIR_INTERNAL_TOKEN
        if not internal:
            require_repair_user(self.env)
            if "repair_order_id" in vals and any(vals["repair_order_id"] != line.repair_order_id.id for line in self):
                raise AccessError(_("Part lines cannot be moved to another Repair Order."))
            warranty_snapshot_fields = {
                "warranty_snapshot_version", "warranty_days_snapshot", "warranty_distance_snapshot",
                "warranty_hours_snapshot", "warranty_guidance_snapshot", "warranty_install_date",
                "warranty_install_odometer", "warranty_install_hours",
            }
            if "state" in vals or {"picking_id", "stock_move_id"}.intersection(vals) or warranty_snapshot_fields.intersection(vals):
                raise AccessError(_("Part state, Stock evidence, and warranty installation snapshots are workflow-controlled."))
            if any(rec.state != "draft" for rec in self):
                raise AccessError(_("Non-Draft Repair Part evidence is workflow-controlled and immutable."))
            if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
                raise AccessError(_("Parts on Closed/Cancelled Repair Orders are immutable."))
        before = {rec.id: rec._vendor_audit_values() for rec in self} if not internal else {}
        result = super().write(vals)
        self._validate_part()
        if not internal:
            for rec in self:
                if rec.from_vendor or before[rec.id]["vendor_id"]:
                    rec._audit_vendor_change("vendor_changed", before=before[rec.id], after=rec._vendor_audit_values())
                rec.repair_order_id._log_update("edited", _("Part line %s updated: %s") % (rec.id, vals))
        return result

    def unlink(self):
        require_repair_user(self.env)
        if any(rec.state != "draft" or rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Only Draft Part lines on active Repair Orders can be deleted."))
        for rec in self:
            if rec.from_vendor:
                rec._audit_vendor_change("vendor_removed", before=rec._vendor_audit_values())
            rec.repair_order_id._log_update("edited", _("Part line removed: %s") % rec.id)
        return super().unlink()

    @api.constrains("part_id", "source_location_id", "quantity", "unit_cost", "job_id", "vendor_id", "from_vendor", "freight_cost", "markup_percent")
    def _validate_part(self):
        for rec in self:
            if any(not math.isfinite(v) or v < 0 for v in (rec.freight_cost, rec.markup_percent, rec.unit_cost, rec.quantity)):
                raise ValidationError(_("Freight and markup cannot be negative."))
            if rec.job_id.repair_order_id != rec.repair_order_id:
                raise ValidationError(_("Part Job must belong to the same Repair Order."))
            if rec.part_id.company_id != rec.company_id or rec.part_id.state != "active":
                raise ValidationError(_("Part must be Active and belong to the Repair Order company."))
            if rec.quantity <= 0:
                raise ValidationError(_("Part Quantity must be greater than zero."))
            if rec.unit_cost < 0:
                raise ValidationError(_("Part Unit Cost cannot be negative."))
            if not rec.from_vendor:
                if not rec.source_location_id:
                    raise ValidationError(_("Part Source Location is required for Stock-issued Parts."))
                if not rec.source_location_id.active or rec.source_location_id.usage != "internal":
                    raise ValidationError(_("Part Source Location must be an active internal Stock Location."))
                if rec.source_location_id.company_id and rec.source_location_id.company_id != rec.company_id:
                    raise ValidationError(_("Part Source Location must belong to the Repair Order company."))
                if not rec.source_location_id.fleetone_inventory_enabled:
                    raise ValidationError(_("Enable FleetOne Inventory on the Part Source Location."))
            if rec.from_vendor and not rec.vendor_id:
                raise ValidationError(_("Vendor is required when Direct from Vendor is selected."))
            if rec.vendor_id and (rec.vendor_id.company_id != rec.company_id or not rec.vendor_id.is_parts_supplier):
                raise ValidationError(_("Part Vendor must be a company-compatible Parts Supplier."))

    def _destination_location(self):
        self.ensure_one()
        location = self.company_id.fleetone_repair_consumption_location_id
        if not location:
            raise UserError(_("Configure FleetOne Repair Consumption Location in Settings."))
        if not location.active or location.usage != "inventory":
            raise UserError(_("Repair Consumption Location must be an active Inventory/Loss location."))
        if location.company_id and location.company_id != self.company_id:
            raise UserError(_("Repair Consumption Location must be shared or belong to the Repair Order company."))
        return location

    def _warehouse(self):
        self.ensure_one()
        warehouse = self.source_location_id.warehouse_id or self.company_id.fleetone_inventory_default_warehouse_id
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search([("company_id", "=", self.company_id.id)], limit=1)
        if not warehouse:
            raise UserError(_("No Stock Warehouse is available for this company."))
        return warehouse

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({"state": state, **extra})

    def action_issue(self):
        require_repair_user(self.env)
        self._lock_part()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Part lines can be issued."))
            rec._validate_part()
            if rec.from_vendor:
                rec._ensure_warranty_install_snapshot()
                rec._create_part_transaction("vendor_issue", rec.quantity)
                rec._set_state("issued")
                rec.repair_order_id._log_update("part_issued", _("Vendor Part %s issued.") % rec.part_id.display_name)
                continue

            rec._compute_inventory_snapshot()
            if rec.quantity > rec.available_quantity:
                raise UserError(
                    _("Not enough available stock for %s. Requested: %s, Available: %s")
                    % (rec.part_id.display_name, rec.quantity, rec.available_quantity)
                )
            destination = rec._destination_location()
            warehouse = rec._warehouse()
            picking = self.env["stock.picking"].create({
                "picking_type_id": warehouse.out_type_id.id,
                "location_id": rec.source_location_id.id,
                "location_dest_id": destination.id,
                "origin": rec.repair_order_id.name,
            })
            move = self.env["stock.move"].create({
                "name": rec.part_id.display_name,
                "product_id": rec.product_id.id,
                "product_uom_qty": rec.quantity,
                "product_uom": rec.uom_id.id,
                "picking_id": picking.id,
                "location_id": rec.source_location_id.id,
                "location_dest_id": destination.id,
                "price_unit": rec.unit_cost,
                "fleetone_part_id": rec.part_id.id,
                "fleetone_vehicle_id": rec.vehicle_id.id,
            })
            picking.action_confirm()
            picking.action_assign()
            rec._set_state("pending_issue", picking_id=picking.id, stock_move_id=move.id)
            rec.repair_order_id._log_update(
                "part_issued",
                _("Stock issue prepared for Part %s; validate Picking %s, then Sync Issue.")
                % (rec.part_id.display_name, picking.name),
            )
            return {"type": "ir.actions.act_window", "res_model": "stock.picking",
                    "res_id": picking.id, "view_mode": "form", "target": "current"}
        return True

    def action_sync_issue(self):
        require_repair_user(self.env)
        self._lock_part()
        for rec in self:
            if rec.state != "pending_issue":
                raise UserError(_("Sync Issue is only available for a Pending Stock Issue."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("Linked Stock Picking must be Done first."))
            move = rec.stock_move_id or rec.picking_id.move_ids.filtered(lambda m: m.product_id == rec.product_id)[:1]
            rec._finalize_stock_issue(rec.picking_id, move)
        return True

    def _finalize_stock_issue(self, picking, move):
        self.ensure_one()
        if self.state == "issued":
            return True
        self._ensure_warranty_install_snapshot()
        if not move or move.state != "done" or float_compare(move.quantity, self.quantity, precision_rounding=self.uom_id.rounding) != 0:
            raise UserError(_("Completed Stock Move must issue the full requested part quantity."))
        actual = move.quantity
        lots = move.move_line_ids.mapped("lot_id").mapped("name")
        if lots:
            self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({"serial_reference": ", ".join(lots)})
        self._create_inventory_ledger(-actual, picking, move, picking.location_id, picking.location_dest_id)
        self._create_part_transaction("issue", actual, picking, move)
        self._set_state("issued", picking_id=picking.id, stock_move_id=move.id if move else False)
        self.repair_order_id._log_update("part_issued", _("Part %s issued from Stock.") % self.part_id.display_name)
        return True

    def _create_inventory_ledger(self, signed_quantity, picking, move, location_from, location_to):
        if _LEDGER_CREATE_TOKEN is None:
            raise UserError(_("Inventory ledger owner capability is unavailable."))
        self._compute_inventory_snapshot()
        profile = self.env["fleetone.inventory.master"].search([
            ("part_id", "=", self.part_id.id), ("location_id", "=", self.source_location_id.id),
            ("company_id", "=", self.company_id.id)], limit=1)
        if not profile:
            raise UserError(_("A canonical Inventory Master profile is required for stock evidence."))
        profile._lock_cost_profile()
        on_hand = profile.quantity_on_hand
        old_cost = profile.average_cost
        tx_model = self.env["fleetone.inventory.transaction"]
        if tx_model.search_count([
            ("source_model", "=", self._name),
            ("source_res_id", "=", self.id),
            ("part_id", "=", self.part_id.id),
            ("stock_move_id", "=", move.id if move else False),
        ]):
            return True
        new_cost = old_cost
        if signed_quantity > 0:
            from odoo.addons.fleetone_inventory.models.inventory_master import _INVENTORY_MASTER_OWNER_TOKEN
            new_cost = profile._weighted_cost_after_receipt(max(on_hand - signed_quantity, 0.0), old_cost, signed_quantity, self.unit_cost)
            profile.apply_controlled_average_cost(new_cost, max(on_hand, 0.0), _INVENTORY_MASTER_OWNER_TOKEN)
        tx_model.create_from_owner({
            "company_id": self.company_id.id,
            "transaction_date": fields.Datetime.now(),
            "transaction_type": "repair",
            "part_id": self.part_id.id,
            "location_from_id": location_from.id if location_from else False,
            "location_to_id": location_to.id if location_to else False,
            "quantity": signed_quantity,
            "quantity_before": on_hand - signed_quantity,
            "quantity_after": on_hand,
            "unit_cost": self.unit_cost,
            "cost_before": old_cost,
            "cost_after": new_cost,
            "vehicle_id": self.vehicle_id.id,
            "picking_id": picking.id if picking else False,
            "stock_move_id": move.id if move else False,
            "source_model": self._name,
            "source_res_id": self.id,
            "source_reference": self.repair_order_id.name,
        }, _LEDGER_CREATE_TOKEN)
        return True

    def action_return(self):
        require_repair_user(self.env)
        self._lock_part()
        for rec in self:
            if rec.state != "issued":
                raise UserError(_("Only Issued Parts can be returned."))
            if rec.from_vendor:
                rec._create_part_transaction("vendor_return", -rec.quantity)
                rec._set_state("returned")
                rec.repair_order_id._log_update("part_returned", _("Vendor Part %s returned.") % rec.part_id.display_name)
                continue

            evidence = self.env["fleetone.repair.part.transaction"].search([
                ("part_line_id", "=", rec.id), ("transaction_type", "=", "issue")], order="id desc", limit=1)
            original_move = evidence.stock_move_id
            if not original_move or original_move.state != "done":
                raise UserError(_("A completed original issue move is required to return stock."))
            consumption = rec._destination_location()
            warehouse = rec._warehouse()
            picking = self.env["stock.picking"].create({
                "picking_type_id": warehouse.in_type_id.id,
                "location_id": consumption.id,
                "location_dest_id": rec.source_location_id.id,
                "origin": rec.repair_order_id.name,
            })
            move = self.env["stock.move"].create({
                "name": _("Return %s") % rec.part_id.display_name,
                "origin_returned_move_id": original_move.id,
                "product_id": rec.product_id.id,
                "product_uom_qty": rec.quantity,
                "product_uom": rec.uom_id.id,
                "picking_id": picking.id,
                "location_id": consumption.id,
                "location_dest_id": rec.source_location_id.id,
                "price_unit": rec.unit_cost,
                "fleetone_part_id": rec.part_id.id,
                "fleetone_vehicle_id": rec.vehicle_id.id,
            })
            picking.action_confirm()
            picking.action_assign()
            rec._set_state("pending_return", picking_id=picking.id, stock_move_id=move.id)
            rec.repair_order_id._log_update(
                "part_returned",
                _("Stock return prepared for Part %s; validate Picking %s, then Sync Return.")
                % (rec.part_id.display_name, picking.name),
            )
            return {"type": "ir.actions.act_window", "res_model": "stock.picking",
                    "res_id": picking.id, "view_mode": "form", "target": "current"}
        return True

    def action_sync_return(self):
        require_repair_user(self.env)
        self._lock_part()
        for rec in self:
            if rec.state != "pending_return":
                raise UserError(_("Sync Return is only available for a Pending Stock Return."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("Linked Return Picking must be Done first."))
            move = rec.stock_move_id or rec.picking_id.move_ids.filtered(lambda m: m.product_id == rec.product_id)[:1]
            if not move or move.state != "done" or float_compare(move.quantity, rec.quantity, precision_rounding=rec.uom_id.rounding) != 0:
                raise UserError(_("Stock Return must return the full issued quantity."))
            issued_lots = move.origin_returned_move_id.move_line_ids.mapped("lot_id")
            if issued_lots and set(move.move_line_ids.mapped("lot_id").ids) != set(issued_lots.ids):
                raise UserError(_("Return the exact lots/serials recorded by the original issue."))
            rec._create_inventory_ledger(rec.quantity, rec.picking_id, move, rec.picking_id.location_id, rec.source_location_id)
            rec._create_part_transaction("return", -rec.quantity, rec.picking_id, move)
            rec._set_state("returned")
            rec.repair_order_id._log_update("part_returned", _("Part %s returned to Stock.") % rec.part_id.display_name)
        return True

    def action_cancel_pending_stock(self):
        """Safely unwind a prepared Picking that has not been validated."""
        require_repair_user(self.env)
        self._lock_part()
        for rec in self:
            if rec.state not in ("pending_issue", "pending_return"):
                raise UserError(_("Only a Pending Issue/Return can be reset."))
            if rec.picking_id and rec.picking_id.state == "done":
                raise UserError(_("A Done Stock Picking cannot be reset; use Sync Issue/Return first."))
            if rec.picking_id and rec.picking_id.state != "cancel":
                rec.picking_id.action_cancel()
            previous = rec.state
            fallback = "draft" if previous == "pending_issue" else "issued"
            rec._set_state(fallback, picking_id=False, stock_move_id=False)
            rec.repair_order_id._log_update(
                "edited",
                _("Pending Stock %s cancelled for Part %s.")
                % ("issue" if previous == "pending_issue" else "return", rec.part_id.display_name),
            )
        return True

    def action_cancel_line(self):
        require_repair_user(self.env)
        self._lock_part()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Part lines can be cancelled."))
            rec._set_state("cancelled")
        return True

    def _create_part_transaction(self, transaction_type, quantity, picking=False, move=False):
        self.ensure_one()
        return self.env["fleetone.repair.part.transaction"]._create_from_part_line(
            self, transaction_type, quantity, picking, move
        )

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"}


