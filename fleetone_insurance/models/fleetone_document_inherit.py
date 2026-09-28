# -*- coding: utf-8 -*-
"""Attach the existing FleetOne document engine to Insurance evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .common import require_insurance_viewer


class FleetOneDocument(models.Model):
    _inherit = "fleetone.document"

    insurance_policy_id = fields.Many2one(
        "fleetone.insurance.policy", string="Insurance Policy", ondelete="set null", index=True
    )
    insurance_claim_id = fields.Many2one(
        "fleetone.insurance.claim", string="Insurance Claim", ondelete="set null", index=True
    )

    @api.onchange("insurance_policy_id", "insurance_claim_id")
    def _onchange_insurance_links(self):
        for document in self:
            if document.insurance_claim_id:
                document.insurance_policy_id = document.insurance_claim_id.policy_id
                document.vehicle_id = document.insurance_claim_id.vehicle_id
            if document.insurance_policy_id or document.insurance_claim_id:
                document.document_scope = "insurance"

    @api.constrains("insurance_policy_id", "insurance_claim_id", "company_id")
    def _check_insurance_links(self):
        for document in self:
            policy = document.insurance_policy_id
            claim = document.insurance_claim_id
            if claim and policy and claim.policy_id != policy:
                raise ValidationError(_("Insurance Claim and Policy links on the Document must match."))
            related_company = (claim.company_id if claim else policy.company_id if policy else False)
            if related_company and document.company_id != related_company:
                raise ValidationError(_("Insurance Document and related Insurance record must belong to the same company."))

    def action_open_insurance_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.insurance_policy_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Insurance Policy"), "res_model": "fleetone.insurance.policy", "res_id": self.insurance_policy_id.id, "view_mode": "form", "target": "current"}

    def action_open_insurance_claim(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.insurance_claim_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Insurance Claim"), "res_model": "fleetone.insurance.claim", "res_id": self.insurance_claim_id.id, "view_mode": "form", "target": "current"}

