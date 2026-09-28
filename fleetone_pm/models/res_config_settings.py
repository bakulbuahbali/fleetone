# -*- coding: utf-8 -*-
"""PM-specific configuration layered onto Base FleetOne settings."""

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_pm_buffer_fuel = fields.Float(
        string="Fuel Due-Soon Buffer",
        config_parameter="fleetone_pm.buffer_fuel",
        default=0.0,
    )
    fleetone_pm_buffer_other = fields.Float(
        string="Other-Meter Due-Soon Buffer",
        config_parameter="fleetone_pm.buffer_other",
        default=0.0,
    )
    fleetone_pm_auto_sync_group_change = fields.Boolean(
        string="Auto-sync PM Schedule on PM Group Change",
        config_parameter="fleetone_pm.auto_sync_group_change",
        default=True,
    )

