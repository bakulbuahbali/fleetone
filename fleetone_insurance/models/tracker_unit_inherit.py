# -*- coding: utf-8 -*-
"""Preserve Tracker #11's Insurance handoff and add owner-safe navigation."""

from odoo import fields, models, _

from .common import require_insurance_viewer


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    insurance_policy_count = fields.Integer(compute="_compute_insurance_stats")
    insurance_claim_count = fields.Integer(compute="_compute_insurance_stats")
    current_insurance_policy_id = fields.Many2one(
        "fleetone.insurance.policy", compute="_compute_insurance_stats", string="Current Insurance Policy"
    )

    def _compute_insurance_stats(self):
        PolicyVehicle = self.env["fleetone.insurance.policy.vehicle"]
        Claim = self.env["fleetone.insurance.claim"]
        today = fields.Date.context_today(self)
        for unit in self:
            if not unit.vehicle_id:
                unit.insurance_policy_count = 0
                unit.insurance_claim_count = 0
                unit.current_insurance_policy_id = False
                continue
            rows = PolicyVehicle.search([("vehicle_id", "=", unit.vehicle_id.id)])
            current = rows.filtered(
                lambda row: row.active
                and row.policy_id.state == "active"
                and row.date_start <= today <= row.date_end
            )
            current = current.filtered("is_primary")[:1] or current[:1]
            unit.insurance_policy_count = len(rows.mapped("policy_id"))
            unit.insurance_claim_count = Claim.search_count([("vehicle_id", "=", unit.vehicle_id.id)])
            unit.current_insurance_policy_id = current.policy_id if current else False

    def _prepare_insurance_bridge_payload(self):
        """Exact active predecessor payload preserved from the supplied source."""
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_partner_id": self.current_partner_id.id if self.current_partner_id else False,
        }

    def _prepare_insurance_policy_context_payload(self):
        """Additive #33 payload; the predecessor method above remains unchanged."""
        self.ensure_one()
        return {
            "insurance_policy_id": self.current_insurance_policy_id.id if self.current_insurance_policy_id else False,
            "insurance_policy_count": self.insurance_policy_count,
            "insurance_claim_count": self.insurance_claim_count,
        }

    def action_open_insurance_policies(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.vehicle_id:
            return False
        return self.vehicle_id.action_open_fleetone_insurance_policies()

    def action_open_insurance_claims(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.vehicle_id:
            return False
        return self.vehicle_id.action_open_fleetone_insurance_claims()

