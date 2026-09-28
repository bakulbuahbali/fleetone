# -*- coding: utf-8 -*-
"""Insurer/Broker role and Insurance portfolio navigation on res.partner."""

from odoo import fields, models, _

from .common import require_insurance_viewer


class ResPartner(models.Model):
    _inherit = "res.partner"

    fleetone_is_insurer = fields.Boolean(string="Insurance Company", tracking=True)
    fleetone_is_insurance_broker = fields.Boolean(string="Insurance Broker / Agent", tracking=True)
    fleetone_insurance_rating = fields.Selection(
        [("1", "1 - Watch"), ("2", "2 - Fair"), ("3", "3 - Good"), ("4", "4 - Very Good"), ("5", "5 - Preferred")],
        string="Insurance Service Rating",
        tracking=True,
    )
    fleetone_claim_sla_days = fields.Integer(string="Claim SLA Days", default=14, tracking=True)
    fleetone_insurance_policy_count = fields.Integer(compute="_compute_fleetone_insurance_counts")
    fleetone_insurance_claim_count = fields.Integer(compute="_compute_fleetone_insurance_counts")

    def _compute_fleetone_insurance_counts(self):
        Policy = self.env["fleetone.insurance.policy"]
        Claim = self.env["fleetone.insurance.claim"]
        for partner in self:
            partner.fleetone_insurance_policy_count = Policy.search_count(
                ["|", ("insurer_id", "=", partner.id), ("broker_id", "=", partner.id)]
            )
            partner.fleetone_insurance_claim_count = Claim.search_count(
                ["|", ("policy_id.insurer_id", "=", partner.id), ("adjuster_partner_id", "=", partner.id)]
            )

    def action_open_fleetone_insurance_policies(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Policies"), "res_model": "fleetone.insurance.policy", "view_mode": "list,kanban,form", "domain": ["|", ("insurer_id", "=", self.id), ("broker_id", "=", self.id)]}

    def action_open_fleetone_insurance_claims(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Claims"), "res_model": "fleetone.insurance.claim", "view_mode": "list,kanban,form", "domain": ["|", ("policy_id.insurer_id", "=", self.id), ("adjuster_partner_id", "=", self.id)]}

