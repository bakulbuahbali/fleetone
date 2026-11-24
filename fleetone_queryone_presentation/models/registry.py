"""Only these reviewed recipes can be dispatched; no editable Python is executed."""
from odoo import models
from ..recipes import PROFILES


class PresentationHandlerRegistry(models.AbstractModel):
    _inherit = 'queryone.handler.registry'

    def _get_handlers(self):
        handlers = super()._get_handlers()
        for profile in PROFILES:
            handlers['fleetone.presentation.' + profile] = {
                'model': 'fleetone.presentation.service',
                'method': '_queryone_handler_' + profile,
                'reset_safe': False,
            }
        return handlers
