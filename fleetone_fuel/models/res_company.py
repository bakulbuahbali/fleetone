


# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompanyFuel(models.Model):
    _inherit = "res.company"

    fleetone_fuel_consumption_location_id = fields.Many2one(
        "stock.location", string="Fuel Consumption Location", ondelete="restrict",
        domain="[('usage', '!=', 'internal'), ('company_id', 'in', (False, id))]"
    )
    fleetone_fuel_default_cost_code_id = fields.Many2one("fleetone.cost.code", string="Default Fuel Cost Code", ondelete="restrict")
    fleetone_fuel_require_meter = fields.Boolean(string="Require Fuel Meter Evidence", default=True)
    fleetone_fuel_post_meter_reading = fields.Boolean(string="Post Fuel Meter Reading", default=True)
    fleetone_fuel_prevent_negative_tank = fields.Boolean(string="Prevent Negative Tank Stock", default=True)
    fleetone_fuel_check_vehicle_capacity = fields.Boolean(string="Validate Unit Tank Capacity", default=True)
    fleetone_fuel_import_delimiter = fields.Selection([(",", "Comma"), (";", "Semicolon"), ("\t", "Tab")], default=",")
    fleetone_fuel_stale_review_days = fields.Integer(string="Fuel Anomaly Review Age (Days)", default=2)
