# -*- coding: utf-8 -*-
"""Recover/recalculate sequential Fluid Ticket analytics."""

from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError

from ..models.common import _FLUID_RECOVERY_TOKEN


class FleetOneFluidRecoverWizard(models.TransientModel):
    _name = "fleetone.fluid.recover.wizard"
    _description = "Recover FleetOne Fluid Tickets"

    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        domain="[('company_id', '=', company_id)]",
    )
    date_from = fields.Datetime()
    date_to = fields.Datetime()
    note = fields.Text(
        default=lambda self: _(
            "Recalculate sequential meter delta, fluid consumption per 100 meter units, "
            "and cost per meter unit after back-dated or out-of-sequence ticket entry."
        )
    )

    def action_recover(self):
        self.ensure_one()
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("fleetone_fluid.group_fleetone_fluid_manager")
        ):
            raise AccessError(_("FleetOne Fluid Manager access is required."))
        if self.vehicle_id and self.vehicle_id.company_id != self.company_id:
            raise ValidationError(_("Unit must belong to the selected company."))
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValidationError(_("Date From cannot be after Date To."))

        tickets = self.env["fleetone.fluid.ticket"].recover_ticket_sequence(
            self.company_id,
            vehicle=self.vehicle_id,
            date_from=self.date_from,
            date_to=self.date_to,
        )
        run = self.env["fleetone.fluid.recovery.run"].create_from_recovery({
            "company_id": self.company_id.id,
            "vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
            "date_from": self.date_from,
            "date_to": self.date_to,
            "run_by_id": self.env.user.id,
            "ticket_ids": [(6, 0, tickets.ids)],
            "note": self.note,
        }, _FLUID_RECOVERY_TOKEN)
        return {
            "type": "ir.actions.act_window",
            "name": _("Fluid Recovery Run"),
            "res_model": "fleetone.fluid.recovery.run",
            "res_id": run.id,
            "view_mode": "form",
        }


