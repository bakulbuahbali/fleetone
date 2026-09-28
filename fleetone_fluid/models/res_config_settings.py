
# -*- coding: utf-8 -*-
"""FleetOne Fluid settings exposure."""

from odoo import fields, models


class ResConfigSettingsFluid(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_fluid_default_source_location_id = fields.Many2one(
        related="company_id.fleetone_fluid_default_source_location_id",
        readonly=False,
    )
    fleetone_fluid_consumption_location_id = fields.Many2one(
        related="company_id.fleetone_fluid_consumption_location_id",
        readonly=False,
    )
    fleetone_fluid_default_cost_code_id = fields.Many2one(
        related="company_id.fleetone_fluid_default_cost_code_id",
        readonly=False,
    )
    fleetone_fluid_require_meter = fields.Boolean(
        related="company_id.fleetone_fluid_require_meter",
        readonly=False,
    )
    fleetone_fluid_post_meter_reading = fields.Boolean(
        related="company_id.fleetone_fluid_post_meter_reading",
        readonly=False,
    )
    fleetone_fluid_prevent_negative_stock = fields.Boolean(
        related="company_id.fleetone_fluid_prevent_negative_stock",
        readonly=False,
    )
    fleetone_fluid_block_quantity_outlier = fields.Boolean(
        related="company_id.fleetone_fluid_block_quantity_outlier",
        readonly=False,
    )
    fleetone_fluid_block_consumption_outlier = fields.Boolean(
        related="company_id.fleetone_fluid_block_consumption_outlier",
        readonly=False,
    )
    fleetone_fluid_stale_review_days = fields.Integer(
        related="company_id.fleetone_fluid_stale_review_days",
        readonly=False,
    )

