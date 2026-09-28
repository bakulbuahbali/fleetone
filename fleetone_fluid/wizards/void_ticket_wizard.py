
# -*- coding: utf-8 -*-
"""Manager-only Fluid Ticket void/reversal reason capture."""

from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneFluidVoidWizard(models.TransientModel):
    _name = "fleetone.fluid.void.wizard"
    _description = "Void FleetOne Fluid Ticket"

    ticket_id = fields.Many2one(
        "fleetone.fluid.ticket", required=True, readonly=True, ondelete="cascade"
    )
    reason = fields.Text(required=True)

    def action_confirm_void(self):
        self.ensure_one()
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("fleetone_fluid.group_fleetone_fluid_manager")
        ):
            raise AccessError(_("FleetOne Fluid Manager access is required."))
        if not (self.reason or "").strip():
            raise ValidationError(_("Void Reason is required."))
        return self.ticket_id._void_with_reason(self.reason)

