


# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettingsFuel(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_link_fuel_with_inventory = fields.Boolean(related="company_id.fleetone_link_fuel_with_inventory", readonly=False)
    fleetone_enable_fuel_pump_interface = fields.Boolean(related="company_id.fleetone_enable_fuel_pump_interface", readonly=False)
    fleetone_fuel_consumption_location_id = fields.Many2one(related="company_id.fleetone_fuel_consumption_location_id", readonly=False)
    fleetone_fuel_default_cost_code_id = fields.Many2one(related="company_id.fleetone_fuel_default_cost_code_id", readonly=False)
    fleetone_fuel_require_meter = fields.Boolean(related="company_id.fleetone_fuel_require_meter", readonly=False)
    fleetone_fuel_post_meter_reading = fields.Boolean(related="company_id.fleetone_fuel_post_meter_reading", readonly=False)
    fleetone_fuel_prevent_negative_tank = fields.Boolean(related="company_id.fleetone_fuel_prevent_negative_tank", readonly=False)
    fleetone_fuel_check_vehicle_capacity = fields.Boolean(related="company_id.fleetone_fuel_check_vehicle_capacity", readonly=False)
    fleetone_fuel_import_delimiter = fields.Selection(related="company_id.fleetone_fuel_import_delimiter", readonly=False)
    fleetone_fuel_stale_review_days = fields.Integer(related="company_id.fleetone_fuel_stale_review_days", readonly=False)
