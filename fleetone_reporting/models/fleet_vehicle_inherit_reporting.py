
# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_reporting_run_count = fields.Integer(compute="_compute_fleetone_reporting_run_count")

    def _compute_fleetone_reporting_run_count(self):
        Run = self.env["fleetone.reporting.run"]
        for vehicle in self:
            vehicle.fleetone_reporting_run_count = Run.search_count([
                "|", ("vehicle_ids", "in", vehicle.id), ("line_ids.vehicle_id", "=", vehicle.id),
            ])

    def action_open_fleetone_reporting_runs(self):
        self.ensure_one()
        action = self.env.ref("fleetone_reporting.action_reporting_run").read()[0]
        action["domain"] = ["|", ("vehicle_ids", "in", self.id), ("line_ids.vehicle_id", "=", self.id)]
        action["context"] = {"default_vehicle_ids": [(6, 0, [self.id])]}
        return action


