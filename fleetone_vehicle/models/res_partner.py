



# -*- coding: utf-8 -*-
"""Reverse Unit navigation from Odoo partners.

The partner remains the canonical party master. These fields only provide the
vehicle-owned navigation that existed in the original FleetOne source.
"""

from odoo import fields, models, _


class ResPartner(models.Model):
    _inherit = "res.partner"

    fleetone_owned_vehicle_ids = fields.One2many(
        "fleet.vehicle", "fleetone_vehicle_owner_id", string="Owned FleetOne Units"
    )
    fleetone_operated_vehicle_ids = fields.One2many(
        "fleet.vehicle", "fleetone_vehicle_operator_id", string="Operated FleetOne Units"
    )
    fleetone_leased_vehicle_ids = fields.One2many(
        "fleet.vehicle", "fleetone_vehicle_lessor_id", string="Leased FleetOne Units"
    )
    fleetone_insured_vehicle_ids = fields.One2many(
        "fleet.vehicle", "fleetone_vehicle_insurer_id", string="Insured FleetOne Units"
    )
    fleetone_related_vehicle_count = fields.Integer(
        string="FleetOne Units", compute="_compute_fleetone_related_vehicle_count"
    )

    def _fleetone_related_vehicle_domain(self):
        self.ensure_one()
        return [
            ("fleetone_unit_id", "!=", False),
            "|", "|", "|",
            ("fleetone_vehicle_owner_id", "=", self.id),
            ("fleetone_vehicle_operator_id", "=", self.id),
            ("fleetone_vehicle_lessor_id", "=", self.id),
            ("fleetone_vehicle_insurer_id", "=", self.id),
        ]

    def _compute_fleetone_related_vehicle_count(self):
        Vehicle = self.env["fleet.vehicle"]
        for partner in self:
            partner.fleetone_related_vehicle_count = Vehicle.search_count(
                partner._fleetone_related_vehicle_domain()
            )

    def action_fleetone_open_related_vehicles(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fleetone_vehicle.action_fleetone_vehicle_units"
        )
        action["name"] = _("FleetOne Units - %s") % self.display_name
        action["domain"] = self._fleetone_related_vehicle_domain()
        return action





