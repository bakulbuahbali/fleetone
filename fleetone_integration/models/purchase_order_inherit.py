# -*- coding: utf-8 -*-
"""EDI transport metadata on Purchase Orders; Purchase remains lifecycle owner."""
from odoo import fields, models, _
from .common import is_internal_operation, require_operator, require_viewer

class PurchaseOrder(models.Model):
    _inherit="purchase.order"
    fleetone_integration_external_ref=fields.Char(string="External EDI Reference",index=True,copy=False)
    fleetone_integration_status=fields.Char(string="Integration Status",copy=False)
    fleetone_integration_message=fields.Text(string="Integration Message",copy=False)
    fleetone_integration_last_sync_at=fields.Datetime(string="Last Integration Sync",readonly=True,copy=False)
    fleetone_integration_event_count=fields.Integer(compute="_compute_integration_event_count")
    def write(self, vals):
        protected = {
            "fleetone_integration_external_ref", "fleetone_integration_status",
            "fleetone_integration_message", "fleetone_integration_last_sync_at",
        }
        if protected.intersection(vals) and not is_internal_operation(self.env):
            from odoo.exceptions import AccessError
            raise AccessError(_("Integration transport metadata can only be updated by the governed Integration engine."))
        return super().write(vals)

    def _compute_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self: rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])
    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Purchase Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}
    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env); return {"type":"ir.actions.act_window","name":_("Push Purchase Order"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"purchase_order","default_source_model":self._name,"default_source_res_id":self.id}}
