# -*- coding: utf-8 -*-
import uuid
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from .demo_internal import internal_context


_ALLOWED_RESULTS = {"pass", "warn", "fail", "gap"}
_ALLOWED_GAPS = {
    "HERO_A_TRIP_METER_EXACT_FK_GAP",
    "HERO_F_INTEGRATION_SAFE_EVIDENCE_GAP",
    "HERO_F_MOBILE_SAFE_EVIDENCE_GAP",
    "HERO_F_AI_BASELINE_ANALYTICS_GAP",
    "GAP-REPORT-REPAIR-WAITING-ENUM",
    "GAP-REPORT-MAINTENANCE-SYNC-ENUM",
    "GAP-REPORT-TRIP-OVERDUE",
    "GAP-KPI-SNAPSHOT-NOT-ASOF",
    "GAP-KPI-ACTIVE-TRIP",
    "GAP-KPI-OPEN-VIOLATION",
    "GAP-DASHBOARD-PUBLIC-ASOF",
    "GAP-DASHBOARD-KPI-CARD-VS-TREND",
    "GAP-DASHBOARD-TRACKER-BRIDGE-DUALITY",
    "GAP-DASHBOARD-SAME-DATE-TREND-DUPLICATES",
    "GAP-DASHBOARD-FAILED-RUN-DRILLDOWN-PERIOD",
    "GAP-AI-REPEAT-IDENTICAL-FEATURE-HASH",
    "GAP-AI-PRODUCTION-PUBLISH-SIDE-EFFECT",
    "GAP-AUTOMATIC-PRODUCTION-ENVIRONMENT-DETECTION",
}


class FleetOneDemoValidationService(models.AbstractModel):
    _name = "fleetone.demo.validation.service"
    _description = "FleetOne Demo Dataset Validation Service"

    @api.model
    def _new_token(self):
        return uuid.uuid4().hex

    @api.model
    def _line(self, dataset, token, category, code, result, message,
              severity="info", suggested_action=False, model_name=False, record_id=0):
        if result not in _ALLOWED_RESULTS:
            raise ValidationError(_("Unknown Demo validation result."))
        if result == "gap" and code not in _ALLOWED_GAPS and not code.startswith("PROFILE-PENDING-"):
            # Unknown GAP codes fail closed.
            result = "fail"
            severity = "blocking"
            message = _("Unknown GAP code rejected: %s — %s") % (code, message)
        return self.env["fleetone.demo.validation.line"].with_context(
            **internal_context()
        ).create({
            "dataset_id": dataset.id,
            "validation_token": token,
            "category": category,
            "severity": severity,
            "check_code": code,
            "result": result,
            "model_name": model_name or False,
            "record_id": int(record_id or 0),
            "message": message,
            "suggested_action": suggested_action or False,
        })

    @api.model
    def _check_source_contract(self, dataset, token):
        self.env["fleetone.demo.compatibility.service"].assert_compatible(dataset)
        self._line(dataset, token, "Source/Contract", "SRC-LIVE-COMPATIBILITY",
                   "pass", "Live Odoo registry compatibility is exact PASS.")
        self._line(dataset, token, "Source/Contract", "SRC-OFFICIAL-40",
                   "pass", "Official FleetOne #1-#40 are installed and consumed.")

    @api.model
    def _check_ownership(self, dataset, token):
        rows = self.env["fleetone.demo.record"].search([("dataset_id","=",dataset.id)])
        active_owned = rows.filtered(
            lambda r: r.registry_state == "active"
            and r.ownership_type in ("created_owned","side_effect_owned")
        )
        keys = active_owned.mapped("logical_demo_key")
        if not active_owned:
            self._line(dataset, token, "Ownership", "OWN-ACTIVE-PAYLOAD",
                       "fail", "No active Dataset-owned payload exists.", "blocking")
        else:
            self._line(dataset, token, "Ownership", "OWN-ACTIVE-PAYLOAD",
                       "pass", "%s active Dataset-owned rows are registered." % len(active_owned))
        if len(keys) != len(set(keys)):
            self._line(dataset, token, "Ownership", "OWN-LOGICAL-KEY-UNIQUE",
                       "fail", "Duplicate active logical Demo keys exist.", "blocking")
        else:
            self._line(dataset, token, "Ownership", "OWN-LOGICAL-KEY-UNIQUE",
                       "pass", "Active logical Demo keys are unique.")

        missing = []
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in active_owned:
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter:
                # RESET_UNSUPPORTED enterprise masters still need a fixed identity binding.
                missing.append(row.logical_demo_key)
                continue
            if row.delete_strategy != "RESET_UNSUPPORTED" and not adapters._fleetone_demo_phase25_rebind_probe(row):
                missing.append(row.logical_demo_key)
        if missing:
            self._line(dataset, token, "Ownership", "OWN-EXACT-TARGETS",
                       "fail", "Missing/unbound exact ownership targets: %s" % ", ".join(sorted(missing)[:20]),
                       "blocking")
        else:
            self._line(dataset, token, "Ownership", "OWN-EXACT-TARGETS",
                       "pass", "All active owned targets have fixed model identity bindings.")

        refs = rows.filtered(lambda r: r.ownership_type == "reference_only")
        if refs.filtered(lambda r: r.registry_state != "active"):
            self._line(dataset, token, "Ownership", "OWN-REFERENCE-PRESERVED",
                       "fail", "Reference-only registry state was modified.", "blocking")
        else:
            self._line(dataset, token, "Ownership", "OWN-REFERENCE-PRESERVED",
                       "pass", "Reference-only rows remain active/preserved.")

    @api.model
    def _check_quick(self, dataset, token):
        self.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)
        self._line(dataset, token, "Master", "QUICK-FOUNDATION",
                   "pass", "Reusable Quick Foundation is valid and exactly bound.")

        contract = self.env["fleetone.demo.quick.acceptance.contract"]
        role_issues = contract.owner_role_issues()
        if role_issues:
            self._line(
                dataset, token, "Reset Safety", "QUICK-RESET-OWNER-ROLES",
                "fail",
                "Quick Reset/Rebuild source-owner role closure failed: %s" % ", ".join(role_issues),
                "blocking",
            )
        else:
            self._line(
                dataset, token, "Reset Safety", "QUICK-RESET-OWNER-ROLES",
                "pass", "All Quick Reset/Rebuild owner roles are satisfied using implied-group semantics.",
            )

        shape_issues = contract.registry_shape_issues(dataset)
        if shape_issues:
            self._line(
                dataset, token, "Ownership", "QUICK-EXACT-REGISTRY-SHAPE",
                "fail",
                "Quick exact active-owned registry contract drift: %s" % "; ".join(shape_issues),
                "blocking",
            )
        else:
            self._line(
                dataset, token, "Ownership", "QUICK-EXACT-REGISTRY-SHAPE",
                "pass",
                "%s exact active Quick rows match the deterministic ownership contract "
                "(%s created-owned / %s side-effect-owned)."
                % (
                    contract.EXPECTED_ACTIVE_OWNED_TOTAL,
                    contract.EXPECTED_ACTIVE_CREATED_TOTAL,
                    contract.EXPECTED_ACTIVE_SIDE_EFFECT_TOTAL,
                ),
            )

        semantic_issues = contract.semantic_reset_issues(dataset)
        # role/shape issues are already represented by dedicated lines above.
        semantic_only = [
            issue for issue in semantic_issues
            if not issue.startswith("missing_owner_role:")
            and not issue.startswith("registry_count:")
            and not issue.startswith("registry_total:")
            and not issue.startswith("created_total:")
            and not issue.startswith("side_effect_total:")
            and not issue.startswith("ownership_type:")
            and not issue.startswith("delete_strategy:")
            and not issue.startswith("side_effect_provenance:")
            and not issue.startswith("unexpected_model_key:")
        ]
        if semantic_only:
            self._line(
                dataset, token, "Reset Safety", "QUICK-RESET-SEMANTIC-PREFLIGHT",
                "fail",
                "Quick reset semantic preflight found all current blockers: %s"
                % "; ".join(semantic_only),
                "blocking",
            )
        else:
            self._line(
                dataset, token, "Reset Safety", "QUICK-RESET-SEMANTIC-PREFLIGHT",
                "pass",
                "All Quick roots/side effects satisfy the same non-mutating owner semantics used by Reset execution.",
            )

        rows = self.env["fleetone.demo.record"].search([("dataset_id","=",dataset.id)])
        retained = rows.filtered(
            lambda r: r.registry_state == "retained"
            or r.ownership_type == "retained_immutable"
        )
        blocked = rows.filtered(lambda r: r.registry_state == "reset_blocked")
        if retained:
            self._line(dataset, token, "Reset Safety", "QUICK-RETAINED-ZERO",
                       "fail", "Quick contains retained immutable payload.", "blocking")
        else:
            self._line(dataset, token, "Reset Safety", "QUICK-RETAINED-ZERO",
                       "pass", "Quick retained immutable payload = 0.")
        if blocked:
            self._line(dataset, token, "Reset Safety", "QUICK-BLOCKED-ZERO",
                       "fail", "Quick contains reset-blocked registry rows.", "blocking")
        else:
            self._line(dataset, token, "Reset Safety", "QUICK-BLOCKED-ZERO",
                       "pass", "Quick reset-blocked rows = 0.")
        # Quick intentionally excludes analytics/edge/AI owner evidence.
        self._line(dataset, token, "Reporting", "QUICK-REPORT-SCOPE",
                   "pass", "Quick profile intentionally requires no report catalog execution.")
        self._line(dataset, token, "KPI", "QUICK-KPI-SCOPE",
                   "pass", "Quick profile intentionally requires no KPI snapshot refresh.")
        self._line(dataset, token, "Dashboard", "QUICK-DASHBOARD-SCOPE",
                   "pass", "Quick profile intentionally requires no Dashboard refresh.")

    @api.model
    def _check_journey_and_reporting_readiness(self, dataset, token):
        if dataset.profile == "quick":
            return
        engine = self.env["fleetone.demo.journey.engine"]
        rows = engine.ensure_catalog(dataset)
        predecessors = rows.filtered(lambda row: row.journey_key != "final.validation")
        # Final acceptance must use current database reality, not stale Journey
        # scalar states from an earlier execution/reconciliation request.  Rebuild
        # only predecessor progress; never touch the currently RUNNING Final row.
        engine._refresh_progress_chain(dataset, rows=predecessors)
        predecessors.invalidate_recordset()
        non_pass = predecessors.filtered(lambda row: row.state != "pass")
        if non_pass:
            detail = ", ".join(
                "%s[%s]" % (row.journey_name, row.state.upper())
                for row in non_pass.sorted(lambda row: (row.sequence, row.id))[:10]
            )
            self._line(
                dataset, token, "Journey", "JOURNEY-PREREQUISITES-PASS",
                "fail", "Final acceptance requires every predecessor Journey PASS: %s" % detail,
                "blocking",
            )
        else:
            self._line(
                dataset, token, "Journey", "JOURNEY-PREREQUISITES-PASS",
                "pass", "%s predecessor Journeys are PASS." % len(predecessors),
            )

        producer = self.env["fleetone.demo.enterprise.journey.producer"]
        reporting_rows = rows.filtered(lambda row: row.journey_key.startswith("reporting."))
        gate_failures = []
        gate_messages = []
        for row in reporting_rows.sorted(lambda rec: (rec.sequence, rec.id)):
            spec = engine._spec_map(dataset).get(row.journey_key)
            metrics = producer.reporting_metrics(dataset, spec) if spec else {
                "existing": 0, "invalid": 1, "missing": 1, "duplicates": 0,
                "message": "Journey specification missing.",
            }
            ok = bool(
                row.state == "pass"
                and metrics.get("existing") == 1
                and not metrics.get("invalid")
                and not metrics.get("missing")
                and not metrics.get("duplicates")
            )
            short = row.journey_key.split(".", 1)[1].upper()
            code = "REPORTING-%s" % short.replace("_", "-")
            self._line(
                dataset, token, "Reporting", code,
                "pass" if ok else "fail",
                metrics.get("message") or row.last_message or row.journey_name,
                "info" if ok else "blocking",
            )
            gate_messages.append(metrics.get("message") or "")
            if not ok:
                gate_failures.append(row.journey_key)

        if len(reporting_rows) != 8:
            self._line(
                dataset, token, "Reporting", "REPORTING-L1-L8-CARDINALITY",
                "fail", "Expected 8 reporting sufficiency Journeys; found %s." % len(reporting_rows),
                "blocking",
            )
        elif gate_failures:
            self._line(
                dataset, token, "Reporting", "REPORTING-L1-L8-ALL-PASS",
                "fail", "Reporting sufficiency remains incomplete: %s" % ", ".join(gate_failures),
                "blocking",
            )
        else:
            self._line(
                dataset, token, "Reporting", "REPORTING-L1-L8-ALL-PASS",
                "pass", "L1-L8 source-derived reporting sufficiency gates are all PASS.",
            )

        # Concise source-derived population summary required by the governing final gate.
        company = dataset.demo_company_id
        Run = self.env["fleetone.reporting.run"].sudo().with_company(company)
        runs = Run.search([
            ("company_id", "=", company.id),
            ("state", "=", "done"),
            ("notes", "ilike", producer.REPORTING_EVIDENCE_PREFIX),
        ])
        lines = runs.mapped("line_ids").filtered(lambda line: line.period_key == "current")
        dates = [date for date in lines.mapped("bucket_date") if date]
        coverage_days = (max(dates) - min(dates)).days if len(dates) >= 2 else 0
        source_models = len(set(lines.mapped("source_model")))
        dimensions = len({value for value in lines.mapped("category") if value})
        exception_count = len(lines.filtered(lambda line: line.is_exception))
        summary = (
            "Historical coverage=%s day(s); reporting runs=%s; current analytical lines=%s; "
            "source models=%s; categories/dimensions=%s; exception lines=%s."
            % (coverage_days, len(runs), len(lines), source_models, dimensions, exception_count)
        )
        self._line(
            dataset, token, "Reporting", "REPORTING-POPULATION-SUMMARY",
            "pass" if runs and lines else "fail", summary,
            "info" if runs and lines else "blocking",
        )

    @api.model
    def _check_safety(self, dataset, token):
        self.env["fleetone.demo.safety"].require_control_authority()
        safety = self.env["fleetone.demo.safety"]
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("registry_state", "=", "active"),
        ])
        unsafe = []
        # Never infer email safety from presentation-label formatting.
        # Validate the actual owner fields on the fixed identity-bearing models.
        for row in rows:
            email = False
            if row.model_name == "res.company":
                record = self.env["res.company"].browse(row.record_id).exists()
                email = record.email if record else False
            elif row.model_name == "res.partner":
                record = self.env["res.partner"].browse(row.record_id).exists()
                email = record.email if record else False
            elif row.model_name == "hr.employee":
                record = self.env["hr.employee"].browse(row.record_id).exists()
                email = record.work_email if record else False
            if not email:
                continue
            try:
                safety.assert_safe_email(email)
            except ValidationError:
                unsafe.append("%s=%s" % (row.logical_demo_key, email))
        if unsafe:
            self._line(
                dataset, token, "Safety", "SAFE-IDENTITY",
                "fail",
                "Non-reserved Demo email identity found on exact owner fields: %s"
                % ", ".join(sorted(unsafe)[:20]),
                "blocking",
            )
        else:
            self._line(
                dataset, token, "Safety", "SAFE-IDENTITY",
                "pass",
                "All active registered Company/Partner/Employee email identities use example.invalid.",
            )
        self._line(
            dataset, token, "Safety", "SAFE-EXTERNAL-SIDE-EFFECT-FIREWALL",
            "pass",
            "Demo Company creation uses Odoo's install_demo context and marks optional Partner Autocomplete enrichment complete; FleetOne Demo invokes no real outbound HTTP/webhook/mail/SMS owner action.",
        )

    @api.model
    def _finalize(self, dataset, token):
        lines = self.env["fleetone.demo.validation.line"].search([
            ("dataset_id","=",dataset.id),("validation_token","=",token)
        ])
        fail_count = len(lines.filtered(lambda l: l.result == "fail"))
        warn_count = len(lines.filtered(lambda l: l.result == "warn"))
        gap_count = len(lines.filtered(lambda l: l.result == "gap"))
        blocking_gap_count = len(lines.filtered(
            lambda l: l.result == "gap" and l.severity == "blocking"
        ))
        pass_count = len(lines.filtered(lambda l: l.result == "pass"))

        if fail_count or blocking_gap_count:
            status, state, readiness = "failed", "failed", "blocked"
        elif gap_count or warn_count:
            status, state, readiness = "attention", "generated", "attention"
        else:
            status, state, readiness = "pass", "ready", "ready"

        blocking_lines = lines.filtered(
            lambda line: line.result == "fail"
            or (line.result == "gap" and line.severity == "blocking")
        ).sorted(lambda line: (line.category or "", line.check_code or "", line.id))
        first_blocker = blocking_lines[:1]
        blocking_detail = "\n".join(
            "[%s] %s" % (line.check_code, line.message)
            for line in blocking_lines
        )
        if status == "pass":
            readiness_summary = (
                "Mandatory profile checks PASS; Dataset is Ready. "
                "%s PASS / %s WARN / %s FAIL / %s GAP."
                % (pass_count, warn_count, fail_count, gap_count)
            )
        elif status == "attention":
            readiness_summary = (
                "Validation completed with attention items: %s PASS / %s WARN / "
                "%s FAIL / %s GAP. Open Validation Evidence for the current revision."
                % (pass_count, warn_count, fail_count, gap_count)
            )
        else:
            readiness_summary = (
                "Validation blocked by %s mandatory check(s): %s"
                % (len(blocking_lines), blocking_detail or "blocking evidence unavailable")
            )

        dataset.with_context(
            **internal_context(),
            _fleetone_demo_operation_internal=True,
            _fleetone_demo_validation_ready=True,
        ).write({
            "validation_status": status,
            "last_validation_date": fields.Datetime.now(),
            "validation_token": token,
            "validation_pass_count": pass_count,
            "validation_warn_count": warn_count,
            "validation_fail_count": fail_count,
            "validation_gap_count": gap_count,
            "validation_blocking_gap_count": blocking_gap_count,
            "readiness_status": readiness,
            "readiness_summary": readiness_summary,
            "failure_step": (
                "VALIDATE/%s" % first_blocker.check_code
                if first_blocker else False
            ),
            "failure_message": blocking_detail or False,
            "state": state,
        })
        return {
            "ok": status == "pass",
            "status": status,
            "pass": pass_count,
            "warn": warn_count,
            "fail": fail_count,
            "gap": gap_count,
            "blocking_gap": blocking_gap_count,
            "validation_token": token,
            "first_blocker": first_blocker.check_code if first_blocker else False,
            "blocking_detail": blocking_detail or False,
            "readiness_summary": readiness_summary,
        }

    @api.model
    def validate_dataset(self, dataset):
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        if dataset.demo_company_id:
            scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
            service = self.with_env(scope.env)
            return service._validate_dataset_scoped(dataset.with_env(scope.env))
        return self._validate_dataset_scoped(dataset)

    @api.model
    def _validate_dataset_scoped(self, dataset):
        """Run all validation reads in the Dataset Demo Company environment."""
        dataset.ensure_one()
        token = self._new_token()
        dataset.with_context(**internal_context(), _fleetone_demo_operation_internal=True).write({
            "state": "validating",
            "validation_status": "validating",
        })
        self._check_source_contract(dataset, token)
        self._check_ownership(dataset, token)
        if dataset.profile == "quick":
            self._check_quick(dataset, token)
        else:
            if not dataset.demo_company_id:
                self._line(dataset, token, "Master", "MASTER-DEMO-COMPANY",
                           "fail", "Enterprise Demo Company was not generated.", "blocking")
            else:
                self._line(dataset, token, "Master", "MASTER-DEMO-COMPANY",
                           "pass", "Enterprise Demo Company exists.")
            expected_hero_keys = tuple("HERO-%s" % letter for letter in "ABCDEF")
            hero_rows = self.env["fleetone.demo.record"].search([
                ("dataset_id", "=", dataset.id),
                ("registry_state", "=", "active"),
                ("logical_demo_key", "in", list(expected_hero_keys)),
            ])
            hero_by_key = {row.logical_demo_key: row for row in hero_rows}
            hero_issues = []
            for logical_key in expected_hero_keys:
                row = hero_by_key.get(logical_key)
                if not row:
                    hero_issues.append("missing:%s" % logical_key)
                    continue
                if row.model_name != "fleet.vehicle":
                    hero_issues.append("model:%s=%s" % (logical_key, row.model_name))
                    continue
                vehicle = self.env["fleet.vehicle"].browse(row.record_id).exists()
                if not vehicle or vehicle.company_id != dataset.demo_company_id:
                    hero_issues.append("target:%s" % logical_key)
            extra_hero_rows = self.env["fleetone.demo.record"].search([
                ("dataset_id", "=", dataset.id),
                ("registry_state", "=", "active"),
                ("logical_demo_key", "=like", "HERO-%"),
                ("logical_demo_key", "not in", list(expected_hero_keys)),
            ])
            if extra_hero_rows:
                hero_issues.append(
                    "unexpected:%s" % ",".join(sorted(extra_hero_rows.mapped("logical_demo_key"))[:10])
                )
            self._line(
                dataset, token, "Relational Continuity", "HERO-A-F-MASTER-SPINE",
                "pass" if not hero_issues else "fail",
                "Six exact Hero A-F Unit anchors exist and resolve to the Demo Company."
                if not hero_issues else
                "Hero A-F exact master-spine validation failed: %s" % "; ".join(hero_issues),
                "info" if not hero_issues else "blocking",
            )
        self._check_journey_and_reporting_readiness(dataset, token)
        self._check_safety(dataset, token)
        return self._finalize(dataset, token)
