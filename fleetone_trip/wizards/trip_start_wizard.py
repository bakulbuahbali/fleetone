



# -*- coding: utf-8 -*-

from odoo import fields, models

from ..models.common import require_trip_user


class FleetOneTripStartWizard(models.TransientModel):
    _name = "fleetone.trip.start.wizard"
    _description = "Start FleetOne Trip"

    trip_id = fields.Many2one("fleetone.trip", required=True, readonly=True)
    start_datetime = fields.Datetime(required=True, default=fields.Datetime.now)
    start_odometer = fields.Float(required=True, digits=(16, 3))
    start_hour_meter = fields.Float(digits=(16, 3))
    inspection_id = fields.Many2one("fleetone.trip.inspection", domain="[('trip_id', '=', trip_id), ('inspection_type', '=', 'pretrip'), ('state', '=', 'posted')]")
    note = fields.Text()

    def action_confirm(self):
        self.ensure_one(); require_trip_user(self.env)
        self.trip_id._start_trip(start_datetime=self.start_datetime, odometer=self.start_odometer, hour_meter=self.start_hour_meter, inspection=self.inspection_id, note=self.note)
        return {"type": "ir.actions.act_window", "name": self.trip_id.display_name, "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




