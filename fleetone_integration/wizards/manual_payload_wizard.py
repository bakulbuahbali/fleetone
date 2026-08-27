# -*- coding: utf-8 -*-
import hashlib, uuid
from odoo import fields, models, _
from odoo.exceptions import ValidationError
from ..models.common import internal_context, redact_payload, require_operator, safe_json_dumps, safe_json_loads
from ..services.adapter_registry import INBOUND_SELECTION

class FleetOneIntegrationManualPayloadWizard(models.TransientModel):
    _name="fleetone.integration.manual.payload.wizard"
    _description="Submit Manual Integration Payload"
    channel_id=fields.Many2one("fleetone.integration.channel",required=True,domain="[('direction','in',['inbound','bidirectional']),('state','=','active')]")
    adapter_type=fields.Selection(INBOUND_SELECTION,required=True,default="generic_webhook")
    external_event_id=fields.Char()
    payload_json=fields.Text(required=True,default="{}")
    process_now=fields.Boolean(default=True)
    note=fields.Text()
    def action_submit(self):
        self.ensure_one(); require_operator(self.env)
        payload=safe_json_loads(self.payload_json)
        if self.adapter_type != self.channel_id.inbound_adapter_type:
            raise ValidationError(_("Manual payload adapter must match the Channel inbound adapter."))
        text = safe_json_dumps(redact_payload(payload))
        if len(text.encode("utf-8")) > self.channel_id._max_payload_bytes():
            raise ValidationError(_("Manual payload exceeds the configured inbound payload limit."))
        digest=hashlib.sha256(text.encode("utf-8")).hexdigest()
        idem=(self.external_event_id or f"MANUAL:{uuid.uuid4().hex}").strip()
        existing=self.env["fleetone.integration.event"].search([("channel_id","=",self.channel_id.id),("idempotency_key","=",idem)],limit=1)
        if existing: raise ValidationError(_("An Integration Event already uses this External Event ID."))
        event=self.env["fleetone.integration.event"].sudo().with_context(**internal_context()).create({"company_id":self.channel_id.company_id.id,"channel_id":self.channel_id.id,"direction":"inbound","adapter_type":self.adapter_type,"external_event_id":self.external_event_id or False,"idempotency_key":idem,"payload_hash":digest,"payload_json":text,"state":"received"})
        if self.process_now: event.with_user(self.env.user)._process_event(from_scheduler=False)
        return {"type":"ir.actions.act_window","name":_("Integration Event"),"res_model":"fleetone.integration.event","res_id":event.id,"view_mode":"form","target":"current"}
