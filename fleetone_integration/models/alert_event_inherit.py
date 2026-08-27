# -*- coding: utf-8 -*-
"""Publish Alert evidence without taking Alert lifecycle ownership."""
from odoo import fields, models, _
from .common import require_operator, require_viewer
class FleetOneAlertEvent(models.Model):
    _inherit="fleetone.alert.event"
    fleetone_integration_event_count=fields.Integer(compute="_compute_integration_event_count")
    def _compute_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self: rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])
    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Alert Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}
    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env); return {"type":"ir.actions.act_window","name":_("Push Alert"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"alert_event","default_source_model":self._name,"default_source_res_id":self.id}}
