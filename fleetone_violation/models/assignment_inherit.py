# -*- coding: utf-8 -*-
"""Read-only violation context on Assignment; Assignment lifecycle remains untouched."""

from odoo import fields, models, _


class FleetOneAssignment(models.Model):
    _inherit = "fleetone.assignment"

    violation_count = fields.Integer(compute="_compute_violation_count")

    def _compute_violation_count(self):
        Violation=self.env["fleetone.driver.violation"]
        for record in self:
            record.violation_count=Violation.search_count([("assignment_id","=",record.id)])

    def action_view_violations(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Assignment Violations"),"res_model":"fleetone.driver.violation","view_mode":"list,form,kanban,calendar","domain":[("assignment_id","=",self.id)],"context":{"default_assignment_id":self.id,"default_company_id":self.company_id.id}}
