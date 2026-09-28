# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_tracker_default_location_id = fields.Many2one(
        "fleetone.tracker.location",
        string="Default Tracker Location",
        domain="[('company_id', '=', id), ('active', '=', True)]",
    )
    fleetone_tracker_auto_apply_rate = fields.Boolean(
        string="Auto Apply Tracker Rate",
        default=True,
    )
    fleetone_tracker_require_meter_on_transfer = fields.Boolean(
        string="Require Meter Snapshot on Transfer",
        default=False,
    )
    fleetone_tracker_allow_same_location_transfer = fields.Boolean(
        string="Allow Same-Location Transfer",
        default=False,
    )

