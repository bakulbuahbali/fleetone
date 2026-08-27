# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import models


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    def _prepare_ai_predictive_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "history_count": self.history_count,
            "tool_assignment_count": self.tool_assignment_count,
            "current_duration_hours": self.current_duration_hours,
            "current_duration_days": self.current_duration_days,
            "current_earned_amount": self.current_earned_amount,
        }

    # =========================================================
    # FUTURE INTEGRATION HOOKS
    # =========================================================
    # Owning addon: fleetone_ai_predictive
    # Add feature-engineering bridge, prediction summary fields,
    # and recommendation bridge here after AI models are finalized.