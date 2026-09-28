# -*- coding: utf-8 -*-
"""Versioned internal workshop estimate snapshots.

Repair remains the maintenance-cost authority; these records provide shop planning and
approval evidence without pretending to be invoices or accounting documents.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import require_workshop_planner, require_workshop_supervisor


class FleetOneWorkshopEstimate(models.Model):
    _name = "fleetone.workshop.estimate"
    _description = "FleetOne Workshop Estimate"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "workshop_order_id, revision desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True)
    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, ondelete="restrict", index=True, tracking=True)
    repair_order_id = fields.Many2one(related="workshop_order_id.repair_order_id", store=True, readonly=True, index=True)
    company_id = fields.Many2one(related="workshop_order_id.company_id", store=True, readonly=True, index=True)
    currency_id = fields.Many2one(related="repair_order_id.currency_id", store=True, readonly=True)
    revision = fields.Integer(default=1, required=True, readonly=True, copy=False)
    state = fields.Selection([("draft", "Draft"), ("submitted", "Submitted"), ("approved", "Approved"), ("rejected", "Rejected")], default="draft", required=True, tracking=True, index=True, copy=False)
    planned_hours = fields.Float(digits=(16, 2), readonly=True)
    labor_amount = fields.Monetary(currency_field="currency_id", readonly=True)
    parts_amount = fields.Monetary(currency_field="currency_id", readonly=True)
    miscellaneous_amount = fields.Monetary(currency_field="currency_id", default=0.0, tracking=True)
    total_amount = fields.Monetary(compute="_compute_total", store=True, currency_field="currency_id")
    note = fields.Text()
    submitted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    submitted_at = fields.Datetime(readonly=True, copy=False)
    approved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    rejection_reason = fields.Text(readonly=True, copy=False)

    _revision_unique = models.Constraint(
        "UNIQUE(workshop_order_id, revision)",
        "Estimate revision must be unique per Workshop Order.",
    )
    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Workshop Estimate number must be unique per company.",
    )

    @api.depends("labor_amount", "parts_amount", "miscellaneous_amount")
    def _compute_total(self):
        for rec in self:
            rec.total_amount = rec.labor_amount + rec.parts_amount + rec.miscellaneous_amount

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_planner(self.env)
        normalized = []
        for source in vals_list:
            vals = dict(source)
            order = self.env["fleetone.workshop.order"].browse(vals.get("workshop_order_id"))
            if order:
                last = self.search([("workshop_order_id", "=", order.id)], order="revision desc", limit=1)
                vals.setdefault("revision", (last.revision or 0) + 1)
                vals.setdefault("planned_hours", sum(order.assignment_ids.filtered(lambda a: a.state != "cancelled").mapped("planned_hours")) or sum(order.repair_order_id.job_ids.mapped("standard_hours")))
                labor_amount = 0.0
                for assignment in order.assignment_ids.filtered(lambda a: a.state != "cancelled"):
                    labor_amount += assignment.planned_hours * assignment.mechanic_id.ro_billing_rate
                vals.setdefault("labor_amount", labor_amount)
                vals.setdefault("parts_amount", sum(order.repair_order_id.part_ids.filtered(lambda p: p.state != "cancelled").mapped("subtotal")))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.workshop.estimate") or "New"
            normalized.append(vals)
        return super().create(normalized)

    @api.model
    def create_from_workshop_order(self, workshop_order):
        """Create the next immutable planning revision from current Repair/Workshop facts."""
        return self.create({"workshop_order_id": workshop_order.id})

    def write(self, vals):
        internal = self.env.context.get("_fleetone_workshop_estimate_state")
        if not internal:
            require_workshop_planner(self.env)
            if "state" in vals or {"submitted_by_id", "submitted_at", "approved_by_id", "approved_at", "rejection_reason"}.intersection(vals):
                raise AccessError(_("Use Estimate workflow actions to change approval evidence."))
            if any(rec.state != "draft" for rec in self):
                raise AccessError(_("Submitted/approved/rejected estimates are immutable snapshots. Create a new revision instead."))
            protected = {"workshop_order_id", "revision", "planned_hours", "labor_amount", "parts_amount"}
            if protected.intersection(vals):
                raise AccessError(_("Estimate source snapshot fields are system controlled."))
        return super().write(vals)

    def unlink(self):
        require_workshop_planner(self.env)
        if any(rec.state != "draft" for rec in self):
            raise AccessError(_("Only Draft estimates can be deleted."))
        return super().unlink()

    def action_refresh_snapshot(self):
        require_workshop_planner(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft estimates can refresh their source snapshot."))
            order = rec.workshop_order_id
            planned_hours = sum(order.assignment_ids.filtered(lambda a: a.state != "cancelled").mapped("planned_hours")) or sum(order.repair_order_id.job_ids.mapped("standard_hours"))
            labor_amount = sum(a.planned_hours * a.mechanic_id.ro_billing_rate for a in order.assignment_ids.filtered(lambda a: a.state != "cancelled"))
            parts_amount = sum(order.repair_order_id.part_ids.filtered(lambda p: p.state != "cancelled").mapped("subtotal"))
            super(FleetOneWorkshopEstimate, rec).write({"planned_hours": planned_hours, "labor_amount": labor_amount, "parts_amount": parts_amount})
        return True

    def action_submit(self):
        require_workshop_planner(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft estimates can be submitted."))
            rec.action_refresh_snapshot()
            rec.with_context(_fleetone_workshop_estimate_state=True).write({"state": "submitted", "submitted_by_id": self.env.user.id, "submitted_at": fields.Datetime.now()})
        return True

    def action_approve(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state != "submitted":
                raise UserError(_("Only Submitted estimates can be approved."))
            rec.with_context(_fleetone_workshop_estimate_state=True).write({"state": "approved", "approved_by_id": self.env.user.id, "approved_at": fields.Datetime.now(), "rejection_reason": False})
            rec.workshop_order_id._log_event("estimate", _("Estimate %s revision %s approved.") % (rec.name, rec.revision))
        return True

    def action_reject(self):
        require_workshop_supervisor(self.env)
        for rec in self:
            if rec.state != "submitted":
                raise UserError(_("Only Submitted estimates can be rejected."))
            reason = self.env.context.get("fleetone_workshop_rejection_reason") or _("Rejected by Workshop Supervisor")
            rec.with_context(_fleetone_workshop_estimate_state=True).write({"state": "rejected", "rejection_reason": reason})
        return True

    def action_open_workshop_order(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_id.id, "view_mode": "form", "target": "current"}

    def action_print_estimate(self):
        self.ensure_one()
        return self.env.ref("fleetone_workshop.action_report_workshop_estimate").report_action(self)

