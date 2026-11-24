


# -*- coding: utf-8 -*-
"""Immutable evidence for FleetWise-style Recover Fuel Tickets."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _FUEL_RECOVERY_TOKEN


class FleetOneFuelRecoveryRun(models.Model):
    _name = "fleetone.fuel.recovery.run"
    _description = "FleetOne Fuel Recovery Run"
    _inherit = ["mail.thread"]
    _order = "run_at desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, readonly=True, ondelete="restrict", index=True)
    date_from = fields.Datetime(readonly=True)
    date_to = fields.Datetime(readonly=True)
    run_at = fields.Datetime(default=fields.Datetime.now, readonly=True, index=True)
    run_by_id = fields.Many2one("res.users", readonly=True)
    ticket_count = fields.Integer(readonly=True)
    warning_count = fields.Integer(readonly=True)
    note = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_fuel_recovery_token") is not _FUEL_RECOVERY_TOKEN:
            raise AccessError(_("Fuel Recovery evidence can only be created by the controlled recovery workflow."))
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.fuel.recovery") or "New"
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Fuel Recovery Run evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Fuel Recovery Run evidence cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("Fuel Recovery Runs cannot be duplicated."))

    def action_view_tickets(self):
        self.ensure_one()
        domain = [("vehicle_id", "=", self.vehicle_id.id), ("state", "in", ["posted", "voided"])]
        if self.date_from:
            domain.append(("transaction_date", ">=", self.date_from))
        if self.date_to:
            domain.append(("transaction_date", "<=", self.date_to))
        return {"type": "ir.actions.act_window", "name": _("Recovered Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": domain}
