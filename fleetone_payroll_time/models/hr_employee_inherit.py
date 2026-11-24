# -*- coding: utf-8 -*-
from odoo import fields, models, _

class HrEmployee(models.Model):
    _inherit = "hr.employee"

    fleetone_payroll_time_count = fields.Integer(compute="_compute_fleetone_payroll_counts")
    fleetone_time_tracker_count = fields.Integer(compute="_compute_fleetone_payroll_counts")

    def _compute_fleetone_payroll_counts(self):
        Line=self.env["fleetone.payroll.time.line"]; Time=self.env["fleetone.driver.time"]
        for rec in self:
            rec.fleetone_payroll_time_count=Line.search_count([("employee_id","=",rec.id)])
            rec.fleetone_time_tracker_count=Time.search_count([("employee_id","=",rec.id)])

    def action_fleetone_payroll_time(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("FleetOne Payroll Time"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form,pivot,graph","domain":[("employee_id","=",self.id)]}
    def action_fleetone_time_tracker(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("FleetOne Time Tracker"),"res_model":"fleetone.driver.time","view_mode":"list,form,calendar,pivot,graph","domain":[("employee_id","=",self.id)]}

