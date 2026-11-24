



# -*- coding: utf-8 -*-

from odoo import fields, models

from ..models.common import require_trip_manager


class FleetOneTripCancelWizard(models.TransientModel):
    _name = "fleetone.trip.cancel.wizard"
    _description = "Cancel FleetOne Trip"

    trip_id = fields.Many2one("fleetone.trip", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one(); require_trip_manager(self.env)
        self.trip_id._cancel_trip(self.reason)
        return {"type": "ir.actions.act_window", "name": self.trip_id.display_name, "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




