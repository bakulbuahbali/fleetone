# -*- coding: utf-8 -*-
"""Secured publication of Dashboard aggregates; Dashboard evidence stays read-only."""
from odoo import fields, models, _
from .common import require_operator, require_viewer
from odoo.exceptions import UserError
class FleetOneDashboardWorkspace(models.Model):
    _inherit="fleetone.dashboard.workspace"
    fleetone_integration_event_count=fields.Integer(compute="_compute_integration_event_count")
    def _compute_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self: rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])
    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env); return {"type":"ir.actions.act_window","name":_("Dashboard Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}
    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env)
        if self.state != "active":
            raise UserError(_("Only Active Dashboard Workspaces may be published externally."))
        return {"type":"ir.actions.act_window","name":_("Publish Dashboard"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"dashboard_workspace","default_source_model":self._name,"default_source_res_id":self.id}}
