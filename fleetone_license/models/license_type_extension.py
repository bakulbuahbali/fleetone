# -*- coding: utf-8 -*-
"""Addon #9 extension of the canonical License Type owned by addon #8."""

from odoo import _, models


class FleetoneLicenseType(models.Model):
    _inherit = "fleetone.license.type"

    def action_open_vehicle_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle Licenses"),
            "res_model": "fleetone.vehicle.license",
            "view_mode": "list,form",
            "domain": [("license_type_id", "=", self.id)],
            "context": {"default_license_type_id": self.id},
        }

    def action_open_unit_license_register(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit License Register"),
            "res_model": "fleetone.unit.license",
            "view_mode": "list,form",
            "domain": [("license_type_id", "=", self.id)],
        }

