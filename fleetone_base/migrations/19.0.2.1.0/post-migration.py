# -*- coding: utf-8 -*-
"""Preserve legacy Unit warranty as the initial Standard coverage tier."""

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    vehicles = env["fleet.vehicle"].with_context(active_test=False).search([
        "|", "|",
        ("fleetone_warranty_start", "!=", False),
        ("fleetone_warranty_end", "!=", False),
        ("fleetone_warranty_notes", "!=", False),
    ])
    for vehicle in vehicles:
        standard_is_empty = not any((
            vehicle.fleetone_standard_warranty_start,
            vehicle.fleetone_standard_warranty_end,
            vehicle.fleetone_standard_warranty_odometer_limit,
            vehicle.fleetone_standard_warranty_hour_limit,
            vehicle.fleetone_standard_warranty_reference,
            vehicle.fleetone_standard_warranty_terms,
        ))
        if standard_is_empty:
            vehicle.write({
                "fleetone_standard_warranty_start": vehicle.fleetone_warranty_start,
                "fleetone_standard_warranty_end": vehicle.fleetone_warranty_end,
                "fleetone_standard_warranty_terms": vehicle.fleetone_warranty_notes or False,
            })
