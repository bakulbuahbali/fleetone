# -*- coding: utf-8 -*-
"""Unit Master smart-button and lifetime maintenance KPIs."""

from odoo import api, fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_maintenance_history_ids = fields.One2many(
        "fleetone.maintenance.history",
        "vehicle_id",
        string="Maintenance History",
        readonly=True,
    )
    fleetone_maintenance_history_count = fields.Integer(compute="_compute_fleetone_maintenance_history_kpis")
    fleetone_maintenance_total_cost = fields.Monetary(
        compute="_compute_fleetone_maintenance_history_kpis",
        currency_field="fleetone_currency_id",
        string="Lifetime Maintenance Cost",
    )

    @api.depends("fleetone_maintenance_history_ids.total_amount")
    def _compute_fleetone_maintenance_history_kpis(self):
        for vehicle in self:
            history = vehicle.fleetone_maintenance_history_ids.filtered(lambda rec: rec.repair_state != "cancelled")
            vehicle.fleetone_maintenance_history_count = len(history)
            vehicle.fleetone_maintenance_total_cost = sum(history.mapped("total_amount"))

    def action_view_fleetone_maintenance_history(self):
        self.ensure_one()
        action = self.env.ref("fleetone_maintenance_history.action_maintenance_history").read()[0]
        action["domain"] = [("vehicle_id", "=", self.id)]
        action["context"] = {"default_vehicle_id": self.id}
        action["name"] = _("Maintenance History - %s") % (self.fleetone_unit_id or self.display_name)
        return action

