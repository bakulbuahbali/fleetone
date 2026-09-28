# -*- coding: utf-8 -*-
"""Company-level FleetOne Meter policy."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    fleetone_meter_auto_create_primary = fields.Boolean(
        string="Auto-create Primary Meter for New Units",
        default=True,
    )
    fleetone_meter_tracker_transfer_mode = fields.Selection(
        [
            ("none", "Do Not Create Meter Reading"),
            ("draft", "Create Draft Meter Reading"),
            ("post", "Create and Post Meter Reading"),
        ],
        string="Tracker Transfer Meter Bridge",
        default="draft",
        required=True,
    )
    fleetone_meter_default_max_backdate_days = fields.Integer(
        string="Default Meter Back-date Days", default=365,
    )
    fleetone_meter_tracker_variance_warning = fields.Float(
        string="Tracker/Meter Variance Warning", digits=(16, 4), default=0.0,
        help="Zero disables variance threshold warnings.",
    )


    @api.constrains("fleetone_meter_default_max_backdate_days", "fleetone_meter_tracker_variance_warning")
    def _check_meter_policy_values(self):
        for company in self:
            if company.fleetone_meter_default_max_backdate_days < 0:
                raise ValidationError(_("Default Meter Back-date Days cannot be negative."))
            if company.fleetone_meter_tracker_variance_warning < 0:
                raise ValidationError(_("Tracker/Meter Variance Warning cannot be negative."))

