# -*- coding: utf-8 -*-
"""Preserved Tracker #11 downstream bridge plus violation navigation."""

from odoo import fields, models, _


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    violation_count = fields.Integer(compute="_compute_violation_metrics")
    latest_violation_date = fields.Date(compute="_compute_violation_metrics")

    def _compute_violation_metrics(self):
        Violation=self.env["fleetone.driver.violation"]
        for tracker in self:
            rows=Violation.search([("tracker_unit_id","=",tracker.id)])
            tracker.violation_count=len(rows)
            tracker.latest_violation_date=max(rows.mapped("violation_date"),default=False)

    def _prepare_violation_bridge_payload(self):
        """Exact active predecessor payload retained for downstream-safe compatibility."""
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "current_partner_id": self.current_partner_id.id if self.current_partner_id else False,
        }

    def action_view_fleetone_violations(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Tracker Violations"),"res_model":"fleetone.driver.violation","view_mode":"list,form,kanban,calendar","domain":[("tracker_unit_id","=",self.id)],"context":{"default_tracker_unit_id":self.id,"default_vehicle_id":self.vehicle_id.id,"default_company_id":self.company_id.id}}
