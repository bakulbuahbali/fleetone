# -*- coding: utf-8 -*-
"""FleetOne Meter settings exposed in Odoo Settings."""

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_meter_auto_create_primary = fields.Boolean(
        related="company_id.fleetone_meter_auto_create_primary", readonly=False,
    )
    fleetone_meter_tracker_transfer_mode = fields.Selection(
        related="company_id.fleetone_meter_tracker_transfer_mode", readonly=False,
    )
    fleetone_meter_default_max_backdate_days = fields.Integer(
        related="company_id.fleetone_meter_default_max_backdate_days", readonly=False,
    )
    fleetone_meter_tracker_variance_warning = fields.Float(
        related="company_id.fleetone_meter_tracker_variance_warning", readonly=False,
    )

