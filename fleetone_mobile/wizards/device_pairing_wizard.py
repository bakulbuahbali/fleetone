
# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_mobile_manager


class FleetOneMobileDevicePairingWizard(models.TransientModel):
    _name = "fleetone.mobile.device.pairing.wizard"
    _description = "FleetOne Mobile Device Pairing"

    device_id = fields.Many2one("fleetone.mobile.device", required=True, readonly=True)
    validity_minutes = fields.Integer(default=10, required=True)
    pairing_code = fields.Char(readonly=True, copy=False)
    expires_at = fields.Datetime(readonly=True)
    instructions = fields.Text(readonly=True)

    def action_generate(self):
        self.ensure_one()
        require_mobile_manager(self.env)
        if self.validity_minutes < 1 or self.validity_minutes > 60:
            raise UserError(_("Pairing validity must be between 1 and 60 minutes."))
        raw = self.device_id._issue_pairing_code(self.validity_minutes)
        self.write({
            "pairing_code": raw,
            "expires_at": self.device_id.pairing_expires_at,
            "instructions": _(
                "Give this one-time code only to the assigned user. The raw code is not stored and disappears when this wizard closes."
            ),
        })
        return {
            "type": "ir.actions.act_window",
            "name": _("Device Pairing Code"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

