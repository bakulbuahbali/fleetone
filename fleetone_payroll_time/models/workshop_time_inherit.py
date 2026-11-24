# -*- coding: utf-8 -*-
from odoo import fields, models, _

class FleetOneWorkshopTimeEntry(models.Model):
    _inherit = "fleetone.workshop.time.entry"

    payroll_time_line_count = fields.Integer(compute="_compute_payroll_time_line_count")
    def _compute_payroll_time_line_count(self):
        Line=self.env["fleetone.payroll.time.line"]
        for rec in self: rec.payroll_time_line_count=Line.search_count([("workshop_time_entry_id","=",rec.id)])
    def action_view_payroll_time_context(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Time Context"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form","domain":[("workshop_time_entry_id","=",self.id)]}

