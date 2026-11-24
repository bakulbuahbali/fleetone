


# -*- coding: utf-8 -*-
"""Fuel operational navigation and latest efficiency summary on canonical Unit."""

from odoo import fields, models, _


class FleetVehicleFuel(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_fuel_ticket_ids = fields.One2many("fleetone.fuel.ticket", "vehicle_id", string="Fuel Tickets")
    fleetone_fuel_ticket_count = fields.Integer(compute="_compute_fleetone_fuel_summary")
    fleetone_fuel_anomaly_count = fields.Integer(compute="_compute_fleetone_fuel_summary")
    fleetone_last_fuel_date = fields.Datetime(compute="_compute_fleetone_fuel_summary")
    fleetone_last_fuel_quantity = fields.Float(compute="_compute_fleetone_fuel_summary", digits="Product Unit")
    fleetone_last_mpg = fields.Float(compute="_compute_fleetone_fuel_summary", digits=(16, 6))
    fleetone_last_gph = fields.Float(compute="_compute_fleetone_fuel_summary", digits=(16, 6))
    fleetone_last_fuel_cost = fields.Monetary(compute="_compute_fleetone_fuel_summary", currency_field="currency_id")

    def _compute_fleetone_fuel_summary(self):
        Ticket = self.env["fleetone.fuel.ticket"]
        for vehicle in self:
            domain = [("vehicle_id", "=", vehicle.id)]
            vehicle.fleetone_fuel_ticket_count = Ticket.search_count(domain)
            vehicle.fleetone_fuel_anomaly_count = Ticket.search_count(domain + [("state", "=", "posted"), ("anomaly", "=", True)])
            last = Ticket.search(domain + [("state", "=", "posted")], order="transaction_date desc, id desc", limit=1)
            vehicle.fleetone_last_fuel_date = last.transaction_date if last else False
            vehicle.fleetone_last_fuel_quantity = last.quantity if last else 0.0
            vehicle.fleetone_last_mpg = last.mpg if last else 0.0
            vehicle.fleetone_last_gph = last.gph if last else 0.0
            vehicle.fleetone_last_fuel_cost = last.total_cost if last else 0.0

    def action_view_fleetone_fuel_tickets(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("vehicle_id", "=", self.id)], "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id}}

    def action_view_fleetone_fuel_anomalies(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Fuel Anomalies"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("vehicle_id", "=", self.id), ("anomaly", "=", True)]}
