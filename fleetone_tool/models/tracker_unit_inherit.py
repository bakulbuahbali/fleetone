# -*- coding: utf-8 -*-
"""Complete Tracker #11's named Tool Assignment handoff."""
from odoo import api, fields, models, _


class FleetOneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    tool_assignment_ids = fields.One2many("fleetone.tool.assignment", "tracker_unit_id", string="Tool Assignments", readonly=True)
    tool_assignment_count = fields.Integer(compute="_compute_tool_assignment_count")

    @api.depends("tool_assignment_ids")
    def _compute_tool_assignment_count(self):
        for tracker in self:
            tracker.tool_assignment_count = len(tracker.tool_assignment_ids)

    def action_open_tool_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar,pivot,graph",
            "domain": [("tracker_unit_id", "=", self.id)],
            "context": {"default_vehicle_id": self.vehicle_id.id, "default_company_id": self.company_id.id},
        }

    def _prepare_tool_bridge_payload(self):
        """Preserve the active #31 bridge payload exactly in meaning."""
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tool_assignment_count": self.tool_assignment_count,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
        }
