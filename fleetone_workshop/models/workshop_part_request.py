# -*- coding: utf-8 -*-
"""Workshop part-demand staging over Repair-owned part transactions."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import require_workshop_planner, require_workshop_supervisor


class FleetOneWorkshopPartRequest(models.Model):
    _name = "fleetone.workshop.part.request"
    _description = "FleetOne Workshop Part Request"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "request_date desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True)
    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, ondelete="restrict", index=True, tracking=True)
    repair_order_id = fields.Many2one(related="workshop_order_id.repair_order_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="workshop_order_id.vehicle_id", store=True, readonly=True, index=True)
    company_id = fields.Many2one(related="workshop_order_id.company_id", store=True, readonly=True, index=True)
    requested_by_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="restrict", readonly=True)
    request_date = fields.Datetime(default=fields.Datetime.now, required=True, readonly=True, index=True)
    needed_date = fields.Datetime(index=True, tracking=True)
    priority = fields.Selection([("0", "Normal"), ("1", "High"), ("2", "Urgent"), ("3", "Critical")], default="0", required=True, tracking=True)
    state = fields.Selection([
        ("draft", "Draft"), ("submitted", "Submitted"), ("approved", "Approved"),
        ("prepared", "Pending Stock"), ("done", "Issued"), ("cancelled", "Cancelled"),
    ], default="draft", required=True, copy=False, tracking=True, index=True)
    line_ids = fields.One2many("fleetone.workshop.part.request.line", "request_id", string="Requested Parts", copy=True)
    note = fields.Text()
    approved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    repair_part_count = fields.Integer(compute="_compute_repair_part_count")

    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Workshop Part Request number must be unique per company.",
    )

    def _compute_repair_part_count(self):
        for rec in self:
            rec.repair_part_count = len(rec.line_ids.mapped("repair_part_id"))

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_planner(self.env)
        normalized = []
        for source in vals_list:
            vals = dict(source)
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.workshop.part.request") or "New"
            normalized.append(vals)
        return super().create(normalized)

    def write(self, vals):
        internal = self.env.context.get("_fleetone_workshop_part_request_state")
        if not internal:
            require_workshop_planner(self.env)
            if "state" in vals or {"approved_by_id", "approved_at"}.intersection(vals):
                raise AccessError(_("Use Workshop Part Request workflow actions to change lifecycle fields."))
            if any(rec.state not in ("draft", "submitted") for rec in self):
                raise AccessError(_("Approved or processed Part Requests are locked."))
        return super().write(vals)

    def unlink(self):
        require_workshop_planner(self.env)
        if any(rec.state != "draft" or rec.line_ids.mapped("repair_part_id") for rec in self):
            raise AccessError(_("Only untouched Draft Part Requests can be deleted."))
        return super().unlink()

    def action_submit(self):
        require_workshop_planner(self.env)
        for rec in self:
            if rec.state != "draft":
                continue
            if not rec.line_ids:
                raise UserError(_("Add at least one requested Part before submitting."))
            rec.line_ids._validate_line()
            rec.with_context(_fleetone_workshop_part_request_state=True).write({"state": "submitted"})
            rec.workshop_order_id._log_event("part_request", _("Part Request %s submitted.") % rec.name)
        return True

    def action_approve(self):
        require_workshop_supervisor(self.env)
        RepairPart = self.env["fleetone.repair.part"]
        for rec in self:
            if rec.state != "submitted":
                raise UserError(_("Only Submitted Part Requests can be approved."))
            if rec.repair_order_id.state in ("closed", "cancelled"):
                raise UserError(_("The Repair Order is closed/cancelled; Parts cannot be added."))
            for line in rec.line_ids:
                if line.repair_part_id:
                    continue
                repair_part = RepairPart.create({
                    "repair_order_id": rec.repair_order_id.id,
                    "job_id": line.repair_job_id.id,
                    "part_id": line.part_id.id,
                    "source_location_id": line.source_location_id.id,
                    "quantity": line.quantity,
                    "unit_cost": line.unit_cost_snapshot,
                    "note": _("Created from Workshop Part Request %s. %s") % (rec.name, line.note or ""),
                })
                line.with_context(_fleetone_workshop_part_line_internal=True).write({"repair_part_id": repair_part.id})
            rec.with_context(_fleetone_workshop_part_request_state=True).write({
                "state": "approved", "approved_by_id": self.env.user.id, "approved_at": fields.Datetime.now(),
            })
            rec.workshop_order_id._log_event("part_request", _("Part Request %s approved into Repair Parts.") % rec.name)
        return True

    def action_prepare_issue(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state != "approved":
                raise UserError(_("Approve the Part Request before preparing stock issue."))
            repair_parts = rec.line_ids.mapped("repair_part_id")
            if not repair_parts:
                raise UserError(_("No Repair Part lines were created."))
            for part in repair_parts.filtered(lambda p: p.state == "draft"):
                part.action_issue()
            rec.with_context(_fleetone_workshop_part_request_state=True).write({"state": "prepared"})
        return True

    def action_sync_issue(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state not in ("prepared", "approved"):
                raise UserError(_("Only Approved/Pending Stock requests can be synchronized."))
            for part in rec.line_ids.mapped("repair_part_id").filtered(lambda p: p.state == "pending_issue"):
                part.action_sync_issue()
            states = set(rec.line_ids.mapped("repair_part_id.state"))
            new_state = "done" if states and states.issubset({"issued", "returned", "cancelled"}) else "prepared"
            rec.with_context(_fleetone_workshop_part_request_state=True).write({"state": new_state})
        return True

    def action_cancel(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if any(part.state not in ("draft", "cancelled") for part in rec.line_ids.mapped("repair_part_id")):
                raise UserError(_("This Part Request already has physical stock evidence and cannot be cancelled here."))
            for part in rec.line_ids.mapped("repair_part_id").filtered(lambda p: p.state == "draft"):
                part.action_cancel_line()
            rec.with_context(_fleetone_workshop_part_request_state=True).write({"state": "cancelled"})
        return True

    def action_view_repair_parts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Repair Parts"),
            "res_model": "fleetone.repair.part", "view_mode": "list,form",
            "domain": [("id", "in", self.line_ids.mapped("repair_part_id").ids)],
        }


class FleetOneWorkshopPartRequestLine(models.Model):
    _name = "fleetone.workshop.part.request.line"
    _description = "FleetOne Workshop Part Request Line"
    _order = "id"

    request_id = fields.Many2one("fleetone.workshop.part.request", required=True, ondelete="cascade", index=True)
    workshop_order_id = fields.Many2one(related="request_id.workshop_order_id", store=True, readonly=True)
    repair_order_id = fields.Many2one(related="request_id.repair_order_id", store=True, readonly=True)
    company_id = fields.Many2one(related="request_id.company_id", store=True, readonly=True, index=True)
    repair_job_id = fields.Many2one("fleetone.repair.job", required=True, ondelete="restrict", domain="[('repair_order_id','=',repair_order_id)]")
    part_id = fields.Many2one("fleetone.part", required=True, ondelete="restrict", domain="[('state','=','active')]")
    source_location_id = fields.Many2one("stock.location", required=True, ondelete="restrict", domain="[('usage','=','internal')]")
    quantity = fields.Float(required=True, default=1.0, digits="Product Unit")
    unit_cost_snapshot = fields.Monetary(currency_field="currency_id", default=0.0)
    currency_id = fields.Many2one(related="request_id.repair_order_id.currency_id", store=True, readonly=True)
    repair_part_id = fields.Many2one("fleetone.repair.part", readonly=True, copy=False, ondelete="restrict")
    note = fields.Char()

    def _inventory_master(self):
        """Return the canonical Inventory snapshot for this Part/location/company.

        FleetOne Part is the item master, while quantity and average cost are owned by
        ``fleetone.inventory.master``.  Workshop never adds a parallel cost field to Part.
        """
        self.ensure_one()
        if not self.part_id or not self.source_location_id or not self.company_id:
            return self.env["fleetone.inventory.master"]
        return self.env["fleetone.inventory.master"].search([
            ("part_id", "=", self.part_id.id),
            ("location_id", "=", self.source_location_id.id),
            ("company_id", "=", self.company_id.id),
        ], limit=1)

    @api.onchange("part_id", "source_location_id")
    def _onchange_inventory_snapshot(self):
        for line in self:
            if not line.source_location_id and line.company_id:
                line.source_location_id = line.company_id.fleetone_default_inventory_location_id
            snapshot = line._inventory_master() if line.part_id and line.source_location_id else False
            line.unit_cost_snapshot = snapshot.average_cost if snapshot else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_planner(self.env)
        records = super().create(vals_list)
        records._validate_line()
        return records

    def write(self, vals):
        if not self.env.context.get("_fleetone_workshop_part_line_internal"):
            require_workshop_planner(self.env)
            if "repair_part_id" in vals:
                raise AccessError(_("Repair Part linkage is created only by Workshop approval."))
            if any(line.request_id.state not in ("draft", "submitted") for line in self):
                raise AccessError(_("Processed Part Request lines are immutable."))
        result = super().write(vals)
        self._validate_line()
        return result

    def unlink(self):
        require_workshop_planner(self.env)
        if any(line.request_id.state != "draft" or line.repair_part_id for line in self):
            raise AccessError(_("Only Draft unprocessed Part Request lines can be deleted."))
        return super().unlink()

    @api.constrains("repair_job_id", "part_id", "source_location_id", "quantity")
    def _validate_line(self):
        for line in self:
            if line.repair_job_id.repair_order_id != line.repair_order_id:
                raise ValidationError(_("Requested Part Repair Job must belong to the same Repair Order."))
            if line.quantity <= 0:
                raise ValidationError(_("Requested Part quantity must be greater than zero."))
            if line.source_location_id.usage != "internal":
                raise ValidationError(_("Workshop Part source must be an internal Stock Location."))
            if line.source_location_id.company_id and line.source_location_id.company_id != line.company_id:
                raise ValidationError(_("Workshop Part source location must belong to the same company."))
            if not line.source_location_id.fleetone_inventory_enabled:
                raise ValidationError(_("Workshop Part source location must be enabled for FleetOne Inventory."))

    def action_open_part(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.part", "res_id": self.part_id.id, "view_mode": "form", "target": "current"}

    def action_open_repair_part(self):
        self.ensure_one()
        if not self.repair_part_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.part", "res_id": self.repair_part_id.id, "view_mode": "form", "target": "current"}

