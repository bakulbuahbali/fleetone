
# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetOneVendor(models.Model):
    _inherit = "fleetone.vendor"

    fleetone_tire_purchase_count = fields.Integer(compute="_compute_fleetone_tire_counts")
    fleetone_tire_flat_count = fields.Integer(compute="_compute_fleetone_tire_counts")
    fleetone_tire_retread_count = fields.Integer(compute="_compute_fleetone_tire_counts")

    def _compute_fleetone_tire_counts(self):
        Tire = self.env["fleetone.tire"]
        Flat = self.env["fleetone.tire.flat"]
        Retread = self.env["fleetone.tire.retread"]
        for vendor in self:
            vendor.fleetone_tire_purchase_count = Tire.search_count([("purchase_vendor_id", "=", vendor.id)])
            vendor.fleetone_tire_flat_count = Flat.search_count([("vendor_id", "=", vendor.id), ("state", "=", "posted")])
            vendor.fleetone_tire_retread_count = Retread.search_count([("vendor_id", "=", vendor.id), ("state", "=", "posted")])

    def action_view_fleetone_purchased_tires(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Purchased Tires"),
            "res_model": "fleetone.tire",
            "view_mode": "list,form",
            "domain": [("purchase_vendor_id", "=", self.id)],
        }

    def action_view_fleetone_tire_flats(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tire Flat / Repair History"),
            "res_model": "fleetone.tire.flat",
            "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.id)],
        }

    def action_view_fleetone_tire_retreads(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tire Retread History"),
            "res_model": "fleetone.tire.retread",
            "view_mode": "list,form",
            "domain": [("vendor_id", "=", self.id)],
        }

