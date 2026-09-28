
# -*- coding: utf-8 -*-
"""FleetWise-style Supplies Inventory Transaction header and posting workflow.

FleetWise Version 6 describes Supplies as a non-Repair-Order issue of inventory
parts to an employee: select employee/location, select parts, then post to reduce
inventory. Odoo Stock remains the physical quantity authority; this model owns
the business document, authorization, recipient context and immutable evidence.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
from odoo.addons.fleetone_inventory.models.inventory_master import (
    _INVENTORY_MASTER_OWNER_TOKEN,
)

from .common import _SUPPLIES_INTERNAL_TOKEN, _SUPPLIES_STOCK_LINK_TOKEN


class FleetOneSuppliesTransaction(models.Model):
    _name = "fleetone.supplies.tx"
    _description = "FleetOne Supplies Issue"
    _inherit = ["fleetone.inventory.document.mixin", "fleetone.supplies.access.mixin"]
    _order = "transaction_date desc, id desc"

    _inventory_sequence_code = "fleetone.supplies.tx"

    source_location_id = fields.Many2one(
        "stock.location",
        string="Issue From",
        required=True,
        default=lambda self: self._default_source_location(),
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, company_id))]",
    )
    consumption_location_id = fields.Many2one(
        "stock.location",
        string="Consumption Location",
        required=True,
        default=lambda self: self._default_consumption_location(),
        ondelete="restrict",
        tracking=True,
        domain="[('usage', '=', 'inventory'), ('company_id', 'in', (False, company_id))]",
        help="Virtual Inventory/Loss location used as the Odoo Stock destination for consumed supplies.",
    )
    recipient_id = fields.Many2one(
        "fleetone.driver",
        string="Issued To Employee / Driver",
        required=True,
        ondelete="restrict",
        tracking=True,
        index=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('state', '=', 'active')]",
        help="FleetOne Employee / Driver Master receiving the supplies. A linked Odoo HR Employee is optional.",
    )
    employee_id = fields.Many2one(
        "hr.employee",
        string="HR Employee",
        related="recipient_id.employee_id",
        store=True,
        readonly=True,
        groups="hr.group_hr_user",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit / Vehicle",
        ondelete="set null",
        tracking=True,
        index=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
        help="Optional Unit context. Supplies remain employee issues and do not create a Repair Order.",
    )
    department_id = fields.Many2one(
        "fleetone.department",
        string="FleetOne Department",
        tracking=True,
        index=True,
        domain="[('company_id', 'in', (False, company_id)), ('active', '=', True)]",
    )
    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Cost Code",
        default=lambda self: self.env.company.fleetone_supplies_default_cost_code_id,
        tracking=True,
        domain="[('company_id', 'in', (False, company_id)), ('active', '=', True)]",
    )
    purpose = fields.Char(
        string="Purpose / Request",
        tracking=True,
        help="Human-readable reason, request number or operational purpose for this non-RO issue.",
    )
    external_reference = fields.Char(
        string="External Reference",
        copy=False,
        tracking=True,
        index=True,
    )
    line_ids = fields.One2many(
        "fleetone.supplies.tx.line",
        "transaction_id",
        string="Supplies",
        copy=True,
    )
    picking_id = fields.Many2one(
        "stock.picking",
        string="Odoo Stock Issue",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )

    line_count = fields.Integer(compute="_compute_summary")
    total_quantity = fields.Float(
        string="Total Quantity",
        compute="_compute_summary",
        digits="Product Unit",
    )
    total_issue_value = fields.Monetary(
        string="Issue Value",
        compute="_compute_summary",
        currency_field="currency_id",
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )
    transaction_count = fields.Integer(compute="_compute_transaction_count")
    source_inventory_count = fields.Integer(compute="_compute_source_inventory_count")

    _document_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Supplies Issue document number must be unique per company.",
    )

    @api.model
    def _default_source_location(self):
        company = self.env.company
        if company.fleetone_supplies_default_source_location_id:
            return company.fleetone_supplies_default_source_location_id
        warehouse = company.fleetone_inventory_default_warehouse_id or self.env["stock.warehouse"].search(
            [("company_id", "=", company.id)], limit=1
        )
        return warehouse.lot_stock_id if warehouse else False

    @api.model
    def _default_consumption_location(self):
        company = self.env.company
        if company.fleetone_supplies_consumption_location_id:
            return company.fleetone_supplies_consumption_location_id
        location = self.env.ref("stock.stock_location_inventory", raise_if_not_found=False)
        if location and (not location.company_id or location.company_id == company):
            return location
        return self.env["stock.location"].search(
            [
                ("usage", "=", "inventory"),
                "|",
                ("company_id", "=", False),
                ("company_id", "=", company.id),
            ],
            limit=1,
        )

    @api.depends("line_ids", "line_ids.quantity", "line_ids.issue_value")
    def _compute_summary(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)
            rec.total_quantity = sum(rec.line_ids.mapped("quantity"))
            rec.total_issue_value = sum(rec.line_ids.mapped("issue_value"))

    def _compute_transaction_count(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.transaction_count = Transaction.search_count([
                ("source_model", "=", rec._name),
                ("source_res_id", "=", rec.id),
            ])

    def _compute_source_inventory_count(self):
        Master = self.env["fleetone.inventory.master"]
        for rec in self:
            rec.source_inventory_count = (
                Master.search_count([
                    ("company_id", "=", rec.company_id.id),
                    ("location_id", "=", rec.source_location_id.id),
                    ("active", "=", True),
                ])
                if rec.source_location_id
                else 0
            )

    @api.onchange("recipient_id")
    def _onchange_recipient_id(self):
        for rec in self:
            if rec.recipient_id and rec.recipient_id.department_id:
                rec.department_id = rec.recipient_id.department_id

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_supplies_internal_token") is _SUPPLIES_INTERNAL_TOKEN
        if not trusted and any(vals.get("picking_id") for vals in vals_list):
            raise AccessError(_("Odoo Stock Issue linkage is controlled by the FleetOne Supplies workflow."))

        # Give operators a business error before a database NOT NULL error.
        # This also makes imports/API calls fail predictably and testably.
        for vals in vals_list:
            if not vals.get("recipient_id"):
                raise ValidationError(_("Issued To Employee / Driver is required."))

        records = super().create(vals_list)
        records._validate_header_contract()
        return records

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_supplies_internal_token") is _SUPPLIES_INTERNAL_TOKEN
        if "picking_id" in vals and not trusted:
            raise AccessError(_("Odoo Stock Issue linkage is controlled by the FleetOne Supplies workflow."))

        business_header = {
            "source_location_id",
            "consumption_location_id",
            "recipient_id",
            "vehicle_id",
            "department_id",
            "cost_code_id",
            "purpose",
            "external_reference",
        }
        if not trusted and business_header.intersection(vals) and any(rec.state != "draft" for rec in self):
            raise AccessError(_("Supplies recipient, locations and business context are locked after Draft."))
        source_contract_changed = bool({"source_location_id", "company_id"}.intersection(vals))
        result = super().write(vals)
        if not trusted:
            self._validate_header_contract()
            # Availability checks can persist a readiness snapshot while the
            # document is still Draft. If the company/source later changes,
            # that snapshot belongs to the old stock context and must not be
            # shown or reused. The next Check Availability / Mark Ready will
            # capture a fresh source profile.
            if source_contract_changed:
                self.line_ids._clear_readiness_evidence()
                self.line_ids._validate_business_line(check_available=False)
        return result

    @api.constrains(
        "company_id",
        "source_location_id",
        "consumption_location_id",
        "recipient_id",
        "vehicle_id",
        "department_id",
        "cost_code_id",
    )
    def _check_header_contract(self):
        for rec in self:
            rec._validate_header_contract()

    def _validate_header_contract(self):
        for rec in self:
            source = rec.source_location_id
            destination = rec.consumption_location_id
            if source:
                if not source.active or source.usage != "internal":
                    raise ValidationError(_("Issue From must be an active internal Odoo Stock location."))
                if not source.fleetone_inventory_enabled:
                    raise ValidationError(_("Issue From must be enabled for FleetOne Inventory."))
                if source.company_id and source.company_id != rec.company_id:
                    raise ValidationError(_("Issue From must belong to the Supplies Issue company."))
            if destination:
                if not destination.active or destination.usage != "inventory":
                    raise ValidationError(_("Consumption Location must be an active Inventory/Loss location."))
                if destination.company_id and destination.company_id != rec.company_id:
                    raise ValidationError(_("Consumption Location must belong to the Supplies Issue company."))
            if source and destination and source == destination:
                raise ValidationError(_("Issue From and Consumption Location must be different."))
            if rec.recipient_id:
                if rec.recipient_id.company_id != rec.company_id:
                    raise ValidationError(_("Issued To Employee / Driver must belong to the Supplies Issue company."))
                if not rec.recipient_id.active or rec.recipient_id.state != "active":
                    raise ValidationError(_("Issued To Employee / Driver must be operationally Active."))
            if rec.vehicle_id and rec.vehicle_id.company_id != rec.company_id:
                raise ValidationError(_("Unit / Vehicle must belong to the Supplies Issue company."))
            if rec.company_id.fleetone_supplies_require_vehicle_reference and not rec.vehicle_id:
                raise ValidationError(_("This company requires a Unit / Vehicle reference on Supplies Issues."))
            for master, label in ((rec.department_id, _("Department")), (rec.cost_code_id, _("Cost Code"))):
                if master and master.company_id and master.company_id != rec.company_id:
                    raise ValidationError(_("%(label)s must be shared or belong to the Supplies Issue company.", label=label))
        return True

    def _check_ready_prerequisites(self):
        super()._check_ready_prerequisites()
        self.ensure_one()
        self._validate_header_contract()
        if not self.recipient_id:
            raise ValidationError(_("Select the employee / driver receiving these supplies."))
        if not self.line_ids:
            raise ValidationError(_("Add at least one Part before continuing."))
        self._prepare_source_profiles()
        for line in self.line_ids:
            line._validate_business_line(check_available=True)
        return True

    def action_mark_ready(self):
        """Move Draft to Ready only for a dedicated Supplies operator."""
        self._require_supplies_user()
        return super().action_mark_ready()

    def _prepare_source_profiles(self):
        """Attach source Inventory Master profiles and capture readiness snapshots."""
        self.ensure_one()
        Master = self.env["fleetone.inventory.master"]
        for line in self.line_ids:
            profile = Master.get_or_create_controlled_profile(
                line.part_id,
                self.source_location_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            line._internal_write({
                "source_inventory_master_id": profile.id,
                "source_quantity_before": profile.quantity_on_hand,
                "source_available_before": profile.available_quantity,
                "source_average_cost": profile.average_cost,
            })
        return True

    def _warehouse_and_picking_type(self):
        self.ensure_one()
        warehouse = self.source_location_id.warehouse_id
        if not warehouse:
            warehouse = self.company_id.fleetone_inventory_default_warehouse_id
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search(
                [("company_id", "=", self.company_id.id)], limit=1
            )
        picking_type = warehouse.int_type_id if warehouse else False
        if not picking_type:
            picking_type = self.env["stock.picking.type"].search([
                ("code", "=", "internal"),
                ("company_id", "=", self.company_id.id),
            ], limit=1)
        if not picking_type:
            raise UserError(_("No Internal Transfer operation type is configured for this company."))
        return picking_type

    def _create_stock_picking(self):
        self.ensure_one()
        picking_type = self._warehouse_and_picking_type()
        Picking = self.env["stock.picking"].with_context(
            _fleetone_supplies_stock_link_token=_SUPPLIES_STOCK_LINK_TOKEN
        )
        picking = Picking.create({
            "picking_type_id": picking_type.id,
            "location_id": self.source_location_id.id,
            "location_dest_id": self.consumption_location_id.id,
            "origin": self.name,
            "fleetone_supplies_tx_id": self.id,
        })

        Move = self.env["stock.move"].with_context(
            _fleetone_supplies_stock_link_token=_SUPPLIES_STOCK_LINK_TOKEN
        )
        for line in self.line_ids:
            move = Move.create({
                "name": line.part_id.display_name,
                "product_id": line.product_id.id,
                "product_uom_qty": line.quantity,
                "product_uom": line.uom_id.id,
                "price_unit": line.source_average_cost,
                "picking_id": picking.id,
                "location_id": self.source_location_id.id,
                "location_dest_id": self.consumption_location_id.id,
                "fleetone_part_id": line.part_id.id,
                "fleetone_vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
                "fleetone_supplies_tx_line_id": line.id,
            })
            line._internal_write({"stock_move_id": move.id})

        self.with_context(_fleetone_supplies_internal_token=_SUPPLIES_INTERNAL_TOKEN).write({
            "picking_id": picking.id,
        })
        return picking

    def _has_posted_stock_evidence(self):
        self.ensure_one()
        return bool(self.picking_id and self.picking_id.state == "done")

    def action_check_availability(self):
        self._require_supplies_user()
        self._require_inventory_user()
        for rec in self:
            rec._check_ready_prerequisites()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Supplies Availability"),
                "message": _("All issue lines have sufficient unreserved source stock."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_post_issue(self):
        """Post the all-at-once employee issue through Odoo Stock."""
        self._require_supplies_user()
        self._require_inventory_user()
        for rec in self:
            if rec.state != "ready":
                raise UserError(_("Only Ready Supplies Issues can be posted."))
            if rec.picking_id:
                raise UserError(_("This Supplies Issue already has Odoo Stock evidence. Use Sync Stock Result."))
            rec._check_ready_prerequisites()
            picking = rec._create_stock_picking()
            picking.action_confirm()
            picking.action_assign()
            for line in rec.line_ids:
                line._validate_reserved_or_available()
            result = picking.button_validate()
            if isinstance(result, dict) or picking.state != "done":
                rec._set_inventory_state("waiting_stock")
                return result if isinstance(result, dict) else rec.action_open_picking()
            rec._finalize_posting()
        return True

    def action_sync_stock_result(self):
        self._require_supplies_user()
        self._require_inventory_user()
        for rec in self:
            if rec.state != "waiting_stock":
                raise UserError(_("Only Supplies Issues waiting for Odoo Stock can be synchronized."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("The linked Odoo Stock Issue is not Done yet."))
            rec._finalize_posting()
        return True

    def _finalize_posting(self):
        """Finalize immutable FleetOne evidence after Odoo Stock is Done."""
        self.ensure_one()
        if not self.picking_id or self.picking_id.state != "done":
            raise UserError(_("Odoo Stock Issue must be Done before FleetOne posting."))

        Transaction = self.env["fleetone.inventory.transaction"]
        existing_transactions = Transaction.search([
            ("source_model", "=", self._name),
            ("source_res_id", "=", self.id),
        ])
        if existing_transactions:
            # Retry/idempotency is allowed only when the complete expected evidence
            # already exists. A partial ledger is a corruption signal, not a reason
            # to silently mark the header Posted.
            if len(existing_transactions) != len(self.line_ids):
                raise UserError(_(
                    "Supplies ledger evidence is incomplete for this document. "
                    "Do not retry posting; review the stock and ledger evidence."
                ))
            expected_move_ids = set(self.line_ids.mapped("stock_move_id").ids)
            actual_move_ids = set(existing_transactions.mapped("stock_move_id").ids)
            if expected_move_ids != actual_move_ids:
                raise UserError(_(
                    "Supplies ledger evidence does not match the completed stock moves. "
                    "Review the document before continuing."
                ))
            if self.state != "posted":
                self._mark_posted()
            return True

        ledger_vals = []
        for line in self.line_ids:
            move = line.stock_move_id
            if not move or move.state != "done":
                raise UserError(_("Every Supplies Issue line must have a completed Odoo Stock Move."))
            actual_qty = move.quantity
            if line.uom_id.compare(actual_qty, line.quantity) != 0:
                raise UserError(_(
                    "Supplies Issue is all-at-once. The completed quantity for %(part)s does not equal the requested quantity.",
                    part=line.part_id.display_name,
                ))

            profile = line.source_inventory_master_id
            if not profile:
                raise UserError(_("Source Inventory Master evidence is missing."))
            source_after = profile.quantity_on_hand
            source_before = source_after + actual_qty
            if source_after < -0.000001:
                raise ValidationError(_("Completed stock evidence produced a negative source quantity."))

            unit_cost = line.source_average_cost
            profile.apply_controlled_average_cost(
                unit_cost,
                max(source_after, 0.0),
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            line._internal_write({
                "source_quantity_before": source_before,
                "source_quantity_after": source_after,
                "source_average_cost": unit_cost,
                "actual_quantity": actual_qty,
            })

            recipient = self.recipient_id.name
            note_bits = [_('Issued to employee %(employee)s', employee=recipient)]
            if self.vehicle_id:
                note_bits.append(_('Unit: %(unit)s', unit=self.vehicle_id.display_name))
            if line.note:
                note_bits.append(line.note)
            ledger_vals.append({
                "company_id": self.company_id.id,
                "transaction_date": self.transaction_date,
                "transaction_type": "supplies",
                "part_id": line.part_id.id,
                "location_from_id": self.source_location_id.id,
                "location_to_id": self.consumption_location_id.id,
                "quantity": -actual_qty,
                "quantity_before": source_before,
                "quantity_after": source_after,
                "unit_cost": unit_cost,
                "cost_before": unit_cost,
                "cost_after": unit_cost,
                "vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
                "picking_id": self.picking_id.id,
                "stock_move_id": move.id,
                "source_model": self._name,
                "source_res_id": self.id,
                "source_reference": self.external_reference or self.name,
                "note": " | ".join(note_bits),
            })

        Transaction.create_from_owner(ledger_vals, _LEDGER_CREATE_TOKEN)
        self._mark_posted()
        self.message_post(body=_(
            "Supplies Issue posted through Odoo Stock to %(employee)s from %(location)s.",
            employee=self.recipient_id.name,
            location=self.source_location_id.display_name,
        ))
        return True

    def action_cancel(self):
        self._require_supplies_manager()
        self._require_inventory_manager()
        for rec in self:
            if rec.picking_id and rec.picking_id.state == "done":
                raise UserError(_("A posted Odoo Stock Issue cannot be cancelled."))
            if rec.picking_id and rec.picking_id.state not in ("cancel", "done"):
                rec.picking_id.action_cancel()
        return super().action_cancel()

    def action_reset_to_draft(self):
        self._require_supplies_manager()
        self._require_inventory_manager()
        for rec in self:
            if rec.picking_id and rec.picking_id.state not in ("cancel",):
                raise UserError(_("Cancel the linked Odoo Stock Issue before resetting this document to Draft."))
            if rec.picking_id:
                rec.with_context(_fleetone_supplies_internal_token=_SUPPLIES_INTERNAL_TOKEN).write({"picking_id": False})
            # Reset means a new readiness decision. Do not carry source-stock
            # snapshots or move evidence from the prior attempt into Draft.
            rec.line_ids._clear_readiness_evidence()
        return super().action_reset_to_draft()

    def action_open_picking(self):
        self._require_supplies_viewer()
        self.ensure_one()
        if not self.picking_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Odoo Stock Issue"),
            "res_model": "stock.picking",
            "res_id": self.picking_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_transactions(self):
        self._require_supplies_viewer()
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [("source_model", "=", self._name), ("source_res_id", "=", self.id)],
            "context": {"create": False},
        }

    def action_view_source_inventory(self):
        self._require_supplies_viewer()
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Source Inventory"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [
                ("company_id", "=", self.company_id.id),
                ("location_id", "=", self.source_location_id.id),
            ],
            "context": {"create": False},
        }

    def action_open_recipient(self):
        self._require_supplies_viewer()
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee / Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.recipient_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_employee(self):
        self._require_supplies_viewer()
        if not self.env.user.has_group("hr.group_hr_user"):
            raise AccessError(_("Odoo HR Employee access is required to open the linked HR Employee."))
        self.ensure_one()
        if not self.employee_id:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("HR Employee"),
                    "message": _("This FleetOne Employee / Driver has no linked Odoo HR Employee."),
                    "type": "warning",
                    "sticky": False,
                },
            }
        return {
            "type": "ir.actions.act_window",
            "name": _("HR Employee"),
            "res_model": "hr.employee",
            "res_id": self.employee_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_vehicle(self):
        self._require_supplies_viewer()
        self.ensure_one()
        if not self.vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit / Vehicle"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_duplicate_as_draft(self):
        self._require_supplies_user()
        self._require_inventory_user()
        self.ensure_one()
        duplicate = self.copy({
            "name": "New",
            "state": "draft",
            "picking_id": False,
            "posted_at": False,
            "posted_by_id": False,
            "transaction_date": fields.Datetime.now(),
        })
        return {
            "type": "ir.actions.act_window",
            "name": _("Supplies Issue"),
            "res_model": self._name,
            "res_id": duplicate.id,
            "view_mode": "form",
            "target": "current",
        }

