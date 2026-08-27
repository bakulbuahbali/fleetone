# -*- coding: utf-8 -*-
"""FleetOne Integration settings with real runtime consumers."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fleetone_integration_queue_batch_size = fields.Integer(
        string="Integration Queue Batch Size",
        config_parameter="fleetone_integration.queue_batch_size",
        default=200,
    )
    fleetone_integration_max_payload_kb = fields.Integer(
        string="Maximum Inbound Payload (KiB)",
        config_parameter="fleetone_integration.max_payload_kb",
        default=2048,
        help="Authenticated webhook payloads larger than this value are rejected before evidence creation.",
    )
    fleetone_integration_allow_insecure_http = fields.Boolean(
        string="Allow HTTP Endpoints (Development Only)",
        config_parameter="fleetone_integration.allow_insecure_http",
        default=False,
        help="Production endpoints should remain HTTPS. Exact Allowed Host enforcement still applies.",
    )

    @api.constrains("fleetone_integration_queue_batch_size", "fleetone_integration_max_payload_kb")
    def _check_integration_settings(self):
        for settings in self:
            if settings.fleetone_integration_queue_batch_size < 1 or settings.fleetone_integration_queue_batch_size > 2000:
                raise ValidationError(_("Integration Queue Batch Size must be between 1 and 2000."))
            if settings.fleetone_integration_max_payload_kb < 64 or settings.fleetone_integration_max_payload_kb > 10240:
                raise ValidationError(_("Maximum Inbound Payload must be between 64 and 10240 KiB."))
