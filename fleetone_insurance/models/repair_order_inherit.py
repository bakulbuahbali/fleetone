# -*- coding: utf-8 -*-
"""Insurance claim navigation on Repair Orders; Repair remains authoritative."""

from odoo import fields, models, _

from .common import require_insurance_user, require_insurance_viewer


class FleetOneRepairOrder(models.Model):
    _inherit = "fleetone.repair.order"

    insurance_claim_count = fields.Integer(compute="_compute_insurance_claim_stats")
    open_insurance_claim_count = fields.Integer(compute="_compute_insurance_claim_stats")

    def _compute_insurance_claim_stats(self):
        Claim = self.env["fleetone.insurance.claim"]
        for order in self:
            claims = Claim.search([("repair_order_id", "=", order.id)])
            order.insurance_claim_count = len(claims)
            order.open_insurance_claim_count = len(
                claims.filtered(lambda claim: claim.state not in ("rejected", "closed"))
            )

    def action_open_insurance_claims(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Repair Insurance Claims"), "res_model": "fleetone.insurance.claim", "view_mode": "list,kanban,form", "domain": [("repair_order_id", "=", self.id)], "context": {"default_repair_order_id": self.id, "default_vehicle_id": self.vehicle_id.id if self.vehicle_id else False}}

    def action_register_insurance_claim(self):
        self.ensure_one(); require_insurance_user(self.env)
        vehicle = self.vehicle_id
        policy = vehicle.fleetone_primary_insurance_policy_id if vehicle else False
        return {"type": "ir.actions.act_window", "name": _("Register Insurance Claim"), "res_model": "fleetone.insurance.claim.register.wizard", "view_mode": "form", "target": "new", "context": {"default_repair_order_id": self.id, "default_vehicle_id": vehicle.id if vehicle else False, "default_policy_id": policy.id if policy else False}}

