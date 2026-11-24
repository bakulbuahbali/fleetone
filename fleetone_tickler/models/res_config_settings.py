
# -*- coding: utf-8 -*-
"""Tickler-specific defaults; shared Base warning buffer remains Base-owned."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_tickler_default_lead_days = fields.Integer(
        string="Default Tickler Warning Lead Days",
        config_parameter="fleetone_tickler.default_lead_days",
        default=0,
    )
    fleetone_tickler_default_escalation_days = fields.Integer(
        string="Default Tickler Escalation Days",
        config_parameter="fleetone_tickler.default_escalation_days",
        default=0,
    )
    fleetone_tickler_auto_activity = fields.Boolean(
        string="Create Due Tickler Activities",
        config_parameter="fleetone_tickler.auto_activity",
        default=True,
    )

    @api.constrains("fleetone_tickler_default_lead_days", "fleetone_tickler_default_escalation_days")
    def _check_tickler_nonnegative_defaults(self):
        for record in self:
            if record.fleetone_tickler_default_lead_days < 0 or record.fleetone_tickler_default_escalation_days < 0:
                raise ValidationError(_("Tickler default day values cannot be negative."))



