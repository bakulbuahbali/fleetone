# -*- coding: utf-8 -*-
"""External identity and Integration navigation on the canonical Unit master."""

from odoo import api, fields, models, _
from .common import is_internal_operation, require_manager, require_operator, require_viewer


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    integration_external_id = fields.Char(string="Integration External ID", index=True, tracking=True, help="Optional canonical Unit identifier used by external providers.")
    fleetone_integration_event_count = fields.Integer(compute="_compute_integration_counts")
    fleetone_telemetry_device_count = fields.Integer(compute="_compute_integration_counts")


    @api.model_create_multi
    def create(self, vals_list):
        if any(vals.get("integration_external_id") for vals in vals_list) and not is_internal_operation(self.env):
            require_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        if "integration_external_id" in vals and not is_internal_operation(self.env):
            require_manager(self.env)
        return super().write(vals)

    def _compute_integration_counts(self):
        Event=self.env["fleetone.integration.event"]; Device=self.env["fleetone.integration.telemetry.device"]
        for rec in self:
            rec.fleetone_integration_event_count=Event.search_count([("source_model","=",rec._name),("source_res_id","=",rec.id)])
            rec.fleetone_telemetry_device_count=Device.search_count([("vehicle_id","=",rec.id)])

    def action_open_integration_events(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Unit Integration Events"),"res_model":"fleetone.integration.event","view_mode":"list,form,kanban","domain":[("source_model","=",self._name),("source_res_id","=",self.id)]}
    def action_open_telemetry_devices(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Unit Telemetry Devices"),"res_model":"fleetone.integration.telemetry.device","view_mode":"list,form","domain":[("vehicle_id","=",self.id)]}
    def action_push_to_integration(self):
        self.ensure_one(); require_operator(self.env)
        return {"type":"ir.actions.act_window","name":_("Push Unit"),"res_model":"fleetone.integration.push.source.wizard","view_mode":"form","target":"new","context":{"default_source_type":"vehicle","default_source_model":self._name,"default_source_res_id":self.id}}
