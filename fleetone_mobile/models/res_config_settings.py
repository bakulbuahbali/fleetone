
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_mobile_access_ttl_seconds = fields.Integer(
        string="Mobile Access Token Lifetime (seconds)",
        config_parameter="fleetone_mobile.access_ttl_seconds", default=900,
    )
    fleetone_mobile_refresh_ttl_seconds = fields.Integer(
        string="Mobile Refresh Token Lifetime (seconds)",
        config_parameter="fleetone_mobile.refresh_ttl_seconds", default=2592000,
    )
    fleetone_mobile_sync_max_attempts = fields.Integer(
        string="Mobile Sync Maximum Attempts",
        config_parameter="fleetone_mobile.sync_max_attempts", default=3,
    )
    fleetone_mobile_media_max_mb = fields.Integer(
        string="Mobile Media Maximum Size (MB)",
        config_parameter="fleetone_mobile.media_max_mb", default=12,
    )

    @api.constrains(
        "fleetone_mobile_access_ttl_seconds", "fleetone_mobile_refresh_ttl_seconds",
        "fleetone_mobile_sync_max_attempts", "fleetone_mobile_media_max_mb",
    )
    def _check_mobile_settings(self):
        for settings in self:
            if not 60 <= settings.fleetone_mobile_access_ttl_seconds <= 86400:
                raise ValidationError(_("Mobile Access Token Lifetime must be between 60 and 86400 seconds."))
            if not 3600 <= settings.fleetone_mobile_refresh_ttl_seconds <= 31536000:
                raise ValidationError(_("Mobile Refresh Token Lifetime must be between 3600 and 31536000 seconds."))
            if not 1 <= settings.fleetone_mobile_sync_max_attempts <= 10:
                raise ValidationError(_("Mobile Sync Maximum Attempts must be between 1 and 10."))
            if not 1 <= settings.fleetone_mobile_media_max_mb <= 100:
                raise ValidationError(_("Mobile Media Maximum Size must be between 1 and 100 MB."))

