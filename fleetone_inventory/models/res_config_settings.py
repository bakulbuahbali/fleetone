# -*- coding: utf-8 -*-

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_default_inventory_location_id = fields.Many2one(
        related="company_id.fleetone_default_inventory_location_id", readonly=False
    )
    fleetone_link_fuel_with_inventory = fields.Boolean(
        related="company_id.fleetone_link_fuel_with_inventory", readonly=False
    )
    fleetone_inventory_default_warehouse_id = fields.Many2one(
        related="company_id.fleetone_inventory_default_warehouse_id", readonly=False
    )
    fleetone_inventory_enable_low_stock_activity = fields.Boolean(
        related="company_id.fleetone_inventory_enable_low_stock_activity", readonly=False
    )
    fleetone_inventory_low_stock_user_id = fields.Many2one(
        related="company_id.fleetone_inventory_low_stock_user_id", readonly=False
    )
    fleetone_inventory_default_low_level = fields.Float(
        related="company_id.fleetone_inventory_default_low_level", readonly=False
    )
    fleetone_inventory_default_high_level = fields.Float(
        related="company_id.fleetone_inventory_default_high_level", readonly=False
    )

