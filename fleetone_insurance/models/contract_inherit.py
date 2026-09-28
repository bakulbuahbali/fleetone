# -*- coding: utf-8 -*-
"""Insurance portfolio visibility on Contract #32 without changing ownership."""

from odoo import fields, models, _

from .common import require_insurance_viewer


class FleetOneContract(models.Model):
    _inherit = "fleetone.contract"

    insurance_policy_count = fields.Integer(compute="_compute_insurance_contract_stats")
    active_insurance_policy_count = fields.Integer(compute="_compute_insurance_contract_stats")
    insurance_claim_count = fields.Integer(compute="_compute_insurance_contract_stats")

    def _compute_insurance_contract_stats(self):
        Policy = self.env["fleetone.insurance.policy"]
        Claim = self.env["fleetone.insurance.claim"]
        for contract in self:
            policies = Policy.search([("contract_id", "=", contract.id)])
            contract.insurance_policy_count = len(policies)
            contract.active_insurance_policy_count = len(
                policies.filtered(lambda policy: policy.state in ("active", "suspended"))
            )
            contract.insurance_claim_count = Claim.search_count([("policy_id.contract_id", "=", contract.id)])

    def action_open_insurance_policies(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Contract Insurance Policies"), "res_model": "fleetone.insurance.policy", "view_mode": "list,kanban,form", "domain": [("contract_id", "=", self.id)], "context": {"default_contract_id": self.id, "default_company_id": self.company_id.id}}

    def action_open_insurance_claims(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Contract Insurance Claims"), "res_model": "fleetone.insurance.claim", "view_mode": "list,kanban,form,pivot,graph", "domain": [("policy_id.contract_id", "=", self.id)]}

