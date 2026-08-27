# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from ..models.common import require_operator
class FleetOneIntegrationRetryEventsWizard(models.TransientModel):
    _name="fleetone.integration.retry.events.wizard"
    _description="Retry FleetOne Integration Events"
    event_ids=fields.Many2many("fleetone.integration.event","fo_int_retry_event_rel","wizard_id","event_id",required=True,domain="[('state','in',['retry','failed','dead_letter'])]")
    process_now=fields.Boolean(default=True)
    note=fields.Text(required=True)
    def action_confirm(self):
        self.ensure_one(); require_operator(self.env)
        if not self.event_ids: raise UserError(_("Select at least one Integration Event."))
        for event in self.event_ids:
            event._internal_write({"state":"queued","next_retry_at":False,"error_message":False,"queued_at":fields.Datetime.now()})
            event.message_post(body=_("Manual retry requested: %s") % self.note)
            if self.process_now: event._process_event(from_scheduler=False)
        return {"type":"ir.actions.act_window","name":_("Retried Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form","domain":[("id","in",self.event_ids.ids)]}
