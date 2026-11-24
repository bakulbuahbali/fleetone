# -*- coding: utf-8 -*-
"""Component navigation for component-specific oil/coolant/hydraulic usage."""

from odoo import fields, models, _


class FleetOneComponentRegistryFluid(models.Model):
    _inherit = "fleetone.component.registry"

    fleetone_fluid_ticket_ids = fields.One2many(
        "fleetone.fluid.ticket", "component_id", string="Fluid Tickets"
    )
    fleetone_fluid_ticket_count = fields.Integer(compute="_compute_fleetone_fluid_ticket_count")

    def _compute_fleetone_fluid_ticket_count(self):
        Ticket = self.env["fleetone.fluid.ticket"]
        for component in self:
            component.fleetone_fluid_ticket_count = Ticket.search_count([
                ("component_id", "=", component.id)
            ])

    def action_view_fleetone_fluid_tickets(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Fluid Tickets"),
            "res_model": "fleetone.fluid.ticket",
            "view_mode": "list,form",
            "domain": [("component_id", "=", self.id)],
            "context": {
                "default_component_id": self.id,
                "default_vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
                "default_company_id": self.company_id.id,
            },
        }


