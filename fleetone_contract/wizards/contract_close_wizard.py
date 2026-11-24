
# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOneContractCloseWizard(models.TransientModel):
    _name = "fleetone.contract.close.wizard"
    _description = "Close / Cancel FleetOne Contract"

    contract_id = fields.Many2one("fleetone.contract", required=True, readonly=True)
    action_type = fields.Selection([("close", "Close"), ("cancel", "Cancel")], default="close", required=True)
    close_date = fields.Date(required=True, default=fields.Date.context_today)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if not self.reason or not self.reason.strip():
            raise ValidationError(_("Reason is required."))
        return self.contract_id._close_contract(self.close_date, self.reason, cancel=self.action_type == "cancel")

