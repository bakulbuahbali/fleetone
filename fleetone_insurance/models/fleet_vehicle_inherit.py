# -*- coding: utf-8 -*-
"""Insurance summary and navigation on the canonical FleetOne Unit."""

from odoo import fields, models, _

from .common import require_insurance_user, require_insurance_viewer


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_insurance_policy_count = fields.Integer(compute="_compute_fleetone_insurance_stats")
    fleetone_active_insurance_policy_count = fields.Integer(compute="_compute_fleetone_insurance_stats")
    fleetone_primary_insurance_policy_id = fields.Many2one(
        "fleetone.insurance.policy", compute="_compute_fleetone_insurance_stats", string="Primary Insurance Policy"
    )
    fleetone_insurance_claim_count = fields.Integer(compute="_compute_fleetone_insurance_stats")
    fleetone_open_insurance_claim_count = fields.Integer(compute="_compute_fleetone_insurance_stats")

    def _compute_fleetone_insurance_stats(self):
        PolicyVehicle = self.env["fleetone.insurance.policy.vehicle"]
        Claim = self.env["fleetone.insurance.claim"]
        today = fields.Date.context_today(self)
        for vehicle in self:
            rows = PolicyVehicle.search([("vehicle_id", "=", vehicle.id)])
            active_rows = rows.filtered(
                lambda row: row.active
                and row.policy_id.state == "active"
                and row.date_start <= today <= row.date_end
            )
            primary = active_rows.filtered("is_primary")[:1]
            claims = Claim.search([("vehicle_id", "=", vehicle.id)])
            vehicle.fleetone_insurance_policy_count = len(rows.mapped("policy_id"))
            vehicle.fleetone_active_insurance_policy_count = len(active_rows.mapped("policy_id"))
            vehicle.fleetone_primary_insurance_policy_id = primary.policy_id if primary else False
            vehicle.fleetone_insurance_claim_count = len(claims)
            vehicle.fleetone_open_insurance_claim_count = len(
                claims.filtered(lambda claim: claim.state not in ("rejected", "closed"))
            )

    def _fleetone_sync_insurance_summary(self):
        """Refresh Base-owned insurance summary fields from #33's primary policy.

        Base deliberately kept only summary fields and deferred policy/claim
        ownership to this addon.  This helper updates only those two published
        summary values on explicitly affected Units.
        """
        PolicyVehicle = self.env["fleetone.insurance.policy.vehicle"]
        today = fields.Date.context_today(self)
        for vehicle in self:
            row = PolicyVehicle.search(
                [
                    ("vehicle_id", "=", vehicle.id),
                    ("active", "=", True),
                    ("is_primary", "=", True),
                    ("policy_id.state", "=", "active"),
                    ("date_start", "<=", today),
                    ("date_end", ">=", today),
                ],
                order="date_start desc, id desc",
                limit=1,
            )
            values = {
                "fleetone_vehicle_insurer_id": row.policy_id.insurer_id.id if row else False,
                "fleetone_insured_value": row.insured_value if row else 0.0,
                "fleetone_insurance_expiry": row.date_end if row else False,
            }
            super(FleetVehicle, vehicle).write(values)
        return True

    def action_open_fleetone_insurance_policies(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Unit Insurance Policies"), "res_model": "fleetone.insurance.policy", "view_mode": "list,kanban,form,calendar", "domain": [("vehicle_ids.vehicle_id", "=", self.id)], "context": {"default_company_id": self.company_id.id}}

    def action_open_fleetone_primary_insurance_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.fleetone_primary_insurance_policy_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Primary Insurance Policy"), "res_model": "fleetone.insurance.policy", "res_id": self.fleetone_primary_insurance_policy_id.id, "view_mode": "form", "target": "current"}

    def action_open_fleetone_insurance_claims(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Unit Insurance Claims"), "res_model": "fleetone.insurance.claim", "view_mode": "list,kanban,form,pivot,graph", "domain": [("vehicle_id", "=", self.id)], "context": {"default_company_id": self.company_id.id, "default_vehicle_id": self.id, "default_policy_id": self.fleetone_primary_insurance_policy_id.id if self.fleetone_primary_insurance_policy_id else False}}

    def action_register_fleetone_insurance_claim(self):
        self.ensure_one(); require_insurance_user(self.env)
        return {"type": "ir.actions.act_window", "name": _("Register Insurance Claim"), "res_model": "fleetone.insurance.claim.register.wizard", "view_mode": "form", "target": "new", "context": {"default_vehicle_id": self.id, "default_policy_id": self.fleetone_primary_insurance_policy_id.id if self.fleetone_primary_insurance_policy_id else False}}

