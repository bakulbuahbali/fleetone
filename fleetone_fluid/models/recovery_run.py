
# -*- coding: utf-8 -*-
"""Immutable audit evidence for Recover Fluid Tickets runs."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _FLUID_RECOVERY_TOKEN


class FleetOneFluidRecoveryRun(models.Model):
    _name = "fleetone.fluid.recovery.run"
    _description = "FleetOne Fluid Recovery Run"
    _inherit = ["mail.thread"]
    _order = "run_at desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null", index=True)
    date_from = fields.Datetime(readonly=True)
    date_to = fields.Datetime(readonly=True)
    run_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    run_by_id = fields.Many2one("res.users", required=True, readonly=True)
    ticket_ids = fields.Many2many(
        "fleetone.fluid.ticket",
        "fleetone_fluid_recovery_ticket_rel",
        "run_id",
        "ticket_id",
        string="Recovered Tickets",
        readonly=True,
    )
    ticket_count = fields.Integer(compute="_compute_ticket_count")
    note = fields.Text(readonly=True)

    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Fluid Recovery Run number must be unique per company.",
    )

    @api.depends("ticket_ids")
    def _compute_ticket_count(self):
        for record in self:
            record.ticket_count = len(record.ticket_ids)

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_fluid_recovery_token") is not _FLUID_RECOVERY_TOKEN:
            raise AccessError(_("Fluid Recovery Runs can only be created by the controlled recovery workflow."))
        clean = []
        for source in vals_list:
            vals = dict(source)
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fleetone.fluid.recovery"
                ) or "New"
            clean.append(vals)
        return super().create(clean)

    @api.model
    def create_from_recovery(self, values, token):
        if token is not _FLUID_RECOVERY_TOKEN:
            raise AccessError(_("Invalid Fluid Recovery owner capability."))
        return self.with_context(
            _fleetone_fluid_recovery_token=_FLUID_RECOVERY_TOKEN
        ).create(values)

    def write(self, vals):
        raise AccessError(_("Fluid Recovery evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Fluid Recovery evidence cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("Fluid Recovery evidence cannot be duplicated."))

    def action_view_tickets(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Recovered Fluid Tickets"),
            "res_model": "fleetone.fluid.ticket",
            "view_mode": "list,form",
            "domain": [("id", "in", self.ticket_ids.ids)],
        }

