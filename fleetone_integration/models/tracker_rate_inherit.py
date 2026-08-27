# -*- coding: utf-8 -*-
"""Exact original Tracker Rate Integration contract, hardened with evidence navigation."""

from odoo import fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal_operation, require_manager, require_operator, require_viewer


class FleetoneTrackerRate(models.Model):
    _inherit = "fleetone.tracker.rate"

    external_sync_enabled = fields.Boolean(string="External Sync Enabled", default=False, help="Enable export/import of tracker rate profile to governed external systems.")
    external_source = fields.Char(string="External Source", help="Optional external source/provider name.")
    external_reference = fields.Char(string="External Reference", help="Optional external identifier in third-party system.")
    last_external_sync_at = fields.Datetime(string="Last External Sync At", readonly=True, copy=False)
    integration_note = fields.Text(string="Integration Note", help="Operational note for external Integration ownership.")
    fleetone_integration_event_count = fields.Integer(compute="_compute_integration_event_count")

    def _compute_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self:
            rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])

    def write(self, vals):
        integration_fields={"external_sync_enabled","external_source","external_reference","last_external_sync_at","integration_note"}
        if integration_fields.intersection(vals) and not is_internal_operation(self.env):
            require_manager(self.env)
            if "last_external_sync_at" in vals:
                raise AccessError(_("Last External Sync At is Integration evidence and cannot be edited directly."))
        return super().write(vals)

    def _prepare_external_rate_payload(self):
        self.ensure_one()
        payload = self._prepare_rate_export_payload()
        payload.update({
            "external_sync_enabled": self.external_sync_enabled,
            "external_source": self.external_source,
            "external_reference": self.external_reference,
        })
        return payload

    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Rate Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form,kanban","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}

    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env)
        return {"type":"ir.actions.act_window","name":_("Push Tracker Rate"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"tracker_rate","default_source_model":self._name,"default_source_res_id":self.id}}
