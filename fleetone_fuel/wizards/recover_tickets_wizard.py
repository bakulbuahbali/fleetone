


# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError, UserError

from odoo.addons.fleetone_fuel.models.common import _FUEL_RECOVERY_TOKEN


class FleetOneFuelRecoverWizard(models.TransientModel):
    _name = "fleetone.fuel.recover.wizard"
    _description = "Recover Fuel Tickets"

    vehicle_id = fields.Many2one("fleet.vehicle", required=True, domain="[('fleetone_unit_id', '!=', False)]")
    date_from = fields.Datetime()
    date_to = fields.Datetime()
    note = fields.Text()

    def action_recover(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required."))
        tickets = self.env["fleetone.fuel.ticket"].recover_ticket_sequence(self.vehicle_id, self.date_from, self.date_to)
        if not tickets:
            raise UserError(_("No posted Fuel Tickets match this recovery scope."))
        run = self.env["fleetone.fuel.recovery.run"].with_context(_fleetone_fuel_recovery_token=_FUEL_RECOVERY_TOKEN).create({
            "company_id": self.vehicle_id.company_id.id, "vehicle_id": self.vehicle_id.id,
            "date_from": self.date_from, "date_to": self.date_to, "run_by_id": self.env.user.id,
            "ticket_count": len(tickets), "warning_count": len(tickets.filtered("anomaly")), "note": self.note,
        })
        return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.recovery.run", "res_id": run.id, "view_mode": "form", "target": "current"}
