# -*- coding: utf-8 -*-
from odoo import fields, models, _

class FleetOneTrip(models.Model):
    _inherit = "fleetone.trip"
    payroll_time_line_count = fields.Integer(compute="_compute_payroll_time_line_count")
    def _compute_payroll_time_line_count(self):
        Line=self.env["fleetone.payroll.time.line"]
        for rec in self: rec.payroll_time_line_count=Line.search_count([("trip_id","=",rec.id)])
    def action_view_payroll_time_context(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Time Context"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form","domain":[("trip_id","=",self.id)]}

