

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import ValidationError

class FleetOneRepairReopenWizard(models.TransientModel):
    _name = "fleetone.repair.reopen.wizard"
    _description = "Reopen FleetOne Repair Order"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if not (self.reason or "").strip():
            raise ValidationError(_("Reopen Reason is required."))
        result = self.repair_order_id._reopen_from_wizard(self)
        if isinstance(result, dict):
            return result
        return {"type":"ir.actions.act_window_close"}


