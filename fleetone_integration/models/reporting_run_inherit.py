# -*- coding: utf-8 -*-
"""Secured external publication of completed Reporting evidence."""
from odoo import fields, models, _
from odoo.exceptions import UserError
from .common import require_operator, require_viewer
class FleetoneReportingRun(models.Model):
    _inherit="fleetone.reporting.run"
    fleetone_integration_event_count=fields.Integer(compute="_compute_integration_event_count")
    def _compute_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self: rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])
    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Report Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}
    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env)
        if self.state!="done": raise UserError(_("Only completed Reporting Runs may be published externally."))
        return {"type":"ir.actions.act_window","name":_("Publish Reporting Run"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"reporting_run","default_source_model":self._name,"default_source_res_id":self.id}}
