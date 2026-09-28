# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_inventory_default_warehouse_id = fields.Many2one(
        "stock.warehouse",
        string="FleetOne Default Inventory Warehouse",
        domain="[('company_id', '=', id)]",
        help="Fallback warehouse for FleetOne Quick Receive and Vendor Return when a location does not resolve a warehouse.",
    )
    fleetone_inventory_enable_low_stock_activity = fields.Boolean(
        string="Create FleetOne Low Stock Activities",
        default=True,
    )
    fleetone_inventory_low_stock_user_id = fields.Many2one(
        "res.users",
        string="Low Stock Responsible",
        help="User who receives idempotent FleetOne low-stock activities from the daily scheduler.",
    )
    fleetone_inventory_default_low_level = fields.Float(
        string="Default Part Low Level",
        default=0.0,
    )
    fleetone_inventory_default_high_level = fields.Float(
        string="Default Part High Level",
        default=0.0,
    )
    @api.constrains(
        "fleetone_inventory_default_low_level",
        "fleetone_inventory_default_high_level",
    )
    def _check_inventory_defaults(self):
        for company in self:
            low = company.fleetone_inventory_default_low_level
            high = company.fleetone_inventory_default_high_level
            if low < 0 or high < 0:
                raise ValidationError(_("Default inventory Low/High Levels cannot be negative."))
            if high and high < low:
                raise ValidationError(_("Default High Level must be greater than or equal to Default Low Level."))


