"""Company-owned reminder configuration. Activation is a guarded business action."""

from ast import literal_eval
import json
import math
import pytz
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from ..services.policy import expression_paths, fingerprint
from ..adapters.requirements import SPECIAL_FIELDS
from .common import internal_context, is_internal, require_manager, require_company

STATES = [
    ("draft", "Draft"),
    ("validated", "Validated"),
    ("active", "Active"),
    ("paused", "Paused"),
]


class ReminderBinding(models.Model):
    _name = "fleetone.alertone.binding"
    _description = "FleetOne Reminder Binding"
    _inherit = ["mail.thread"]
    _order = "company_id,code"
    name = fields.Char(required=True)
    catalogue_id = fields.Many2one(
        "fleetone.alertone.catalogue", required=True, ondelete="restrict", tracking=True
    )
    code = fields.Char(related="catalogue_id.code", store=True, index=True)
    category = fields.Char(related="catalogue_id.category", store=True, index=True)
    source_model = fields.Char(related="catalogue_id.source_model", store=True)
    source_gap = fields.Boolean(related="catalogue_id.source_gap")
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda s: s.env.company, index=True
    )
    timezone = fields.Char(required=True, default="Asia/Makassar")
    evaluator_id = fields.Many2one(
        "res.users", required=True, default=lambda s: s.env.user, ondelete="restrict"
    )
    assigned_user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda s: s.env.user,
        ondelete="restrict",
        tracking=True,
    )
    recipient_group_ids = fields.Many2many(
        "alertone.recipient.group", "fo_ab_binding_group_rel", "binding_id", "group_id"
    )
    recipient_user_ids = fields.Many2many(
        "res.users", "fo_ab_binding_user_rel", "binding_id", "user_id"
    )
    channel_ids = fields.Many2many(
        "alertone.channel",
        "fo_ab_binding_channel_rel",
        "binding_id",
        "channel_id",
        required=True,
        default=lambda s: s.env.ref("alertone.channel_in_app")
        | s.env.ref("alertone.channel_popup"),
    )
    state = fields.Selection(
        STATES, default="draft", required=True, readonly=True, index=True, tracking=True
    )
    selector_domain = fields.Text(
        default="[]",
        help="Literal Odoo domain for the selected category, never Python code.",
    )
    service_point_values = fields.Text(
        string="Service Points (one exact value per line)"
    )
    license_type_ids = fields.Many2many(
        "fleetone.license.type",
        "fo_ab_binding_lictype_rel",
        "binding_id",
        "type_id",
        string="Vehicle License Types",
    )
    repair_code_ids = fields.Many2many(
        "fleetone.pm.repair.code",
        "fo_ab_binding_pmcode_rel",
        "binding_id",
        "code_id",
        string="PM Repair Codes",
    )
    date_basis = fields.Selection(
        [
            ("primary", "Primary expiry / business deadline"),
            ("earliest", "Earliest configured action deadline"),
        ],
        default="primary",
        required=True,
        help="Primary uses the catalogue primary deadline; earliest may use renewal notice/review dates instead of legal expiry.",
    )
    lead_days = fields.Integer(default=30, required=True)
    soon_days = fields.Integer(default=7, required=True)
    sla_hours = fields.Float(default=24, required=True)
    distance_margin = fields.Float(
        default=2000,
        required=True,
        help="Uses the source owner distance unit. PM/Fluid status adapters use owner thresholds instead.",
    )
    hours_margin = fields.Float(default=50, required=True)
    tread_margin = fields.Float(default=1, required=True)
    age_days = fields.Integer(default=1825, required=True)
    variance_percent = fields.Float(default=20, required=True)
    evaluation_minutes = fields.Integer(default=15, required=True)
    reminder_minutes = fields.Integer(default=1440, required=True)
    reopen_after_hours = fields.Float(
        default=0,
        help="0 respects manual resolution/dismissal until the next stage or source cycle.",
    )
    external_reminder_reviewed = fields.Boolean(
        string="Legacy/native reminder overlap reviewed"
    )
    overlap_note = fields.Text()
    activated_catalogue_digest = fields.Char(readonly=True, copy=False)
    activated_at = fields.Datetime(readonly=True, copy=False)
    next_run_at = fields.Datetime(readonly=True, index=True, copy=False)
    cursor_id = fields.Integer(readonly=True, copy=False)
    reconcile_cursor_id = fields.Integer(readonly=True, copy=False)
    last_success_at = fields.Datetime(readonly=True, copy=False)
    last_run_at = fields.Datetime(readonly=True, copy=False)
    last_run_state = fields.Selection(
        [
            ("never", "Never"),
            ("done", "Done"),
            ("partial", "Partial / Record Errors"),
            ("error", "Error"),
        ],
        default="never",
        readonly=True,
    )
    validation_message = fields.Text(readonly=True)
    alert_rule_id = fields.Many2one(
        "alertone.alert.rule", readonly=True, copy=False, ondelete="restrict"
    )
    episode_ids = fields.One2many(
        "fleetone.alertone.episode", "binding_id", readonly=True
    )
    run_ids = fields.One2many("fleetone.alertone.run", "binding_id", readonly=True)
    episode_count = fields.Integer(compute="_compute_counts")
    alert_count = fields.Integer(compute="_compute_counts")
    run_count = fields.Integer(compute="_compute_counts")
    _company_catalogue_unique = models.Constraint(
        "UNIQUE(company_id,catalogue_id)",
        "Only one binding per company and catalogue requirement is allowed.",
    )

    def _compute_counts(self):
        for record in self:
            record.episode_count = self.env["fleetone.alertone.episode"].search_count(
                [("binding_id", "=", record.id)]
            )
            record.alert_count = self.env["alertone.alert"].search_count(
                [("fleetone_bridge_binding_id", "=", record.id)]
            )
            record.run_count = self.env["fleetone.alertone.run"].search_count(
                [("binding_id", "=", record.id)]
            )

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        protected = {
            "state",
            "alert_rule_id",
            "cursor_id",
            "reconcile_cursor_id",
            "activated_at",
            "activated_catalogue_digest",
            "last_success_at",
            "last_run_state",
            "last_run_at",
            "next_run_at",
            "validation_message",
        }
        if not is_internal(self.env) and any(
            protected.intersection(v) for v in vals_list
        ):
            raise AccessError(_("Binding lifecycle is action controlled."))
        records = super().create(vals_list)
        records._check_users()
        return records

    def write(self, vals):
        if not is_internal(self.env):
            require_manager(self.env)
            for record in self.sorted("id"):
                record._lock_binding()
            protected = {
                "state",
                "alert_rule_id",
                "cursor_id",
                "reconcile_cursor_id",
                "activated_at",
                "activated_catalogue_digest",
                "last_success_at",
                "last_run_state",
                "last_run_at",
                "next_run_at",
                "validation_message",
                "company_id",
                "catalogue_id",
            }
            if protected.intersection(vals):
                raise AccessError(
                    _("Lifecycle/identity fields require controlled actions.")
                )
            if any(r.state in ("active", "validated") for r in self):
                raise AccessError(
                    _(
                        "Pause the binding before editing configuration; validate again afterwards."
                    )
                )
        result = super().write(vals)
        if not is_internal(self.env):
            self._check_users()
        return result

    def unlink(self):
        raise AccessError(
            _("Pause unused reminder bindings; audit history must be retained.")
        )

    @api.constrains(
        "lead_days",
        "soon_days",
        "sla_hours",
        "distance_margin",
        "hours_margin",
        "tread_margin",
        "age_days",
        "variance_percent",
        "evaluation_minutes",
        "reminder_minutes",
        "reopen_after_hours",
        "timezone",
    )
    def _check_parameters(self):
        for r in self:
            values = [
                r.lead_days,
                r.soon_days,
                r.sla_hours,
                r.distance_margin,
                r.hours_margin,
                r.tread_margin,
                r.variance_percent,
                r.reopen_after_hours,
            ]
            if (
                any(not math.isfinite(v) or v < 0 for v in values)
                or r.soon_days > r.lead_days
            ):
                raise ValidationError(
                    _(
                        "Thresholds must be finite and nonnegative; Soon Days must not exceed Lead Days."
                    )
                )
            if r.evaluation_minutes < 1 or r.reminder_minutes < 1 or r.age_days < 1:
                raise ValidationError(
                    _("Evaluation, reminder interval and age must be positive.")
                )
            if (
                r.evaluation_minutes > 10080
                or r.reminder_minutes > 525600
                or r.lead_days > 36500
                or r.age_days > 36500
                or r.sla_hours > 876000
                or r.reopen_after_hours > 876000
            ):
                raise ValidationError(
                    _("Intervals exceed the supported scheduler safety limits.")
                )
            if r.timezone not in pytz.all_timezones_set:
                raise ValidationError(_("Use a valid IANA timezone."))

    def _check_users(self):
        for r in self:
            require_company(r)
            for user in r.evaluator_id | r.assigned_user_id | r.recipient_user_ids:
                if (
                    not user.active
                    or user.share
                    or r.company_id not in user.company_ids
                ):
                    raise ValidationError(
                        _(
                            "Evaluator, assignee and recipients must be active internal users allowed in this company."
                        )
                    )
            if (
                not self.env.su
                and not self.env.user.has_group("base.group_system")
                and r.evaluator_id != self.env.user
            ):
                raise AccessError(
                    _(
                        "Only a System Administrator can configure another evaluator identity."
                    )
                )
            if not r.assigned_user_id.has_group("alertone.group_alertone_user"):
                raise ValidationError(_("The assignee needs AlertOne User access."))
            if any(
                g.company_id and g.company_id != r.company_id
                for g in r.recipient_group_ids
            ):
                raise ValidationError(
                    _(
                        "Recipient groups must be shared or belong to the binding company."
                    )
                )
