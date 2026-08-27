# -*- coding: utf-8 -*-
"""Activate the Vendor-owned future connector hook without moving Vendor ownership."""

from odoo import fields, models, _
from .common import require_operator, require_viewer


class FleetOneVendor(models.Model):
    _inherit = "fleetone.vendor"

    fleetone_integration_event_count = fields.Integer(compute="_compute_fleetone_integration_event_count")

    def _compute_fleetone_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self:
            rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])

    def _integration_sync_record(self):
        """Vendor #3 explicitly published this hook for a future connector.

        Integration #38 consumes it by queuing every matching active Vendor profile;
        it does not change Vendor lifecycle or protected sync evidence directly.
        """
        queued=False
        Profile=self.env["fleetone.integration.sync.profile"].sudo()
        for vendor in self:
            company=vendor.company_id or self.env.company
            profiles=Profile.search([("company_id","=",company.id),("source_type","=","vendor"),("state","=","active")])
            for profile in profiles:
                user=profile.channel_id.run_as_user_id
                if not user: continue
                source=self.with_user(user).with_company(company).browse(vendor.id).exists()
                if not source: continue
                self.env["fleetone.integration.event"]._queue_outbound_record(profile,source)
                queued=True
        return queued

    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Vendor Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form,kanban","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}
    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env)
        return {"type":"ir.actions.act_window","name":_("Push Vendor"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"vendor","default_source_model":self._name,"default_source_res_id":self.id}}
