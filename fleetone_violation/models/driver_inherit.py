# -*- coding: utf-8 -*-
"""Violation/point navigation on the canonical FleetOne Driver Master."""

from odoo import fields, models, _


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    violation_count = fields.Integer(compute="_compute_violation_metrics")
    open_violation_count = fields.Integer(compute="_compute_violation_metrics")
    violation_point_balance = fields.Float(compute="_compute_violation_metrics", string="Violation Points")
    latest_violation_date = fields.Date(compute="_compute_violation_metrics")

    def _compute_violation_metrics(self):
        Violation=self.env["fleetone.driver.violation"]
        Ledger=self.env["fleetone.violation.point.ledger"]
        for driver in self:
            violations=Violation.search([("driver_id","=",driver.id)])
            driver.violation_count=len(violations)
            driver.open_violation_count=len(violations.filtered(lambda item:item.state not in ("closed","cancelled")))
            driver.latest_violation_date=max(violations.mapped("violation_date"),default=False)
            driver.violation_point_balance=sum(Ledger.search([("driver_id","=",driver.id)]).mapped("signed_points"))

    def action_view_fleetone_violations(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Driver Violations"),"res_model":"fleetone.driver.violation","view_mode":"list,form,kanban,calendar","domain":[("driver_id","=",self.id)],"context":{"default_driver_id":self.id,"default_company_id":self.company_id.id}}

    def action_view_fleetone_violation_points(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Driver Violation Points"),"res_model":"fleetone.violation.point.ledger","view_mode":"list,form","domain":[("driver_id","=",self.id)]}
