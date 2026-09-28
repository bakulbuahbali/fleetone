# -*- coding: utf-8 -*-
"""Insurance Policy header and governed lifecycle."""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_insurance_operation,
    require_insurance_manager,
    require_insurance_user,
    require_insurance_viewer,
)


class FleetOneInsurancePolicy(models.Model):
    _name = "fleetone.insurance.policy"
    _description = "FleetOne Insurance Policy"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_end desc, id desc"
    _rec_name = "policy_number"

    # Identity and parties
    name = fields.Char(
        string="Policy Name",
        required=True,
        tracking=True,
        help="Human-readable purpose, fleet group, project, or policy label.",
    )
    policy_number = fields.Char(
        string="Policy Number",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    external_policy_number = fields.Char(
        string="Insurer Policy No.",
        index=True,
        tracking=True,
        help="Number issued by the insurer when different from the FleetOne reference.",
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    insurer_id = fields.Many2one(
        "res.partner",
        string="Insurer",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('is_company', '=', True)]",
    )
    broker_id = fields.Many2one(
        "res.partner",
        string="Broker / Agent",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('is_company', '=', True)]",
    )
    contract_id = fields.Many2one(
        "fleetone.contract",
        string="Related Contract",
        ondelete="set null",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id)]",
        help="Optional commercial/operational Contract that requires or funds this insurance coverage.",
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Policy Owner",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        tracking=True,
        domain="[('share', '=', False)]",
    )
    active = fields.Boolean(default=True, tracking=True)

    _uniq_policy_number_company = models.Constraint(
        "UNIQUE(policy_number, company_id)",
        "Policy Number must be unique per company.",
    )

    # Dates / renewal governance
    date_start = fields.Date(required=True, tracking=True, index=True)
    date_end = fields.Date(required=True, tracking=True, index=True)
    renewal_notice_days = fields.Integer(
        default=30,
        tracking=True,
        help="How many days before expiry FleetOne should create a renewal review activity.",
    )
    renewal_notice_date = fields.Date(compute="_compute_date_metrics", store=True, index=True)
    days_to_expire = fields.Integer(compute="_compute_date_metrics")
    is_expiring = fields.Boolean(compute="_compute_date_metrics", search="_search_is_expiring")
    is_expired = fields.Boolean(compute="_compute_date_metrics", search="_search_is_expired")
    auto_renew = fields.Boolean(default=False, tracking=True)
    previous_policy_id = fields.Many2one(
        "fleetone.insurance.policy", string="Previous Policy", ondelete="set null", copy=False
    )
    renewal_policy_ids = fields.One2many(
        "fleetone.insurance.policy", "previous_policy_id", string="Renewal Policies", readonly=True
    )

    # Financial / coverage summary (non-accounting operational evidence)
    currency_id = fields.Many2one(
        "res.currency",
        required=True,
        default=lambda self: self.env.company.currency_id,
        tracking=True,
    )
    insured_value = fields.Monetary(
        currency_field="currency_id",
        tracking=True,
        help="Policy-level insured value summary. Per-Unit values may be more specific.",
    )
    premium_total = fields.Monetary(
        currency_field="currency_id", compute="_compute_totals", store=True
    )
    paid_premium_total = fields.Monetary(
        currency_field="currency_id", compute="_compute_totals", store=True
    )
    unpaid_premium_total = fields.Monetary(
        currency_field="currency_id", compute="_compute_totals", store=True
    )
    approved_claim_total = fields.Monetary(
        currency_field="currency_id", compute="_compute_totals"
    )
    paid_claim_total = fields.Monetary(currency_field="currency_id", compute="_compute_totals")

    # Operational children
    coverage_ids = fields.One2many(
        "fleetone.insurance.policy.coverage", "policy_id", string="Coverage Terms", copy=True
    )
    vehicle_ids = fields.One2many(
        "fleetone.insurance.policy.vehicle", "policy_id", string="Covered Units", copy=True
    )
    premium_ids = fields.One2many(
        "fleetone.insurance.premium", "policy_id", string="Premium Schedule", copy=True
    )
    endorsement_ids = fields.One2many(
        "fleetone.insurance.endorsement", "policy_id", string="Endorsements", readonly=True
    )
    claim_ids = fields.One2many(
        "fleetone.insurance.claim", "policy_id", string="Claims", readonly=True
    )
    event_ids = fields.One2many(
        "fleetone.insurance.claim.event",
        "policy_id",
        string="Insurance Audit Events",
        readonly=True,
        copy=False,
    )

    # Workflow
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("suspended", "Suspended"),
            ("expired", "Expired"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    activated_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    activated_at = fields.Datetime(readonly=True, copy=False)
    closed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    closed_at = fields.Datetime(readonly=True, copy=False)
    close_reason = fields.Text(readonly=True, copy=False)
    cancellation_reason = fields.Text(readonly=True, copy=False)
    terms_notes = fields.Text(string="Policy Terms / Notes")

    # Counts for smart buttons / dashboards
    vehicle_count = fields.Integer(compute="_compute_counts")
    coverage_count = fields.Integer(compute="_compute_counts")
    claim_count = fields.Integer(compute="_compute_counts")
    open_claim_count = fields.Integer(compute="_compute_counts")
    endorsement_count = fields.Integer(compute="_compute_counts")
    premium_count = fields.Integer(compute="_compute_counts")
    renewal_count = fields.Integer(compute="_compute_counts")
    document_count = fields.Integer(compute="_compute_counts")
    purchase_count = fields.Integer(compute="_compute_counts")

    @api.depends("date_start", "date_end", "renewal_notice_days", "state")
    def _compute_date_metrics(self):
        today = fields.Date.context_today(self)
        for policy in self:
            policy.renewal_notice_date = (
                policy.date_end - timedelta(days=policy.renewal_notice_days)
                if policy.date_end and policy.renewal_notice_days >= 0
                else False
            )
            policy.days_to_expire = (policy.date_end - today).days if policy.date_end else 0
            policy.is_expired = bool(policy.date_end and policy.date_end < today)
            policy.is_expiring = bool(
                policy.state in ("active", "suspended")
                and policy.date_end
                and today <= policy.date_end
                and policy.renewal_notice_date
                and today >= policy.renewal_notice_date
            )

    def _search_is_expiring(self, operator, value):
        if operator not in ("=", "!=") or not isinstance(value, bool):
            raise ValueError("is_expiring only supports Boolean = / != searches")
        today = fields.Date.context_today(self)
        wanted = value if operator == "=" else not value
        active_domain = [
            ("state", "in", ("active", "suspended")),
            ("date_end", ">=", today),
            ("renewal_notice_date", "!=", False),
            ("renewal_notice_date", "<=", today),
        ]
        if wanted:
            return active_domain
        return [
            "|", "|", "|", "|",
            ("state", "not in", ("active", "suspended")),
            ("date_end", "=", False),
            ("date_end", "<", today),
            ("renewal_notice_date", "=", False),
            ("renewal_notice_date", ">", today),
        ]

    def _search_is_expired(self, operator, value):
        if operator not in ("=", "!=") or not isinstance(value, bool):
            raise ValueError("is_expired only supports Boolean = / != searches")
        today = fields.Date.context_today(self)
        wanted = value if operator == "=" else not value
        domain = [("date_end", "<", today)]
        return domain if wanted else ["|", ("date_end", "=", False), ("date_end", ">=", today)]

    @api.depends(
        "premium_ids.amount",
        "premium_ids.paid",
        "claim_ids.approved_amount",
        "claim_ids.paid_amount",
        "claim_ids.state",
    )
    def _compute_totals(self):
        for policy in self:
            policy.premium_total = sum(policy.premium_ids.mapped("amount"))
            policy.paid_premium_total = sum(policy.premium_ids.filtered("paid").mapped("amount"))
            policy.unpaid_premium_total = policy.premium_total - policy.paid_premium_total
            policy.approved_claim_total = sum(
                policy.claim_ids.filtered(lambda claim: claim.state in ("approved", "paid", "closed")).mapped("approved_amount")
            )
            policy.paid_claim_total = sum(
                policy.claim_ids.filtered(lambda claim: claim.state in ("paid", "closed")).mapped("paid_amount")
            )

    @api.depends(
        "vehicle_ids",
        "coverage_ids",
        "claim_ids.state",
        "endorsement_ids",
        "premium_ids",
        "renewal_policy_ids",
    )
    def _compute_counts(self):
        Document = self.env["fleetone.document"]
        Purchase = self.env["purchase.order"]
        for policy in self:
            policy.vehicle_count = len(policy.vehicle_ids.filtered("active"))
            policy.coverage_count = len(policy.coverage_ids.filtered("active"))
            policy.claim_count = len(policy.claim_ids)
            policy.open_claim_count = len(
                policy.claim_ids.filtered(lambda claim: claim.state not in ("rejected", "closed"))
            )
            policy.endorsement_count = len(policy.endorsement_ids)
            policy.premium_count = len(policy.premium_ids)
            policy.renewal_count = len(policy.renewal_policy_ids)
            policy.document_count = Document.search_count([("insurance_policy_id", "=", policy.id)])
            policy.purchase_count = Purchase.search_count([("fleetone_insurance_policy_id", "=", policy.id)])

    @api.constrains("date_start", "date_end")
    def _check_dates(self):
        for policy in self:
            if policy.date_end < policy.date_start:
                raise ValidationError(_("Policy End Date cannot precede Start Date."))

    @api.constrains("renewal_notice_days", "insured_value")
    def _check_nonnegative_values(self):
        for policy in self:
            if policy.renewal_notice_days < 0:
                raise ValidationError(_("Renewal Notice Days cannot be negative."))
            if policy.insured_value < 0:
                raise ValidationError(_("Insured Value cannot be negative."))

    @api.constrains("company_id", "contract_id")
    def _check_company_scope(self):
        for policy in self:
            if policy.contract_id and policy.contract_id.company_id != policy.company_id:
                raise ValidationError(_("Related Contract and Insurance Policy must belong to the same company."))
            for row in policy.vehicle_ids:
                if row.vehicle_id.company_id != policy.company_id:
                    raise ValidationError(_("Every covered Unit must belong to the Policy company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Insurance Policies must be created in Draft."))
            if vals.get("policy_number", "New") in ("New", "/", False):
                vals["policy_number"] = self.env["ir.sequence"].next_by_code("fleetone.insurance.policy") or "New"
            prepared.append(vals)
        policies = super().create(prepared)
        policies._check_company_scope()
        for policy in policies:
            policy._create_event("policy_created", _("Insurance Policy created."))
        return policies

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_insurance_operation(self.env)
        if not internal:
            require_insurance_user(self.env)
            protected = {
                "state",
                "policy_number",
                "activated_by_id",
                "activated_at",
                "closed_by_id",
                "closed_at",
                "close_reason",
                "cancellation_reason",
                "previous_policy_id",
            }
            if protected.intersection(vals):
                raise AccessError(_("Policy lifecycle/evidence fields can only be changed through named workflow actions."))
            if any(policy.state in ("expired", "closed", "cancelled") for policy in self):
                allowed = {"terms_notes", "active", "responsible_user_id"}
                if set(vals) - allowed:
                    raise AccessError(_("Terminal Insurance Policies are operationally locked."))
            identity = {"company_id", "insurer_id", "broker_id", "contract_id", "date_start", "date_end", "currency_id", "insured_value"}
            if identity.intersection(vals) and any(policy.state != "draft" for policy in self):
                raise AccessError(_("Policy identity and commercial basis are locked after activation."))
        result = super().write(vals)
        self._check_company_scope()
        if not internal:
            for policy in self:
                policy._create_event(
                    "policy_updated",
                    _("Policy details updated: %s") % ", ".join(sorted(vals)),
                )
        self.mapped("vehicle_ids")._sync_vehicle_summary()
        return result

    def unlink(self):
        require_insurance_manager(self.env)
        for policy in self:
            if policy.state != "draft":
                raise UserError(_("Only Draft Policies may be deleted."))
            if policy.claim_ids or policy.endorsement_ids:
                raise UserError(_("Policies with Claims or Endorsements cannot be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _create_event(self, event_type, message, *, claim=None, vehicle=None, reason=None):
        self.ensure_one()
        values = {
            "policy_id": self.id,
            "claim_id": claim.id if claim else False,
            "company_id": self.company_id.id,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "vehicle_id": vehicle.id if vehicle else False,
            "message": message,
            "reason": reason,
        }
        return self.env["fleetone.insurance.claim.event"].sudo().with_context(**internal_context()).create(values)

    def _validate_for_activation(self):
        for policy in self:
            if not policy.vehicle_ids.filtered("active"):
                raise ValidationError(_("Add at least one covered Unit before activating the Policy."))
            if not policy.coverage_ids.filtered("active"):
                raise ValidationError(_("Add at least one Coverage Term before activating the Policy."))
            policy.vehicle_ids._check_company()
            if policy.date_end < fields.Date.context_today(policy):
                raise ValidationError(_("An already expired Policy cannot be activated."))
        return True

    def action_activate(self):
        require_insurance_manager(self.env)
        now = fields.Datetime.now()
        for policy in self:
            if policy.state != "draft":
                raise UserError(_("Only Draft Policies can be activated."))
            policy._validate_for_activation()
            policy._internal_write(
                {"state": "active", "activated_by_id": self.env.user.id, "activated_at": now}
            )
            policy._create_event("policy_activated", _("Insurance Policy activated."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_suspend(self):
        require_insurance_manager(self.env)
        for policy in self:
            if policy.state != "active":
                raise UserError(_("Only Active Policies can be suspended."))
            policy._internal_write({"state": "suspended"})
            policy._create_event("policy_suspended", _("Insurance Policy suspended."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_resume(self):
        require_insurance_manager(self.env)
        for policy in self:
            if policy.state != "suspended":
                raise UserError(_("Only Suspended Policies can be resumed."))
            policy._validate_for_activation()
            policy._internal_write({"state": "active"})
            policy._create_event("policy_resumed", _("Insurance Policy resumed."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_mark_expired(self):
        require_insurance_manager(self.env)
        today = fields.Date.context_today(self)
        for policy in self:
            if policy.state not in ("active", "suspended"):
                raise UserError(_("Only Active or Suspended Policies can be marked Expired."))
            if policy.date_end >= today:
                raise UserError(_("Policy End Date has not passed yet."))
            policy._internal_write({"state": "expired"})
            policy._create_event("policy_expired", _("Insurance Policy marked Expired."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_close(self):
        require_insurance_manager(self.env)
        for policy in self:
            if policy.state not in ("active", "suspended", "expired"):
                raise UserError(_("Only Active, Suspended, or Expired Policies can be closed."))
            if policy.claim_ids.filtered(lambda claim: claim.state not in ("rejected", "closed")):
                raise UserError(_("Close or reject all open Claims before closing the Policy."))
            now = fields.Datetime.now()
            policy._internal_write(
                {
                    "state": "closed",
                    "closed_by_id": self.env.user.id,
                    "closed_at": now,
                    "close_reason": _("Closed through Policy workflow."),
                }
            )
            policy._create_event("policy_closed", _("Insurance Policy closed."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_cancel(self):
        require_insurance_manager(self.env)
        for policy in self:
            if policy.state in ("closed", "cancelled"):
                raise UserError(_("A terminal Policy cannot be cancelled again."))
            if policy.claim_ids:
                raise UserError(_("A Policy with Claim history cannot be cancelled. Close it after processing Claims."))
            now = fields.Datetime.now()
            policy._internal_write(
                {
                    "state": "cancelled",
                    "closed_by_id": self.env.user.id,
                    "closed_at": now,
                    "cancellation_reason": _("Cancelled through Policy workflow."),
                }
            )
            policy._create_event("policy_cancelled", _("Insurance Policy cancelled."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

    def action_open_renewal_wizard(self):
        self.ensure_one()
        require_insurance_manager(self.env)
        if self.state not in ("active", "suspended", "expired", "closed"):
            raise UserError(_("Renewal is available after a Policy has been activated."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Renew Insurance Policy"),
            "res_model": "fleetone.insurance.policy.renew.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_policy_id": self.id},
        }

    def action_open_endorsement_wizard(self):
        self.ensure_one()
        require_insurance_user(self.env)
        if self.state not in ("active", "suspended"):
            raise UserError(_("Endorsements are only available for Active or Suspended Policies."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Create Policy Endorsement"),
            "res_model": "fleetone.insurance.policy.endorse.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_policy_id": self.id},
        }

    def action_open_claim_register_wizard(self):
        self.ensure_one()
        require_insurance_user(self.env)
        if self.state != "active":
            raise UserError(_("New Claims can only be registered against an Active Policy."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Register Insurance Claim"),
            "res_model": "fleetone.insurance.claim.register.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_policy_id": self.id},
        }

    def action_view_claims(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Policy Claims"), "res_model": "fleetone.insurance.claim", "view_mode": "list,kanban,form,pivot,graph", "domain": [("policy_id", "=", self.id)], "context": {"default_policy_id": self.id}}

    def action_view_units(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Covered Units"), "res_model": "fleetone.insurance.policy.vehicle", "view_mode": "list,form,calendar", "domain": [("policy_id", "=", self.id)], "context": {"default_policy_id": self.id}}

    def action_view_coverage(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Policy Coverage"), "res_model": "fleetone.insurance.policy.coverage", "view_mode": "list,form", "domain": [("policy_id", "=", self.id)], "context": {"default_policy_id": self.id}}

    def action_view_endorsements(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Policy Endorsements"), "res_model": "fleetone.insurance.endorsement", "view_mode": "list,form", "domain": [("policy_id", "=", self.id)], "context": {"default_policy_id": self.id}}

    def action_view_premiums(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Premium Schedule"), "res_model": "fleetone.insurance.premium", "view_mode": "list,form,pivot,graph", "domain": [("policy_id", "=", self.id)], "context": {"default_policy_id": self.id}}

    def action_view_events(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Audit Events"), "res_model": "fleetone.insurance.claim.event", "view_mode": "list,form", "domain": [("policy_id", "=", self.id)]}

    def action_view_documents(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Documents"), "res_model": "fleetone.document", "view_mode": "list,form", "domain": [("insurance_policy_id", "=", self.id)], "context": {"default_document_scope": "insurance", "default_insurance_policy_id": self.id}}

    def action_view_purchases(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Insurance Purchases"), "res_model": "purchase.order", "view_mode": "list,form", "domain": [("fleetone_insurance_policy_id", "=", self.id)], "context": {"default_fleetone_insurance_policy_id": self.id, "default_fleetone_insurance_procurement_kind": "premium"}}

    def action_view_renewals(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Renewal Policies"), "res_model": "fleetone.insurance.policy", "view_mode": "list,form", "domain": [("previous_policy_id", "=", self.id)]}

    def action_open_contract(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        if not self.contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Related Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}

    def action_print_policy(self):
        self.ensure_one(); require_insurance_viewer(self.env)
        return self.env.ref("fleetone_insurance.action_report_insurance_policy").report_action(self)

    @api.model
    def _cron_review_policy_expiry(self):
        today = fields.Date.context_today(self)
        policies = self.search(
            [
                ("state", "in", ("active", "suspended")),
                ("renewal_notice_date", "!=", False),
                ("renewal_notice_date", "<=", today),
                ("date_end", ">=", today),
            ]
        )
        activity_type = self.env.ref(
            "fleetone_insurance.mail_activity_type_insurance_renewal", raise_if_not_found=False
        )
        if not activity_type:
            return True
        Activity = self.env["mail.activity"]
        model_id = self.env["ir.model"]._get_id(self._name)
        for policy in policies:
            exists = Activity.search_count(
                [
                    ("res_model_id", "=", model_id),
                    ("res_id", "=", policy.id),
                    ("activity_type_id", "=", activity_type.id),
                    ("user_id", "=", policy.responsible_user_id.id),
                ]
            )
            if not exists:
                policy.activity_schedule(
                    activity_type_id=activity_type.id,
                    user_id=policy.responsible_user_id.id,
                    summary=_("Insurance renewal review"),
                    note=_("Policy %(policy)s expires on %(date)s.", policy=policy.policy_number, date=policy.date_end),
                )
        expired = self.search([("state", "in", ("active", "suspended")), ("date_end", "<", today)])
        for policy in expired:
            policy._internal_write({"state": "expired"})
            policy._create_event("policy_expired", _("Policy expired automatically by scheduled review."))
            policy.vehicle_ids._sync_vehicle_summary()
        return True

