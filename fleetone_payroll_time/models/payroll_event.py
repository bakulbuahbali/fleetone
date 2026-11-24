# -*- coding: utf-8 -*-
"""Immutable audit evidence for Payroll Time business transitions."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import has_internal_token


class FleetOnePayrollEvent(models.Model):
    _name = "fleetone.payroll.event"
    _description = "FleetOne Payroll Time Audit Event"
    _order = "event_datetime desc, id desc"

    period_id = fields.Many2one("fleetone.payroll.period", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="period_id.company_id", store=True, readonly=True, index=True)
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    event_type = fields.Selection(
        [
            ("created", "Created"),
            ("validated", "Validated"),
            ("reset", "Reset to Draft"),
            ("productivity", "Productivity Refreshed"),
            ("import", "Payroll Time Imported"),
            ("closed", "Closed"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, readonly=True, ondelete="restrict")
    message = fields.Char(required=True, readonly=True)
    detail = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not has_internal_token(self.env):
            raise AccessError(_("Payroll audit events are created only by controlled Payroll Time workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Payroll audit events are immutable evidence."))

    def unlink(self):
        raise AccessError(_("Payroll audit events are immutable evidence."))

    def action_open_period(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.payroll.period", "res_id": self.period_id.id, "view_mode": "form"}

