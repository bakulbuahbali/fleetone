# -*- coding: utf-8 -*-
"""Preserved Tracker Unit outbound bridge plus Integration navigation."""

from odoo import fields, models, _
from .common import require_operator, require_viewer


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    fleetone_integration_event_count = fields.Integer(compute="_compute_integration_event_count")

    def _compute_integration_event_count(self):
        Event=self.env["fleetone.integration.event"]
        for rec in self:
            rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])

    def _prepare_external_integration_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "vehicle_name": self.vehicle_name,
            "vehicle_license_plate": self.vehicle_license_plate,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tracker_enabled": self.tracker_enabled,
            "current_location_code": self.current_location_code,
            "current_location_name": self.current_location_name,
            "last_transfer_datetime": self.last_transfer_datetime,
        }

    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tracker Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form,kanban","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}

    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env)
        return {"type":"ir.actions.act_window","name":_("Push Tracker Unit"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"tracker_unit","default_source_model":self._name,"default_source_res_id":self.id}}
