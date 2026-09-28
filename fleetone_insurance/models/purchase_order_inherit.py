# -*- coding: utf-8 -*-
"""Insurance procurement references on Odoo/FleetOne Purchase authority."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .common import require_insurance_viewer


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    fleetone_insurance_policy_id = fields.Many2one(
        "fleetone.insurance.policy", string="Insurance Policy", ondelete="set null", index=True, check_company=True
    )
    fleetone_insurance_claim_id = fields.Many2one(
        "fleetone.insurance.claim", string="Insurance Claim", ondelete="set null", index=True, check_company=True
    )
    fleetone_insurance_procurement_kind = fields.Selection(
        [
            ("premium", "Policy Premium / Renewal"),
            ("endorsement", "Policy Endorsement"),
            ("claim_repair", "Claim Repair / Service"),
            ("claim_other", "Claim Other"),
        ],
        string="Insurance Purpose",
        index=True,
    )

    @api.onchange("fleetone_insurance_claim_id")
    def _onchange_insurance_claim(self):
        for order in self:
            if order.fleetone_insurance_claim_id:
                order.fleetone_insurance_policy_id = order.fleetone_insurance_claim_id.policy_id
                if "fleetone_vehicle_id" in order._fields:
                    order.fleetone_vehicle_id = order.fleetone_insurance_claim_id.vehicle_id

    @api.constrains("fleetone_insurance_policy_id", "fleetone_insurance_claim_id", "company_id")
    def _check_insurance_reference_company(self):
        for order in self:
            policy = order.fleetone_insurance_policy_id
            claim = order.fleetone_insurance_claim_id
            if claim and policy and claim.policy_id != policy:
                raise ValidationError(_("Insurance Claim and Policy on the Purchase Order must match."))
            for related in (policy, claim):
                if related and related.company_id != order.company_id:
                    raise ValidationError(_("Insurance references and Purchase Order must belong to the same company."))

    def action_open_insurance_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.fleetone_insurance_policy_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Insurance Policy"), "res_model": "fleetone.insurance.policy", "res_id": self.fleetone_insurance_policy_id.id, "view_mode": "form", "target": "current"}

    def action_open_insurance_claim(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.fleetone_insurance_claim_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Insurance Claim"), "res_model": "fleetone.insurance.claim", "res_id": self.fleetone_insurance_claim_id.id, "view_mode": "form", "target": "current"}

