
# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_tire_ids = fields.One2many("fleetone.tire", "vehicle_id", string="Mounted Tires", readonly=True)
    fleetone_mounted_tire_count = fields.Integer(compute="_compute_fleetone_tire_counts")
    fleetone_tire_history_count = fields.Integer(compute="_compute_fleetone_tire_counts")

    def _compute_fleetone_tire_counts(self):
        Tire = self.env["fleetone.tire"]
        Move = self.env["fleetone.tire.move"]
        for vehicle in self:
            vehicle.fleetone_mounted_tire_count = Tire.search_count([
                ("vehicle_id", "=", vehicle.id), ("state", "=", "mounted")
            ])
            vehicle.fleetone_tire_history_count = Move.search_count([
                "|", ("from_vehicle_id", "=", vehicle.id), ("to_vehicle_id", "=", vehicle.id)
            ])

    def action_view_fleetone_mounted_tires(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Mounted Tires"), "res_model": "fleetone.tire",
            "view_mode": "list,form,kanban", "domain": [("vehicle_id", "=", self.id), ("state", "=", "mounted")],
            "context": {"default_company_id": self.company_id.id},
        }

    def action_view_fleetone_tire_history(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Unit Tire Movement History"),
            "res_model": "fleetone.tire.move", "view_mode": "list,form",
            "domain": ["|", ("from_vehicle_id", "=", self.id), ("to_vehicle_id", "=", self.id)],
        }

    def action_open_fleetone_bulk_tire_inspection(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Bulk Tire Inspection"),
            "res_model": "fleetone.tire.bulk.inspection.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

