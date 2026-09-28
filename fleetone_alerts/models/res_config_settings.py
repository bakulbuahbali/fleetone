# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_alerts_auto_evaluate = fields.Boolean(
        string="Auto-evaluate FleetOne Alerts",
        config_parameter="fleetone_alerts.auto_evaluate",
        default=True,
    )
    fleetone_alerts_batch_size = fields.Integer(
        string="Alert Evaluation Batch Size",
        config_parameter="fleetone_alerts.batch_size",
        default=500,
    )
    fleetone_alerts_default_cooldown_hours = fields.Integer(
        string="Default Alert Cooldown Hours",
        config_parameter="fleetone_alerts.default_cooldown_hours",
        default=24,
    )
    fleetone_alerts_auto_daily_digest = fields.Boolean(
        string="Prepare Daily Alert Digests",
        config_parameter="fleetone_alerts.auto_daily_digest",
        default=True,
    )

    @api.constrains("fleetone_alerts_batch_size", "fleetone_alerts_default_cooldown_hours")
    def _check_alert_settings(self):
        for settings in self:
            if settings.fleetone_alerts_batch_size < 1 or settings.fleetone_alerts_batch_size > 5000:
                raise ValidationError(_("Alert Evaluation Batch Size must be between 1 and 5000."))
            if settings.fleetone_alerts_default_cooldown_hours < 0 or settings.fleetone_alerts_default_cooldown_hours > 8760:
                raise ValidationError(_("Default Alert Cooldown Hours must be between 0 and 8760."))

