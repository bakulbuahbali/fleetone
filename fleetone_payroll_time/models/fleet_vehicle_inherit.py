# -*- coding: utf-8 -*-
from odoo import fields, models, _

class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_payroll_time_count = fields.Integer(compute="_compute_fleetone_payroll_time_count")

    def _compute_fleetone_payroll_time_count(self):
        Line=self.env["fleetone.payroll.time.line"]
        for rec in self:
            rec.fleetone_payroll_time_count=Line.search_count([("vehicle_id","=",rec.id)])

    def action_view_fleetone_payroll_time(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Time Context"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form,pivot,graph","domain":[("vehicle_id","=",self.id)]}

