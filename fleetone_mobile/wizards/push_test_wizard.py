
# -*- coding: utf-8 -*-
from odoo import fields, models, _

from ..models.common import require_mobile_supervisor


class FleetOneMobilePushTestWizard(models.TransientModel):
    _name = "fleetone.mobile.push.test.wizard"
    _description = "FleetOne Mobile Test Message"

    device_id = fields.Many2one("fleetone.mobile.device", required=True, readonly=True)
    title = fields.Char(required=True, default="FleetOne Mobile Test")
    body = fields.Text(required=True, default="Your trusted FleetOne Mobile Device can receive backend inbox messages.")

    def action_send(self):
        self.ensure_one()
        require_mobile_supervisor(self.env)
        message = self.env["fleetone.mobile.push"]._enqueue(
            user=self.device_id.user_id,
            company=self.device_id.company_id,
            device=self.device_id,
            title=self.title,
            body=self.body,
            category="system",
            source_model="fleetone.mobile.device",
            source_res_id=self.device_id.id,
            source_reference=self.device_id.display_name,
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Mobile Inbox Message"),
            "res_model": "fleetone.mobile.push",
            "res_id": message.id,
            "view_mode": "form",
            "target": "current",
        }

