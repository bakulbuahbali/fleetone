# -*- coding: utf-8 -*-
"""Violation navigation on the canonical Unit Master."""

from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_violation_count = fields.Integer(compute="_compute_fleetone_violation_metrics")
    fleetone_open_violation_count = fields.Integer(compute="_compute_fleetone_violation_metrics")
    fleetone_latest_violation_date = fields.Date(compute="_compute_fleetone_violation_metrics")

    def _compute_fleetone_violation_metrics(self):
        Violation=self.env["fleetone.driver.violation"]
        for vehicle in self:
            violations=Violation.search([("vehicle_id","=",vehicle.id)])
            vehicle.fleetone_violation_count=len(violations)
            vehicle.fleetone_open_violation_count=len(violations.filtered(lambda item:item.state not in ("closed","cancelled")))
            vehicle.fleetone_latest_violation_date=max(violations.mapped("violation_date"),default=False)

    def action_view_fleetone_violations(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Unit Violations"),"res_model":"fleetone.driver.violation","view_mode":"list,form,kanban,calendar","domain":[("vehicle_id","=",self.id)],"context":{"default_vehicle_id":self.id,"default_company_id":self.company_id.id,"default_driver_id":self.fleetone_driver_id.id if self.fleetone_driver_id else False}}
