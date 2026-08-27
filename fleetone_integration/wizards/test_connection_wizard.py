# -*- coding: utf-8 -*-
import hashlib
import uuid
from odoo import fields, models, _
from odoo.exceptions import UserError
from ..models.common import internal_context, require_operator, safe_json_dumps

class FleetOneIntegrationTestConnectionWizard(models.TransientModel):
    _name="fleetone.integration.test.connection.wizard"
    _description="Test FleetOne Integration Connection"
    channel_id=fields.Many2one("fleetone.integration.channel",required=True,domain="[('direction','in',['outbound','bidirectional'])]")
    result_state=fields.Selection([("pending","Pending"),("success","Success"),("failed","Failed")],default="pending",readonly=True)
    result_message=fields.Text(readonly=True)
    event_id=fields.Many2one("fleetone.integration.event",readonly=True)
    def action_test(self):
        self.ensure_one(); require_operator(self.env)
        if self.channel_id.state!="active": raise UserError(_("Activate the Channel before testing it."))
        payload=safe_json_dumps({"event_type":"fleetone_connection_test","timestamp":fields.Datetime.to_string(fields.Datetime.now())})
        idem=f"TEST:{uuid.uuid4().hex}"
        event=self.env["fleetone.integration.event"].sudo().with_context(**internal_context()).create({"company_id":self.channel_id.company_id.id,"channel_id":self.channel_id.id,"direction":"outbound","adapter_type":"connection_test","idempotency_key":idem,"payload_hash":hashlib.sha256(payload.encode()).hexdigest(),"payload_json":payload,"state":"queued"})
        try:
            event.with_user(self.env.user)._process_event(from_scheduler=False)
            self.write({"result_state":"success","result_message":_("Connection test completed successfully."),"event_id":event.id})
        except Exception as exc:
            self.write({"result_state":"failed","result_message":str(exc),"event_id":event.id})
        return {"type":"ir.actions.act_window","name":_("Connection Test"),"res_model":self._name,"res_id":self.id,"view_mode":"form","target":"new"}
    def action_open_event(self):
        self.ensure_one(); require_operator(self.env)
        return {"type":"ir.actions.act_window","name":_("Test Event"),"res_model":"fleetone.integration.event","res_id":self.event_id.id,"view_mode":"form","target":"current"}
