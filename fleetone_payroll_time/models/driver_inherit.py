# -*- coding: utf-8 -*-
from odoo import fields, models, _

class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    payroll_time_line_count = fields.Integer(compute="_compute_payroll_time_counts")
    time_tracker_count = fields.Integer(compute="_compute_payroll_time_counts")
    payroll_productivity_count = fields.Integer(compute="_compute_payroll_time_counts")

    def _compute_payroll_time_counts(self):
        Line=self.env["fleetone.payroll.time.line"]; Time=self.env["fleetone.driver.time"]; Prod=self.env["fleetone.payroll.productivity"]
        for rec in self:
            rec.payroll_time_line_count=Line.search_count([("driver_id","=",rec.id)])
            rec.time_tracker_count=Time.search_count([("driver_id","=",rec.id)])
            rec.payroll_productivity_count=Prod.search_count([("driver_id","=",rec.id)])

    def action_view_payroll_time_lines(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Time"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form,pivot,graph","domain":[("driver_id","=",self.id)]}
    def action_view_time_tracker_entries(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Time Tracker"),"res_model":"fleetone.driver.time","view_mode":"list,form,calendar,pivot,graph","domain":[("driver_id","=",self.id)]}
    def action_view_payroll_productivity(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Productivity"),"res_model":"fleetone.payroll.productivity","view_mode":"list,form,pivot,graph","domain":[("driver_id","=",self.id)]}

