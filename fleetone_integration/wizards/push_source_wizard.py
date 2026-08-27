# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from ..models.common import require_operator
from ..services.adapter_registry import OUTBOUND_ADAPTERS, OUTBOUND_SELECTION
class FleetOneIntegrationPushSourceWizard(models.TransientModel):
    _name="fleetone.integration.push.source.wizard"
    _description="Push FleetOne Record to Integration"
    source_type=fields.Selection(OUTBOUND_SELECTION,required=True,readonly=True)
    source_model=fields.Char(required=True,readonly=True)
    source_res_id=fields.Integer(required=True,readonly=True)
    profile_id=fields.Many2one("fleetone.integration.sync.profile",required=True,domain="[('source_type','=',source_type),('state','=','active')]")
    process_now=fields.Boolean(default=True)
    note=fields.Text()
    def action_push(self):
        self.ensure_one(); require_operator(self.env)
        expected=OUTBOUND_ADAPTERS.get(self.source_type,(False,()))[0]
        if not expected or expected!=self.source_model: raise ValidationError(_("Source identity does not match the fixed Integration adapter."))
        if self.profile_id.source_type!=self.source_type: raise ValidationError(_("Sync Profile source type does not match this record."))
        record=self.env[self.source_model].browse(self.source_res_id).exists()
        if not record: raise UserError(_("Source record no longer exists or is not accessible."))
        if "company_id" in record._fields and record.company_id and record.company_id!=self.profile_id.company_id: raise AccessError(_("Source record and Sync Profile must belong to the same company."))
        event,created=self.env["fleetone.integration.event"]._queue_outbound_record(self.profile_id,record)
        if self.note and created: event.message_post(body=_("Manual push note: %s") % self.note)
        if self.process_now and event.state!="done": event._process_event(from_scheduler=False)
        return {"type":"ir.actions.act_window","name":_("Integration Event"),"res_model":"fleetone.integration.event","res_id":event.id,"view_mode":"form","target":"current"}
