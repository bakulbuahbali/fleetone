# -*- coding: utf-8 -*-
"""Insurance Claim workflow, costs, repair linkage, and settlement evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_insurance_operation,
    require_insurance_adjuster,
    require_insurance_manager,
    require_insurance_user,
    require_insurance_viewer,
)


class FleetOneInsuranceClaim(models.Model):
    _name = "fleetone.insurance.claim"
    _description = "FleetOne Insurance Claim"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "incident_datetime desc, id desc"
    _rec_name = "claim_number"

    claim_number = fields.Char(
        string="Claim Number",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    external_claim_number = fields.Char(string="Insurer Claim No.", index=True, tracking=True)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True
    )
    policy_id = fields.Many2one(
        "fleetone.insurance.policy",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id)]",
    )
    driver_id = fields.Many2one(
        "fleetone.driver", string="Driver", ondelete="set null", index=True, tracking=True
    )
    contract_id = fields.Many2one(
        "fleetone.contract", related="policy_id.contract_id", store=True, readonly=True, index=True
    )
    repair_order_id = fields.Many2one(
        "fleetone.repair.order", string="Repair Order", ondelete="set null", index=True, tracking=True
    )
    assignment_id = fields.Many2one(
        "fleetone.assignment", string="Assignment", ondelete="set null", index=True, tracking=True
    )
    trip_id = fields.Many2one(
        "fleetone.trip", string="Trip", ondelete="set null", index=True, tracking=True
    )
    tracker_unit_id = fields.Many2one(
        "fleetone.tracker.unit", string="Tracker Unit", compute="_compute_tracker_context"
    )
    incident_location_id = fields.Many2one("fleetone.location", ondelete="set null", index=True)
    incident_location_text = fields.Char(string="Incident Location / Address")

    incident_datetime = fields.Datetime(required=True, default=fields.Datetime.now, tracking=True, index=True)
    reported_datetime = fields.Datetime(readonly=True, copy=False, index=True)
    survey_datetime = fields.Datetime(readonly=True, copy=False)
    approved_datetime = fields.Datetime(readonly=True, copy=False)
    paid_datetime = fields.Datetime(readonly=True, copy=False)
    closed_datetime = fields.Datetime(readonly=True, copy=False)

    claim_type = fields.Selection(
        [
            ("collision", "Collision"),
            ("theft", "Theft"),
            ("fire", "Fire"),
            ("natural_disaster", "Natural Disaster"),
            ("third_party", "Third Party Liability"),
            ("personal_accident", "Personal Accident"),
            ("glass", "Glass"),
            ("cargo", "Cargo / Goods"),
            ("other", "Other"),
        ],
        required=True,
        default="collision",
        tracking=True,
        index=True,
    )
    severity = fields.Selection(
        [("minor", "Minor"), ("moderate", "Moderate"), ("major", "Major"), ("total_loss", "Total Loss")],
        required=True,
        default="minor",
        tracking=True,
        index=True,
    )
    description = fields.Text(string="Incident Narrative", required=True, tracking=True)
    police_report_number = fields.Char(index=True)
    third_party_details = fields.Text()
    adjuster_partner_id = fields.Many2one("res.partner", string="External Adjuster", ondelete="set null")
    adjuster_user_id = fields.Many2one("res.users", string="Internal Adjuster", ondelete="restrict", tracking=True)

    currency_id = fields.Many2one(
        "res.currency", related="policy_id.currency_id", store=True, readonly=True
    )
    estimated_loss_amount = fields.Monetary(currency_field="currency_id", tracking=True)
    claimed_amount = fields.Monetary(currency_field="currency_id", compute="_compute_amounts", store=True)
    approved_amount = fields.Monetary(currency_field="currency_id", readonly=True, copy=False, tracking=True)
    paid_amount = fields.Monetary(currency_field="currency_id", readonly=True, copy=False, tracking=True)
    deductible_amount = fields.Monetary(currency_field="currency_id", tracking=True)
    recovery_amount = fields.Monetary(
        currency_field="currency_id", tracking=True, help="Operational recovery/subrogation evidence only."
    )
    outstanding_amount = fields.Monetary(currency_field="currency_id", compute="_compute_amounts", store=True)

    cost_ids = fields.One2many("fleetone.insurance.claim.cost", "claim_id", string="Claim Costs", copy=True)
    event_ids = fields.One2many(
        "fleetone.insurance.claim.event", "claim_id", string="Claim Audit Events", readonly=True, copy=False
    )
    document_count = fields.Integer(compute="_compute_counts")
    cost_count = fields.Integer(compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    purchase_count = fields.Integer(compute="_compute_counts")

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("survey", "Survey / Assessment"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
            ("paid", "Paid / Settled"),
            ("closed", "Closed"),
        ],
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    rejection_reason = fields.Text(copy=False, help="Required business reason when rejecting a submitted/survey Claim.")
    settlement_reference = fields.Char(copy=False, tracking=True, help="Insurer payment/remittance reference entered before Mark Paid.")
    settlement_note = fields.Text(copy=False, help="Settlement explanation or reconciliation note; this does not post accounting.")
    responsible_user_id = fields.Many2one(
        "res.users", required=True, default=lambda self: self.env.user, ondelete="restrict", tracking=True
    , string='Insurance Claim Owner')

    _uniq_claim_number_company = models.Constraint(
        "UNIQUE(claim_number, company_id)",
        "Claim Number must be unique per company.",
    )

    @api.depends("cost_ids.claimed_amount", "approved_amount", "paid_amount")
    def _compute_amounts(self):
        for claim in self:
            claim.claimed_amount = sum(claim.cost_ids.mapped("claimed_amount")) or claim.estimated_loss_amount
            claim.outstanding_amount = max(claim.approved_amount - claim.paid_amount, 0.0)

    @api.depends("vehicle_id")
    def _compute_tracker_context(self):
        Tracker = self.env["fleetone.tracker.unit"]
        for claim in self:
            claim.tracker_unit_id = (
                Tracker.search([("vehicle_id", "=", claim.vehicle_id.id)], limit=1)
                if claim.vehicle_id
                else False
            )

    def _compute_counts(self):
        Document = self.env["fleetone.document"]
        Purchase = self.env["purchase.order"]
        for claim in self:
            claim.document_count = Document.search_count([("insurance_claim_id", "=", claim.id)])
            claim.cost_count = len(claim.cost_ids)
            claim.event_count = len(claim.event_ids)
            claim.purchase_count = Purchase.search_count([("fleetone_insurance_claim_id", "=", claim.id)])

    @api.constrains("estimated_loss_amount", "approved_amount", "paid_amount", "deductible_amount", "recovery_amount")
    def _check_amount_values(self):
        for claim in self:
            if min(
                claim.estimated_loss_amount,
                claim.approved_amount,
                claim.paid_amount,
                claim.deductible_amount,
                claim.recovery_amount,
            ) < 0:
                raise ValidationError(_("Claim monetary values cannot be negative."))
            if claim.paid_amount > claim.approved_amount:
                raise ValidationError(_("Paid Amount cannot exceed Approved Amount."))

    @api.constrains("company_id", "policy_id", "vehicle_id", "repair_order_id", "assignment_id", "trip_id")
    def _check_company_and_policy(self):
        for claim in self:
            if claim.policy_id.company_id != claim.company_id or claim.vehicle_id.company_id != claim.company_id:
                raise ValidationError(_("Claim, Policy, and Unit must belong to the same company."))
            covered = claim.policy_id.vehicle_ids.filtered(
                lambda row: row.active
                and row.vehicle_id == claim.vehicle_id
                and row.date_start <= fields.Date.to_date(claim.incident_datetime)
                and row.date_end >= fields.Date.to_date(claim.incident_datetime)
            )
            if not covered:
                raise ValidationError(_("The selected Unit was not covered by this Policy on the Incident Date."))
            for related, label in (
                (claim.repair_order_id, _("Repair Order")),
                (claim.assignment_id, _("Assignment")),
                (claim.trip_id, _("Trip")),
            ):
                if related and "company_id" in related._fields and related.company_id != claim.company_id:
                    raise ValidationError(_("%(label)s must belong to the Claim company.", label=label))

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Insurance Claims must be created in Draft."))
            if vals.get("claim_number", "New") in ("New", "/", False):
                vals["claim_number"] = self.env["ir.sequence"].next_by_code("fleetone.insurance.claim") or "New"
            policy = self.env["fleetone.insurance.policy"].browse(vals.get("policy_id"))
            if policy:
                if policy.state != "active":
                    raise ValidationError(_("New Claims may only be registered against an Active Policy."))
                vals.setdefault("company_id", policy.company_id.id)
            prepared.append(vals)
        claims = super().create(prepared)
        claims._check_company_and_policy()
        for claim in claims:
            claim.policy_id._create_event(
                "claim_registered",
                _("Claim %(claim)s registered for Unit %(unit)s.", claim=claim.claim_number, unit=claim.vehicle_id.display_name),
                claim=claim,
                vehicle=claim.vehicle_id,
            )
        return claims

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_insurance_operation(self.env)
        if not internal:
            require_insurance_user(self.env)
            protected = {
                "state",
                "claim_number",
                "reported_datetime",
                "survey_datetime",
                "approved_datetime",
                "approved_amount",
                "paid_datetime",
                "paid_amount",
                "closed_datetime",
            }
            if protected.intersection(vals):
                raise AccessError(_("Claim lifecycle fields can only be changed through named actions."))
            if {"settlement_reference", "settlement_note"}.intersection(vals):
                require_insurance_manager(self.env)
                if any(claim.state != "approved" for claim in self):
                    raise AccessError(_("Settlement reference/note may only be prepared while a Claim is Approved."))
            identity = {"company_id", "policy_id", "vehicle_id", "incident_datetime"}
            if identity.intersection(vals) and any(claim.state != "draft" for claim in self):
                raise AccessError(_("Claim Policy, Unit, Company, and Incident Date are locked after submission."))
            if any(claim.state in ("rejected", "closed") for claim in self):
                allowed = {"responsible_user_id", "adjuster_user_id", "adjuster_partner_id"}
                if set(vals) - allowed:
                    raise AccessError(_("Rejected or Closed Claims are operationally locked."))
        result = super().write(vals)
        self._check_company_and_policy()
        if not internal:
            for claim in self:
                claim.policy_id._create_event(
                    "claim_updated",
                    _("Claim details updated: %s") % ", ".join(sorted(vals)),
                    claim=claim,
                    vehicle=claim.vehicle_id,
                )
        return result

    def unlink(self):
        require_insurance_manager(self.env)
        for claim in self:
            if claim.state != "draft" or claim.event_ids.filtered(lambda event: event.event_type != "claim_registered"):
                raise UserError(_("Only untouched Draft Claims may be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def action_submit(self):
        require_insurance_user(self.env)
        now = fields.Datetime.now()
        for claim in self:
            if claim.state != "draft":
                raise UserError(_("Only Draft Claims can be submitted."))
            claim._check_company_and_policy()
            claim._internal_write({"state": "submitted", "reported_datetime": now})
            claim.policy_id._create_event("claim_submitted", _("Claim submitted to insurer workflow."), claim=claim, vehicle=claim.vehicle_id)
        return True

    def action_start_survey(self):
        require_insurance_adjuster(self.env)
        now = fields.Datetime.now()
        for claim in self:
            if claim.state != "submitted":
                raise UserError(_("Only Submitted Claims can enter Survey / Assessment."))
            claim._internal_write({"state": "survey", "survey_datetime": now})
            claim.policy_id._create_event("claim_survey", _("Claim survey / assessment started."), claim=claim, vehicle=claim.vehicle_id)
        return True

    def action_approve(self):
        require_insurance_adjuster(self.env)
        now = fields.Datetime.now()
        for claim in self:
            if claim.state not in ("submitted", "survey"):
                raise UserError(_("Only Submitted or Survey Claims can be approved."))
            approved = sum(claim.cost_ids.mapped("approved_amount")) or max(claim.claimed_amount - claim.deductible_amount, 0.0)
            if approved <= 0:
                raise ValidationError(_("Set approved Claim Cost amounts or a valid claimed/deductible amount before approval."))
            claim._internal_write({"state": "approved", "approved_amount": approved, "approved_datetime": now})
            claim.policy_id._create_event("claim_approved", _("Claim approved for %s.") % approved, claim=claim, vehicle=claim.vehicle_id)
        return True

    def action_reject(self):
        require_insurance_adjuster(self.env)
        for claim in self:
            if claim.state not in ("submitted", "survey"):
                raise UserError(_("Only Submitted or Survey Claims can be rejected."))
            reason = (claim.rejection_reason or "").strip()
            if not reason:
                raise ValidationError(_("Enter a Rejection Reason before rejecting the Claim."))
            claim._internal_write({"state": "rejected", "rejection_reason": reason})
            claim.policy_id._create_event("claim_rejected", _("Claim rejected."), claim=claim, vehicle=claim.vehicle_id, reason=reason)
        return True

    def action_mark_paid(self):
        require_insurance_manager(self.env)
        now = fields.Datetime.now()
        for claim in self:
            if claim.state != "approved":
                raise UserError(_("Only Approved Claims can be marked Paid."))
            paid = claim.paid_amount or sum(claim.cost_ids.mapped("paid_amount")) or claim.approved_amount
            if paid <= 0 or paid > claim.approved_amount:
                raise ValidationError(_("Paid Amount must be greater than zero and cannot exceed Approved Amount."))
            claim._internal_write(
                {
                    "state": "paid",
                    "paid_amount": paid,
                    "paid_datetime": now,
                    "settlement_reference": claim.settlement_reference or claim.external_claim_number or claim.claim_number,
                }
            )
            claim.policy_id._create_event("claim_paid", _("Claim settlement recorded."), claim=claim, vehicle=claim.vehicle_id)
        return True

    def action_close(self):
        require_insurance_manager(self.env)
        now = fields.Datetime.now()
        for claim in self:
            if claim.state not in ("paid", "rejected"):
                raise UserError(_("Only Paid or Rejected Claims can be closed."))
            claim._internal_write({"state": "closed", "closed_datetime": now})
            claim.policy_id._create_event("claim_closed", _("Claim closed."), claim=claim, vehicle=claim.vehicle_id)
        return True

    def action_open_vehicle(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("FleetOne Unit"), "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form", "target": "current"}

    def action_open_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Policy"), "res_model": "fleetone.insurance.policy", "res_id": self.policy_id.id, "view_mode": "form", "target": "current"}

    def action_open_repair(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.repair_order_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Repair Order"), "res_model": "fleetone.repair.order", "res_id": self.repair_order_id.id, "view_mode": "form", "target": "current"}

    def action_view_costs(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Claim Costs"), "res_model": "fleetone.insurance.claim.cost", "view_mode": "list,form,pivot,graph", "domain": [("claim_id", "=", self.id)], "context": {"default_claim_id": self.id}}

    def action_view_events(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Claim Audit Events"), "res_model": "fleetone.insurance.claim.event", "view_mode": "list,form", "domain": [("claim_id", "=", self.id)]}

    def action_view_documents(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Claim Documents"), "res_model": "fleetone.document", "view_mode": "list,form", "domain": [("insurance_claim_id", "=", self.id)], "context": {"default_document_scope": "insurance", "default_insurance_policy_id": self.policy_id.id, "default_insurance_claim_id": self.id, "default_vehicle_id": self.vehicle_id.id}}

    def action_view_purchases(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Claim Purchases"), "res_model": "purchase.order", "view_mode": "list,form", "domain": [("fleetone_insurance_claim_id", "=", self.id)], "context": {"default_fleetone_insurance_claim_id": self.id, "default_fleetone_insurance_policy_id": self.policy_id.id, "default_fleetone_insurance_procurement_kind": "claim_repair"}}

    def action_print_claim(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return self.env.ref("fleetone_insurance.action_report_insurance_claim").report_action(self)
