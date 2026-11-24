# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). The active predecessor bridge is preserved.
from odoo import fields, models, _

class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    payroll_time_line_count = fields.Integer(compute="_compute_payroll_time_line_count")

    def _prepare_payroll_time_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_duration_hours": self.current_duration_hours,
            "current_duration_days": self.current_duration_days,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
        }

    def _compute_payroll_time_line_count(self):
        Line=self.env["fleetone.payroll.time.line"]
        for rec in self:
            rec.payroll_time_line_count=Line.search_count([("vehicle_id","=",rec.vehicle_id.id)]) if rec.vehicle_id else 0

    def action_view_payroll_time_context(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Payroll Time Context"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form,pivot,graph","domain":[("vehicle_id","=",self.vehicle_id.id)]} if self.vehicle_id else False

