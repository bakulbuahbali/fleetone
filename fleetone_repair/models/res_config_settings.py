

# -*- coding: utf-8 -*-
"""Repair settings without duplicating FleetOne Base System Control fields."""

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_repair_consumption_location_id = fields.Many2one(
        related="company_id.fleetone_repair_consumption_location_id",
        readonly=False,
    )
    fleetone_repair_base_default_note = fields.Text(
        string="Default Repair Order Note",
        related="company_id.fleetone_default_ro_note",
        readonly=False,
    )
    fleetone_repair_base_inventory_location_id = fields.Many2one(
        "stock.location",
        string='Repair Default Parts Inventory Location',
        related="company_id.fleetone_default_inventory_location_id",
        readonly=False,
    )


