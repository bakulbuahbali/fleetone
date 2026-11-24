

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_repair_viewer, require_repair_user

class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_repair_order_count = fields.Integer(compute="_compute_repair_counts")
    fleetone_open_repair_count = fields.Integer(compute="_compute_repair_counts")

    def _compute_repair_counts(self):
        Order = self.env["fleetone.repair.order"]
        for vehicle in self:
            vehicle.fleetone_repair_order_count = Order.search_count([("vehicle_id", "=", vehicle.id)])
            vehicle.fleetone_open_repair_count = Order.search_count([
                ("vehicle_id", "=", vehicle.id), ("state", "not in", ["closed", "cancelled"])
            ])

    def action_view_repair_orders(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Repair Orders"),
                "res_model":"fleetone.repair.order","view_mode":"list,kanban,form",
                "domain":[("vehicle_id","=",self.id)],
                "context":{"default_vehicle_id":self.id,"default_company_id":self.company_id.id}}

    def action_view_open_repairs(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Open Repairs"),
                "res_model":"fleetone.repair.order","view_mode":"list,kanban,form",
                "domain":[("vehicle_id","=",self.id),("state","not in",["closed","cancelled"])],
                "context":{"default_vehicle_id":self.id,"default_company_id":self.company_id.id}}

    def action_create_repair_order(self):
        self.ensure_one(); require_repair_user(self.env)
        return {"type":"ir.actions.act_window","name":_("New Repair Order"),
                "res_model":"fleetone.repair.order","view_mode":"form",
                "context":{"default_vehicle_id":self.id,"default_company_id":self.company_id.id}}


