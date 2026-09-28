# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_tracker_default_location_id = fields.Many2one(
        related="company_id.fleetone_tracker_default_location_id",
        readonly=False,
    )
    fleetone_tracker_auto_apply_rate = fields.Boolean(
        related="company_id.fleetone_tracker_auto_apply_rate",
        readonly=False,
    )
    fleetone_tracker_require_meter_on_transfer = fields.Boolean(
        related="company_id.fleetone_tracker_require_meter_on_transfer",
        readonly=False,
    )
    fleetone_tracker_allow_same_location_transfer = fields.Boolean(
        related="company_id.fleetone_tracker_allow_same_location_transfer",
        readonly=False,
    )

