# -*- coding: utf-8 -*-
"""Unit licensing actions layered on the partner roles supplied by addon #8."""

from odoo import _, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    def action_create_vehicle_license(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Vehicle License"),
            "res_model": "fleetone.vehicle.license",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_ownership_partner_id": self.id,
                "default_vendor_id": self.id if self.is_license_cert_vendor else False,
            },
        }

    def action_create_vehicle_permit(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Vehicle Permit"),
            "res_model": "fleetone.permit",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_ownership_partner_id": self.id,
                "default_vendor_id": self.id if self.is_license_cert_vendor else False,
            },
        }

