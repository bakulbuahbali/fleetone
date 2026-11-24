


# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOneFuelVoidWizard(models.TransientModel):
    _name = "fleetone.fuel.void.wizard"
    _description = "Void / Reverse Fuel Ticket"

    ticket_id = fields.Many2one("fleetone.fuel.ticket", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if not (self.reason or "").strip():
            raise ValidationError(_("A void/reversal reason is required."))
        return self.ticket_id._void_with_reason(self.reason)
