# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .demo_internal import internal_context, is_internal, require_demo_viewer

RUNTIME_BUILD_ID = "FLEETONE-DEMO/19.0.3.0.44/RESET-FAST-EXACT-V1"
RUNTIME_RESET_CONTRACT = "EXACT-REGISTRY / OWNER-ROOT-FIRST / EXACT-SIDE-EFFECT-CLOSE"

_PROFILE_DEFAULTS = {
    "quick": {"historical_period_days": 30, "volume_scale": 1, "deterministic_seed": 4101},
    "sales": {"historical_period_days": 180, "volume_scale": 1, "deterministic_seed": 5202},
    "full": {"historical_period_days": 365, "volume_scale": 1, "deterministic_seed": 6303},
    "training": {"historical_period_days": 120, "volume_scale": 1, "deterministic_seed": 7404},
}


class FleetOneDemoDataset(models.Model):
    _name = "fleetone.demo.dataset"
    _description = "FleetOne Enterprise Demo Dataset"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, copy=False, readonly=True, default="/")
    profile = fields.Selection([
        ("quick", "Quick Demo"), ("sales", "Sales Demo"),
        ("full", "Full Enterprise Demo"), ("training", "Training Dataset"),
    ], required=True, default="quick", tracking=True)
    control_company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, index=True
    )
    demo_company_id = fields.Many2one("res.company", readonly=True, index=True)
    foundation_id = fields.Many2one(
        "fleetone.demo.foundation", readonly=True, index=True, ondelete="restrict"
    )
    reference_date = fields.Date(required=True, default=fields.Date.context_today, index=True)
    reference_timezone = fields.Char(default="Asia/Jakarta", required=True)
    reference_clock_mode = fields.Selection([
        ("owner_clock_aligned", "Owner Clock Aligned"),
        ("fixed_scenario_only", "Fixed Scenario Only"),
    ], default="owner_clock_aligned", required=True)
    historical_period_days = fields.Integer(default=30, required=True)
    volume_scale = fields.Integer(default=1, required=True)
    deterministic_seed = fields.Integer(default=4101, required=True)
    generator_version = fields.Char(default="2026.09.21.MBM2", required=True, readonly=True)
    source_contract_version = fields.Char(
        default="FleetOne-Demo-ModelByModel/2026.09.21.MBM2", required=True, readonly=True
    )
    source_snapshot_evidence = fields.Char(
        default="fleetone(20260921-003140).md", readonly=True
    )
    source_fingerprint = fields.Char(readonly=True)
    runtime_build_identity = fields.Char(
        string="Runtime Build Identity", compute="_compute_runtime_build_identity"
    )
    runtime_source_module = fields.Char(
        string="Runtime Python Source", compute="_compute_runtime_build_identity"
    )
    runtime_reset_contract = fields.Char(
        string="Runtime Reset Contract", compute="_compute_runtime_build_identity"
    )

    state = fields.Selection([
        ("draft", "Draft"), ("preflight", "Preflight"),
        ("generating", "Generating"), ("generated", "Generated"),
        ("validating", "Validating"), ("ready", "Ready"), ("failed", "Failed"),
        ("resetting", "Resetting"), ("reset", "Reset"),
        ("reset_partial", "Reset Partial"), ("archived", "Archived"),
    ], default="draft", required=True, readonly=True, index=True, tracking=True)

    generation_started_at = fields.Datetime(readonly=True)
    generation_finished_at = fields.Datetime(readonly=True)
    generated_by_id = fields.Many2one("res.users", readonly=True)
    failure_step = fields.Char(readonly=True)
    failure_message = fields.Text(readonly=True)
    operation_revision = fields.Integer(default=0, readonly=True)
    current_operation_type = fields.Char(readonly=True)
    operation_started_at = fields.Datetime(readonly=True)

    compatibility_status = fields.Selection([
        ("not_checked", "Not Checked"), ("compatible", "Compatible"),
        ("incompatible", "Incompatible"),
    ], default="not_checked", readonly=True, index=True)
    compatibility_checked_at = fields.Datetime(readonly=True)
    compatibility_message = fields.Text(readonly=True)
    demo_generation_enabled = fields.Boolean(
        string="Demo Generation Enabled (Backend)",
        compute="_compute_demo_safety_status",
    )
    demo_destructive_enabled = fields.Boolean(
        string="Reset / Rebuild Enabled (Backend)",
        compute="_compute_demo_safety_status",
    )
    demo_safety_summary = fields.Char(
        string="Demo Safety Readback",
        compute="_compute_demo_safety_status",
    )

    validation_status = fields.Selection([
        ("not_validated", "Not Validated"), ("validating", "Validating"),
        ("pass", "Pass"), ("attention", "Attention"), ("failed", "Failed"),
    ], default="not_validated", readonly=True, index=True)
    last_validation_date = fields.Datetime(readonly=True)
    validation_token = fields.Char(readonly=True, index=True)
    validation_pass_count = fields.Integer(default=0, readonly=True)
    validation_warn_count = fields.Integer(default=0, readonly=True)
    validation_fail_count = fields.Integer(default=0, readonly=True)
    validation_gap_count = fields.Integer(default=0, readonly=True)
    validation_blocking_gap_count = fields.Integer(default=0, readonly=True)
    readiness_status = fields.Selection([
        ("not_run", "Not Run"), ("ready", "Ready"),
        ("attention", "Attention"), ("blocked", "Blocked"),
    ], default="not_run", readonly=True, index=True)
    readiness_summary = fields.Text(readonly=True)

    last_reset_at = fields.Datetime(readonly=True)
    last_reset_by_id = fields.Many2one("res.users", readonly=True)
    last_reset_result = fields.Selection([
        ("not_run", "Not Run"), ("complete", "Complete"), ("partial", "Partial"),
        ("blocked", "Blocked"), ("failed", "Failed"),
    ], default="not_run", readonly=True)
    reset_revision = fields.Integer(default=0, readonly=True)

    # Execute Next 10 is orchestration over the same shared Journey Engine.
    # These fields retain only bounded batch evidence and the downloadable JSON
    # diagnostic; they do not create a second generation source of truth.
    last_batch_run_at = fields.Datetime(readonly=True)
    last_batch_limit = fields.Integer(default=0, readonly=True)
    last_batch_executed_count = fields.Integer(default=0, readonly=True)
    last_batch_pass_count = fields.Integer(default=0, readonly=True)
    last_batch_result = fields.Selection([
        ("not_run", "Not Run"),
        ("pass", "Batch PASS / More Remain"),
        ("complete", "Dataset Journeys Complete"),
        ("stopped", "Stopped Fail-Closed"),
    ], default="not_run", readonly=True, index=True)
    last_batch_summary = fields.Text(readonly=True)
    last_batch_diagnostic_attachment_id = fields.Many2one(
        "ir.attachment", readonly=True, copy=False, ondelete="set null"
    )

    record_ids = fields.One2many("fleetone.demo.record", "dataset_id", readonly=True)
    generation_log_ids = fields.One2many(
        "fleetone.demo.generation.log", "dataset_id", readonly=True
    )
    validation_line_ids = fields.One2many(
        "fleetone.demo.validation.line", "dataset_id", readonly=True
    )
    owned_record_count = fields.Integer(compute="_compute_counts")
    side_effect_record_count = fields.Integer(compute="_compute_counts")
    reference_record_count = fields.Integer(compute="_compute_counts")
    retained_immutable_count = fields.Integer(compute="_compute_counts")
    reset_blocked_count = fields.Integer(compute="_compute_counts")
    registry_active_count = fields.Integer(compute="_compute_counts")
    generation_log_count = fields.Integer(compute="_compute_counts")
    record_statistics = fields.Text(compute="_compute_counts")

    _uniq_code = models.Constraint("UNIQUE(code)", "Demo Dataset Code must be unique.")

    @api.model_create_multi
    def create(self, vals_list):
        normalized = []
        for original in vals_list:
            vals = dict(original)
            profile = vals.get("profile") or "quick"
            defaults = _PROFILE_DEFAULTS.get(profile, _PROFILE_DEFAULTS["quick"])
            for key, value in defaults.items():
                vals.setdefault(key, value)
            if not vals.get("code") or vals.get("code") == "/":
                vals["code"] = (
                    self.env["ir.sequence"].next_by_code("fleetone.demo.dataset")
                    or "DEMO-DATASET"
                )
            normalized.append(vals)
        return super().create(normalized)

    @api.onchange("profile")
    def _onchange_profile_defaults(self):
        for record in self:
            defaults = _PROFILE_DEFAULTS.get(record.profile or "quick")
            if defaults and record.state in (False, "draft", "reset"):
                record.historical_period_days = defaults["historical_period_days"]
                record.volume_scale = defaults["volume_scale"]
                record.deterministic_seed = defaults["deterministic_seed"]

    @api.depends_context("uid")
    def _compute_runtime_build_identity(self):
        # Values come from the Python module currently loaded in the Odoo
        # worker.  They therefore prove runtime code identity, not merely the
        # database manifest value.
        for record in self:
            record.runtime_build_identity = RUNTIME_BUILD_ID
            record.runtime_source_module = __file__
            record.runtime_reset_contract = RUNTIME_RESET_CONTRACT

    def _compute_demo_safety_status(self):
        safety = self.env["fleetone.demo.safety"]
        generation_enabled = safety.generation_enabled()
        destructive_enabled = safety.destructive_enabled()
        summary = _(
            "Generate: %(generate)s | Reset/Rebuild: %(destructive)s",
            generate=_("ENABLED") if generation_enabled else _("DISABLED"),
            destructive=_("ENABLED") if destructive_enabled else _("DISABLED"),
        )
        for record in self:
            record.demo_generation_enabled = generation_enabled
            record.demo_destructive_enabled = destructive_enabled
            record.demo_safety_summary = summary

    @api.depends("record_ids.ownership_type", "record_ids.registry_state", "generation_log_ids")
    def _compute_counts(self):
        for rec in self:
            active = rec.record_ids.filtered(lambda row: row.registry_state == "active")
            rec.owned_record_count = len(active.filtered(lambda row: row.ownership_type == "created_owned"))
            rec.side_effect_record_count = len(active.filtered(lambda row: row.ownership_type == "side_effect_owned"))
            rec.reference_record_count = len(active.filtered(lambda row: row.ownership_type == "reference_only"))
            rec.retained_immutable_count = len(rec.record_ids.filtered(
                lambda row: row.registry_state == "retained" or row.ownership_type == "retained_immutable"
            ))
            rec.reset_blocked_count = len(rec.record_ids.filtered(lambda row: row.registry_state == "reset_blocked"))
            rec.registry_active_count = len(active)
            rec.generation_log_count = len(rec.generation_log_ids)
            rec.record_statistics = _(
                "Created: %(created)s | Side effects: %(side)s | References: %(refs)s | "
                "Retained: %(retained)s | Blocked: %(blocked)s",
                created=rec.owned_record_count, side=rec.side_effect_record_count,
                refs=rec.reference_record_count, retained=rec.retained_immutable_count,
                blocked=rec.reset_blocked_count,
            )

    @api.constrains("historical_period_days", "volume_scale", "deterministic_seed")
    def _check_positive(self):
        for rec in self:
            if not 1 <= rec.historical_period_days <= 3650:
                raise ValidationError(_("Historical Period must be 1..3650 days."))
            if not 1 <= rec.volume_scale <= 20:
                raise ValidationError(_("Volume Scale must be 1..20."))
            if rec.deterministic_seed <= 0:
                raise ValidationError(_("Deterministic Seed must be positive."))

    def write(self, vals):
        if vals.get("state") == "ready" and not self.env.context.get("_fleetone_demo_validation_ready"):
            raise AccessError(_("Ready state is owned by Validate Dataset."))
        protected = {
            "operation_revision", "current_operation_type", "operation_started_at",
            "failure_step", "failure_message", "demo_company_id", "foundation_id",
            "last_reset_at", "last_reset_by_id", "last_reset_result", "reset_revision",
            "last_batch_run_at", "last_batch_limit", "last_batch_executed_count",
            "last_batch_pass_count", "last_batch_result", "last_batch_summary",
            "last_batch_diagnostic_attachment_id",
        }
        if protected.intersection(vals) and not (
            is_internal(self.env)
            or self.env.context.get("_fleetone_demo_operation_internal")
            or self.env.context.get("_fleetone_demo_reset_internal")
        ):
            raise AccessError(_("Operation/reset evidence is controlled by FleetOne Demo services."))
        configuration_fields = {
            "name", "profile", "control_company_id", "reference_date",
            "reference_timezone", "reference_clock_mode", "historical_period_days",
            "volume_scale", "deterministic_seed",
        }
        if configuration_fields.intersection(vals) and any(
            record.state not in ("draft", "reset") for record in self
        ):
            raise UserError(_("Dataset configuration can be changed only while Draft or Reset."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Demo Dataset controllers are audit evidence. Archive them instead."))

    def action_run_source_preflight(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        return self.env["fleetone.demo.compatibility.service"].run_preflight(self)

    def action_generate(self):
        self.ensure_one()
        self.env["fleetone.demo.safety"].require_generation_authority()
        if self.state not in ("draft", "reset", "failed"):
            raise UserError(
                _("Dataset cannot Generate from state %s. Validate the existing payload or use Reset/Rebuild.")
                % self.state
            )
        if self.profile == "quick":
            self.env["fleetone.demo.quick.acceptance.contract"].assert_generation_clean_slate(self)
        self.env["fleetone.demo.compatibility.service"].assert_compatible(self)

        def payload(runtime_env, journal):
            clock = runtime_env["fleetone.demo.clock"].for_dataset(self)
            return runtime_env["fleetone.demo.profile.generator"].generate_profile(self, clock)

        return self.env["fleetone.demo.operation.runtime"].run_atomic_payload(
            self, "generate", payload, "generated"
        )

    def action_validate_dataset(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        summary = self.env["fleetone.demo.validation.service"].validate_dataset(self)

        # Odoo web actions may only expose standard action keys.  Keep the
        # machine-readable summary internal and
        # open the current immutable Validation Evidence for the human operator.
        action = self.action_open_validation()
        # Use the token returned by this exact validation run rather than relying
        # on a possibly prefetched field value from the pre-validation recordset.
        # Validate may have rebound to the Demo Company environment.
        action["domain"] = [
            ("dataset_id", "=", self.id),
            ("validation_token", "=", summary.get("validation_token")),
        ]
        action["name"] = _("%s Validation — %s") % (
            dict(self._fields["profile"].selection).get(self.profile, self.profile),
            str(summary.get("status") or "unknown").upper(),
        )
        action["target"] = "current"
        action["context"] = (
            {"search_default_fail": 1}
            if summary.get("status") == "failed"
            else {}
        )
        return action

    def action_open_records(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Owned / Referenced Records"),
                "res_model":"fleetone.demo.record","view_mode":"list,form",
                "domain":[("dataset_id","=",self.id)]}

    def action_open_validation(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Dataset Validation"),
                "res_model":"fleetone.demo.validation.line","view_mode":"list,form",
                "domain":[("dataset_id","=",self.id),("validation_token","=",self.validation_token)]}

    def action_open_generation_log(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Generation Log"),
                "res_model":"fleetone.demo.generation.log","view_mode":"list,form",
                "domain":[("dataset_id","=",self.id)]}

    def _open_reset_rebuild_confirmation(self, operation_type):
        """Materialize the destructive confirmation inside exact Dataset scope."""
        self.ensure_one()
        rebuild = operation_type == "rebuild"
        self.env["fleetone.demo.safety"].require_destructive_authority(rebuild=rebuild)
        scope_service = self.env["fleetone.demo.company.scope"]
        scope = scope_service.activate_for_dataset(self)
        dataset = self.with_env(scope.env)
        preview = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(
            dataset, operation_type
        )
        confirmation = scope.env["fleetone.demo.reset.rebuild.wizard"].create({
            "dataset_id": dataset.id,
            "operation_type": operation_type,
            "preview_id": preview.id,
        })
        action_context = scope_service.action_context_for_dataset(
            dataset,
            {
                "default_dataset_id": dataset.id,
                "default_operation_type": operation_type,
                "default_preview_id": preview.id,
            },
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("%s Quick Demo Dataset") % ("Rebuild" if rebuild else "Reset")
            if self.profile == "quick"
            else _("%s Demo Dataset") % ("Rebuild" if rebuild else "Reset"),
            "res_model": "fleetone.demo.reset.rebuild.wizard",
            "res_id": confirmation.id,
            "view_mode": "form",
            "target": "new",
            "context": action_context,
        }

    def action_open_reset_preview(self):
        """Build and open a real read-only exact ownership Reset Preview.

        The previous implementation only opened an empty transient form and let a
        later RPC materialize the preview.  That made the browser company context
        part of the correctness contract.  Preview is now created server-side in
        the explicit Demo+control company scope before the action is returned.
        """
        self.ensure_one()
        self.env["fleetone.demo.safety"].require_destructive_authority(rebuild=False)
        scope_service = self.env["fleetone.demo.company.scope"]
        scope = scope_service.activate_for_dataset(self)
        dataset = self.with_env(scope.env)
        preview = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(
            dataset, "reset"
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Quick Reset Preview") if self.profile == "quick" else _("Reset Preview"),
            "res_model": "fleetone.demo.reset.preview.wizard",
            "res_id": preview.id,
            "view_mode": "form",
            "target": "new",
            "context": scope_service.action_context_for_dataset(
                dataset,
                {
                    "default_dataset_id": dataset.id,
                    "default_operation_type": "reset",
                },
            ),
        }

    def action_open_reset(self):
        return self._open_reset_rebuild_confirmation("reset")

    def action_open_rebuild(self):
        return self._open_reset_rebuild_confirmation("rebuild")
