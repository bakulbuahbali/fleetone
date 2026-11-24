



# -*- coding: utf-8 -*-
"""Protected Trip-inspection provenance on canonical Tickler records."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal_trip_operation, require_trip_viewer


class FleetOneVehicleTickler(models.Model):
    _inherit = "fleetone.vehicle.tickler"

    trip_id = fields.Many2one("fleetone.trip", readonly=True, copy=False, index=True, ondelete="set null")
    trip_inspection_id = fields.Many2one("fleetone.trip.inspection", readonly=True, copy=False, index=True, ondelete="set null")
    trip_inspection_line_id = fields.Many2one("fleetone.trip.inspection.line", readonly=True, copy=False, index=True, ondelete="set null")

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_trip_operation(self.env):
            for vals in vals_list:
                if {"trip_id", "trip_inspection_id", "trip_inspection_line_id"}.intersection(vals):
                    raise AccessError(_("Trip inspection provenance is assigned only by the controlled Trip inspection workflow."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_trip_operation(self.env) and {"trip_id", "trip_inspection_id", "trip_inspection_line_id"}.intersection(vals):
            raise AccessError(_("Trip inspection provenance cannot be edited directly."))
        return super().write(vals)

    def action_open_trip(self):
        self.ensure_one()
        if not self.trip_id:
            return False
        require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




