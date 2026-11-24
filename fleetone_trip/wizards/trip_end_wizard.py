



# -*- coding: utf-8 -*-

from odoo import fields, models

from ..models.common import require_trip_user


class FleetOneTripEndWizard(models.TransientModel):
    _name = "fleetone.trip.end.wizard"
    _description = "Complete FleetOne Trip"

    trip_id = fields.Many2one("fleetone.trip", required=True, readonly=True)
    end_datetime = fields.Datetime(required=True, default=fields.Datetime.now)
    end_odometer = fields.Float(required=True, digits=(16, 3))
    end_hour_meter = fields.Float(digits=(16, 3))
    inspection_id = fields.Many2one("fleetone.trip.inspection", domain="[('trip_id', '=', trip_id), ('inspection_type', '=', 'posttrip'), ('state', '=', 'posted')]")
    completion_notes = fields.Text()

    def action_confirm(self):
        self.ensure_one(); require_trip_user(self.env)
        self.trip_id._complete_trip(end_datetime=self.end_datetime, end_odometer=self.end_odometer, end_hour_meter=self.end_hour_meter, inspection=self.inspection_id, notes=self.completion_notes)
        return {"type": "ir.actions.act_window", "name": self.trip_id.display_name, "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




