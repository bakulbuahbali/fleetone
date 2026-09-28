# -*- coding: utf-8 -*-
"""Immutable policy/claim audit evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal_insurance_operation, require_insurance_viewer


class FleetOneInsuranceClaimEvent(models.Model):
    _name = "fleetone.insurance.claim.event"
    _description = "FleetOne Insurance Audit Event"
    _order = "event_datetime desc, id desc"
    _rec_name = "message"

    policy_id = fields.Many2one(
        "fleetone.insurance.policy", required=True, ondelete="cascade", index=True, readonly=True
    )
    claim_id = fields.Many2one(
        "fleetone.insurance.claim", ondelete="set null", index=True, readonly=True
    )
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="set null", index=True, readonly=True)
    event_type = fields.Selection(
        [
            ("policy_created", "Policy Created"),
            ("policy_updated", "Policy Updated"),
            ("policy_activated", "Policy Activated"),
            ("policy_suspended", "Policy Suspended"),
            ("policy_resumed", "Policy Resumed"),
            ("policy_expired", "Policy Expired"),
            ("policy_closed", "Policy Closed"),
            ("policy_cancelled", "Policy Cancelled"),
            ("policy_renewed", "Policy Renewed"),
            ("endorsement_created", "Endorsement Created"),
            ("endorsement_applied", "Endorsement Applied"),
            ("unit_added", "Unit Added"),
            ("unit_removed", "Unit Removed"),
            ("unit_primary_changed", "Primary Policy Changed"),
            ("claim_registered", "Claim Registered"),
            ("claim_updated", "Claim Updated"),
            ("claim_submitted", "Claim Submitted"),
            ("claim_survey", "Claim Survey"),
            ("claim_approved", "Claim Approved"),
            ("claim_rejected", "Claim Rejected"),
            ("claim_paid", "Claim Paid"),
            ("claim_closed", "Claim Closed"),
        ],
        required=True,
        index=True,
        readonly=True,
    )
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, readonly=True)
    message = fields.Text(required=True, readonly=True)
    reason = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_insurance_operation(self.env):
            raise AccessError(_("Insurance Audit Events are created only by controlled workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Insurance Audit Events are immutable."))

    def unlink(self):
        raise AccessError(_("Insurance Audit Events are immutable."))

    def action_open_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Policy"), "res_model": "fleetone.insurance.policy", "res_id": self.policy_id.id, "view_mode": "form", "target": "current"}

    def action_open_claim(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.claim_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Insurance Claim"), "res_model": "fleetone.insurance.claim", "res_id": self.claim_id.id, "view_mode": "form", "target": "current"}

