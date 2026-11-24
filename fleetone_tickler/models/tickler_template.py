
# -*- coding: utf-8 -*-
"""Reusable defaults for recurring non-essential maintenance findings."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .common import require_tickler_manager


class FleetOneVehicleTicklerTemplate(models.Model):
    _name = "fleetone.vehicle.tickler.template"
    _description = "FleetOne Tickler Template"
    _inherit = ["fleetone.master.code.mixin", "mail.thread"]
    _order = "sequence, code, name"

    category_id = fields.Many2one(
        "fleetone.vehicle.tickler.category",
        required=True,
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
    )
    repair_code_id = fields.Many2one(
        "fleetone.pm.repair.code",
        string="Repair Code",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
        help="FleetWise Repair Code identity reused from the existing maintenance work-code authority.",
    )
    severity = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")],
        required=True,
        default="medium",
        tracking=True,
    )
    lead_days = fields.Integer(default=0, tracking=True)
    escalation_days = fields.Integer(default=0, tracking=True)
    description = fields.Text(tracking=True)
    tickler_count = fields.Integer(compute="_compute_tickler_count")

    def _compute_tickler_count(self):
        model = self.env["fleetone.vehicle.tickler"]
        for record in self:
            record.tickler_count = model.with_context(active_test=False).search_count([("template_id", "=", record.id)])

    @api.constrains("lead_days", "escalation_days")
    def _check_nonnegative_days(self):
        for record in self:
            if record.lead_days < 0 or record.escalation_days < 0:
                raise ValidationError(_("Lead Days and Escalation Days cannot be negative."))

    @api.constrains("company_id", "category_id", "repair_code_id")
    def _check_company_scope(self):
        for record in self:
            if record.category_id.company_id and record.category_id.company_id != record.company_id:
                raise ValidationError(_("Tickler Category must be shared or belong to the Template company."))
            if record.repair_code_id and record.repair_code_id.company_id and record.repair_code_id.company_id != record.company_id:
                raise ValidationError(_("Repair Code must be shared or belong to the Template company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_tickler_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_tickler_manager(self.env)
        return super().write(vals)

    def unlink(self):
        require_tickler_manager(self.env)
        if self.env["fleetone.vehicle.tickler"].sudo().with_context(active_test=False).search_count(
            [("template_id", "in", self.ids)]
        ):
            raise ValidationError(_("Archive a referenced Tickler Template instead of deleting it."))
        return super().unlink()

    def action_open_ticklers(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Ticklers"),
            "res_model": "fleetone.vehicle.tickler",
            "view_mode": "list,kanban,form",
            "domain": [("template_id", "=", self.id)],
            "context": {"default_template_id": self.id},
        }



