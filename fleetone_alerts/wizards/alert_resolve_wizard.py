# -*- coding: utf-8 -*-
from odoo import fields, models
from odoo.exceptions import ValidationError
from ..models.common import require_alert_manager, require_alert_operator
class FleetOneAlertResolveWizard(models.TransientModel):
    _name = "fleetone.alert.resolve.wizard"
    _description = "Resolve / Dismiss FleetOne Alert"
    event_id = fields.Many2one("fleetone.alert.event", required=True, readonly=True)
    resolution_mode = fields.Selection([("resolve","Resolve"),("dismiss","Dismiss")], required=True, default="resolve", readonly=True)
    note = fields.Text(required=True)
    def action_confirm(self):
        self.ensure_one()
        if not (self.note or "").strip(): raise ValidationError("Reason / Resolution Note is required.")
        if self.resolution_mode == "dismiss":
            require_alert_manager(self.env); self.event_id._dismiss(self.note)
        else:
            require_alert_operator(self.env); self.event_id._resolve(self.note)
        return {"type":"ir.actions.act_window_close"}

