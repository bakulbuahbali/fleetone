# -*- coding: utf-8 -*-
from odoo import fields, models
from odoo.exceptions import ValidationError
from ..models.common import require_alert_operator
class FleetOneAlertAcknowledgeWizard(models.TransientModel):
    _name = "fleetone.alert.acknowledge.wizard"
    _description = "Acknowledge FleetOne Alert"
    event_id = fields.Many2one("fleetone.alert.event", required=True, readonly=True)
    note = fields.Text(required=True)
    def action_confirm(self):
        self.ensure_one(); require_alert_operator(self.env)
        if not (self.note or "").strip(): raise ValidationError("Acknowledgement Note is required.")
        self.event_id._acknowledge(self.note)
        return {"type":"ir.actions.act_window_close"}

