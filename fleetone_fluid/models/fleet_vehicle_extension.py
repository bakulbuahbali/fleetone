# -*- coding: utf-8 -*-
"""Unit navigation and non-authoritative Fluid summary."""

from odoo import fields, models, _


class FleetVehicleFluid(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_fluid_ticket_ids = fields.One2many(
        "fleetone.fluid.ticket", "vehicle_id", string="Fluid Tickets"
    )
    fleetone_fluid_ticket_count = fields.Integer(compute="_compute_fleetone_fluid_summary")
    fleetone_fluid_attention_count = fields.Integer(compute="_compute_fleetone_fluid_summary")
    fleetone_last_fluid_ticket_date = fields.Datetime(compute="_compute_fleetone_fluid_summary")

    def _compute_fleetone_fluid_summary(self):
        Ticket = self.env["fleetone.fluid.ticket"]
        for vehicle in self:
            domain = [("vehicle_id", "=", vehicle.id)]
            vehicle.fleetone_fluid_ticket_count = Ticket.search_count(domain)
            vehicle.fleetone_fluid_attention_count = Ticket.search_count(domain + [
                "|",
                ("validation_state", "in", ["warning", "error"]),
                ("state", "in", ["waiting_stock", "waiting_void_stock"]),
            ])
            latest = Ticket.search(domain + [("state", "=", "posted")], order="transaction_date desc, id desc", limit=1)
            vehicle.fleetone_last_fluid_ticket_date = latest.transaction_date if latest else False

    def action_view_fleetone_fluid_tickets(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Fluid Tickets"),
            "res_model": "fleetone.fluid.ticket",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_fleetone_fluid_attention(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Fluid Tickets Requiring Attention"),
            "res_model": "fleetone.fluid.ticket",
            "view_mode": "list,form",
            "domain": [
                ("vehicle_id", "=", self.id),
                "|",
                ("validation_state", "in", ["warning", "error"]),
                ("state", "in", ["waiting_stock", "waiting_void_stock"]),
            ],
        }


