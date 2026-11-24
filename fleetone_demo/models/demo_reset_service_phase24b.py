# -*- coding: utf-8 -*-
"""Exact-registry Reset engine with fresh-preview confirmation."""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .demo_internal import internal_context


class FleetOneDemoResetService(models.AbstractModel):
    _name = "fleetone.demo.reset.service"
    _description = "FleetOne Demo Reset Service"

    @api.model
    def expected_confirmation(self, dataset, operation_type, fingerprint):
        dataset.ensure_one()
        if operation_type not in ("reset", "rebuild"):
            raise ValidationError(_("Unknown Demo destructive operation."))
        return "%s %s %s" % (
            operation_type.upper(),
            dataset.code,
            (fingerprint or "")[:12].upper(),
        )

    @api.model
    def assert_fresh_preview(self, dataset, operation_type, fingerprint):
        fresh = self.env["fleetone.demo.reset.preview.wizard"].build_preview(
            dataset, operation_type
        )
        if fresh.fingerprint != fingerprint:
            raise ValidationError(
                _("Reset/Rebuild Preview is stale. Generate a new preview before confirming.")
            )
        return fresh

    @api.model
    def reset_dataset(self, dataset, preview_fingerprint, typed_confirmation):
        dataset.ensure_one()
        safety = self.env["fleetone.demo.safety"]
        safety.require_destructive_authority(rebuild=False)
        # Scope first: ownership proof validates the Quick Foundation including
        # the Demo Company's Stock warehouse and must never run in an incidental
        # browser-company context.
        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        service.env["fleetone.demo.safety"].assert_demo_company_owned(dataset)
        if dataset.profile == "quick":
            service.env["fleetone.demo.quick.acceptance.contract"].assert_semantic_reset_ready(dataset)

        fresh = service.assert_fresh_preview(dataset, "reset", preview_fingerprint)
        expected = service.expected_confirmation(dataset, "reset", fresh.fingerprint)
        if (typed_confirmation or "").strip() != expected:
            raise ValidationError(_("Reset confirmation text does not match."))
        if fresh.blocked_count:
            raise ValidationError(_("Reset Preview contains blocked rows."))

        result = service._execute_reset(dataset, fresh, operation_type="reset")
        return result

    @api.model
    def _execute_reset(self, dataset, preview, operation_type):
        dataset.ensure_one()
        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        preview = preview.with_env(scope.env)
        operation_ctx = dict(
            internal_context(),
            _fleetone_demo_reset_internal=True,
            _fleetone_demo_operation_internal=True,
        )
        dataset.with_context(**operation_ctx).write({"state": "resetting"})

        adapters = service.env["fleetone.demo.reset.adapter.registry"]
        lines = preview.line_ids.sorted(lambda line: (-line.priority, line.id))
        for line in lines:
            row = line.registry_row_id
            if line.planned_action in ("reference_only", "already_reset", "preserve_owned_master"):
                continue
            if line.planned_action == "retain":
                row.with_context(_fleetone_demo_reset_internal=True).write({
                    "registry_state": "retained",
                    "reset_result": "retained",
                    "reset_note": "Retained by immutable owner contract.",
                })
                continue
            if line.blocking or line.planned_action in ("blocked", "missing_verify"):
                row.with_context(_fleetone_demo_reset_internal=True).write({
                    "registry_state": "reset_blocked",
                    "reset_result": "blocked",
                    "reset_note": line.note or "Reset blocked.",
                })
                continue
            adapters.execute_exact(row)

        adapters.finalize_deferred_cascade_rows(dataset)
        result = service.verify_reset(dataset)

        dataset.with_context(**operation_ctx).write({
            "state": "reset" if result["clean"] else "reset_partial",
            "last_reset_at": fields.Datetime.now(),
            "last_reset_by_id": self.env.user.id,
            "last_reset_result": "complete" if result["clean"] else "partial",
            "reset_revision": dataset.reset_revision + 1,
            "validation_status": "not_validated",
            "readiness_status": "not_run",
            "readiness_summary": (
                "Reset completed cleanly; reusable/reference-only anchors were preserved."
                if result["clean"]
                else "Reset completed partially; inspect retained/blocked ownership evidence."
            ),
        })
        return result

    @api.model
    def verify_reset(self, dataset):
        dataset.ensure_one()
        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        rows = service.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id)
        ])
        active_owned = rows.filtered(
            lambda row:
            row.registry_state == "active"
            and row.ownership_type in ("created_owned", "side_effect_owned")
            and (dataset.profile == "quick" or row.delete_strategy != "RESET_UNSUPPORTED")
        )
        # Non-Quick retained infrastructure (currently exact Demo-company owner
        # sequences) and preserved RESET_UNSUPPORTED master-spine rows are legal
        # reset anchors.  They are deliberately not treated as dirty payload.
        retained = rows.filtered(lambda row: row.registry_state == "retained")
        blocked = rows.filtered(lambda row: row.registry_state == "reset_blocked")
        preserved = rows.filtered(
            lambda row: dataset.profile != "quick"
            and row.registry_state == "active"
            and row.ownership_type in ("created_owned", "side_effect_owned")
            and row.delete_strategy == "RESET_UNSUPPORTED"
        )
        adapters = service.env["fleetone.demo.reset.adapter.registry"]
        preserved_missing = preserved.filtered(
            lambda row: not adapters.get_fixed_adapter(row.model_key)
            or not adapters._fleetone_demo_phase25_rebind_probe(row)
        )
        retained_invalid = retained.filtered(
            lambda row: dataset.profile == "quick"
            or row.ownership_type != "retained_immutable"
            or row.model_name != "ir.sequence"
            or not service.env["ir.sequence"].browse(row.record_id).exists()
        )
        deleted_refs = rows.filtered(
            lambda row:
            row.ownership_type == "reference_only"
            and row.registry_state != "active"
        )
        terminal_deleted = rows.filtered(
            lambda row:
            row.ownership_type in ("created_owned", "side_effect_owned")
            and row.registry_state in ("reset_deleted", "cascade_deleted")
        )
        terminal_still_present = terminal_deleted.filtered(
            lambda row: not adapters.get_fixed_adapter(row.model_key)
            or adapters._fleetone_demo_phase25_rebind_probe(row)
        )

        if dataset.profile == "quick":
            service.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)

        clean = (
            not active_owned and not blocked and not deleted_refs
            and not preserved_missing and not retained_invalid
            and not terminal_still_present
        )
        return {
            "clean": bool(clean),
            "active_owned": len(active_owned),
            "retained": len(retained),
            "preserved_master": len(preserved),
            "preserved_missing": len(preserved_missing),
            "retained_invalid": len(retained_invalid),
            "blocked": len(blocked),
            "reference_deleted": len(deleted_refs),
            "terminal_still_present": len(terminal_still_present),
        }
