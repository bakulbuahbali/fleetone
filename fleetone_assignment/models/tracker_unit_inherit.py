
# -*- coding: utf-8 -*-
"""Assignment bridge on FleetOne Tracker Unit.

The `_prepare_assignment_bridge_payload` method is preserved from the active
pre-build source because later dispatch/reporting code may already consume it.
"""

from odoo import fields, models, _


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    operational_assignment_count = fields.Integer(
        string="Operational Assignments",
        compute="_compute_operational_assignment_count",
    )

    def _compute_operational_assignment_count(self):
        Assignment = self.env["fleetone.assignment"]
        for tracker in self:
            tracker.operational_assignment_count = Assignment.search_count(
                [("line_ids.vehicle_id", "=", tracker.vehicle_id.id)]
            )

    def _prepare_assignment_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tracker_enabled": self.tracker_enabled,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "current_partner_id": self.current_partner_id.id if self.current_partner_id else False,
        }

    def action_open_operational_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Operational Assignments"),
            "res_model": "fleetone.assignment",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("line_ids.vehicle_id", "=", self.vehicle_id.id)],
            "context": {"default_company_id": self.company_id.id},
        }

