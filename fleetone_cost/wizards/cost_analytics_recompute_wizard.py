# -*- coding: utf-8 -*-
from datetime import date as pydate
from odoo import fields, models, _
from odoo.exceptions import AccessError, UserError


class FleetOneCostAnalyticsRecomputeWizard(models.TransientModel):
    _name = "fleetone.cost.analytics.recompute.wizard"
    _description = "FleetOne Cost Analytics Recompute"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    date_from = fields.Date(
        required=True,
        default=lambda self: pydate(fields.Date.today().year, 1, 1),
    )
    date_to = fields.Date(required=True, default=fields.Date.today)
    lock_existing = fields.Boolean(
        string="Keep Existing Locked Rows", default=True, readonly=True,
    )
    note = fields.Text(string="Run Note")

    def action_recompute(self):
        self.ensure_one()
        if not (
            self.env.user.has_group("fleetone_cost.group_fleetone_cost_manager")
            or self.env.user.has_group("fleetone_cost.group_fleetone_cost_admin")
        ):
            raise AccessError(_("FleetOne Cost Manager access is required."))
        if self.date_from > self.date_to:
            raise UserError(_("Start date must be on or before End date."))
        self.env["fleetone.cost.analytics"].recompute_range(
            self.date_from, self.date_to, company_id=self.company_id.id
        )
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_cost.action_fleetone_cost_analytics"
        )
        action["domain"] = [
            ("company_id", "=", self.company_id.id),
            ("period_start", "<=", self.date_to),
            ("period_end", ">=", self.date_from),
        ]
        return action

