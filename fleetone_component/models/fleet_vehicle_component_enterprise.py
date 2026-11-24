# -*- coding: utf-8 -*-
"""Make installed Registry records the only source for Unit primary components."""

from odoo import api, fields, models


class FleetVehicleComponentEnterprise(models.Model):
    _inherit = "fleet.vehicle"

    engine_component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Engine Component",
        compute="_compute_primary_components",
        store=True,
        help="Derived from the installed component registry; not manually maintained.",
    )
    transmission_component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Transmission Component",
        compute="_compute_primary_components",
        store=True,
        help="Derived from the installed component registry; not manually maintained.",
    )
    battery_component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Battery Component",
        compute="_compute_primary_components",
        store=True,
        help="Derived from the installed component registry; not manually maintained.",
    )

    @api.depends(
        "component_registry_ids.state",
        "component_registry_ids.category_id.code",
        "component_registry_ids.category_id.name",
        "component_registry_ids.template_id.code",
        "component_registry_ids.template_id.name",
    )
    def _compute_primary_components(self):
        for vehicle in self:
            installed = vehicle.component_registry_ids.filtered(lambda r: r.state == "installed")
            vehicle.engine_component_id = vehicle._fleetone_find_primary_component(installed, {"ENG", "ENGINE"}, "engine")
            vehicle.transmission_component_id = vehicle._fleetone_find_primary_component(
                installed, {"TRN", "TRANS", "TRANSMISSION"}, "transmission"
            )
            vehicle.battery_component_id = vehicle._fleetone_find_primary_component(installed, {"BAT", "BATTERY"}, "battery")

    def _fleetone_find_primary_component(self, registries, exact_codes, keyword):
        exact = registries.filtered(
            lambda r: (r.category_id.code or "").upper() in exact_codes
            or (r.template_id.code or "").upper() in exact_codes
        )
        if exact:
            return exact.sorted("id")[:1]
        fuzzy = registries.filtered(
            lambda r: keyword in (r.category_id.name or "").lower()
            or keyword in (r.template_id.name or "").lower()
        )
        return fuzzy.sorted("id")[:1]




