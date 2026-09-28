# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_license_cert_default_reminder_days = fields.Integer(
        string="Default Reminder Days",
        config_parameter="fleetone_license_cert.default_reminder_days",
        default=30,
    )
    fleetone_license_cert_require_attachment_before_activation = fields.Boolean(
        string="Require Attachment Before Activation",
        config_parameter="fleetone_license_cert.require_attachment_before_activation",
        default=False,
    )
    fleetone_license_cert_schedule_activities = fields.Boolean(
        string="Schedule Expiry Activities",
        config_parameter="fleetone_license_cert.schedule_activities",
        default=True,
    )

