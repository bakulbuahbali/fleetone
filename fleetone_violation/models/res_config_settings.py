# -*- coding: utf-8 -*-
"""Small policy defaults; no dynamic code or arbitrary-domain execution."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_violation_default_fine_due_days = fields.Integer(
        string="Default Fine Due Days",
        config_parameter="fleetone_violation.default_fine_due_days",
        default=30,
    )
    fleetone_violation_default_appeal_days = fields.Integer(
        string="Default Appeal Days",
        config_parameter="fleetone_violation.default_appeal_days",
        default=14,
    )
    fleetone_violation_followup_enabled = fields.Boolean(
        string="Violation Follow-up Activities",
        config_parameter="fleetone_violation.followup_enabled",
        default=True,
    )

    @api.constrains("fleetone_violation_default_fine_due_days", "fleetone_violation_default_appeal_days")
    def _check_violation_days(self):
        for record in self:
            if record.fleetone_violation_default_fine_due_days < 0 or record.fleetone_violation_default_appeal_days < 0:
                raise ValidationError(_("Violation default day values cannot be negative."))
