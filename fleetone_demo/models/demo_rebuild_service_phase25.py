# -*- coding: utf-8 -*-
"""Phase25 executable deterministic Rebuild service."""
from odoo import api, models, _
from odoo.exceptions import ValidationError


class FleetOneDemoRebuildService(models.AbstractModel):
    _name = "fleetone.demo.rebuild.service"
    _description = "FleetOne Demo Rebuild Service"

    @api.model
    def rebuild_dataset(self, dataset, preview_fingerprint, typed_confirmation):
        dataset.ensure_one()
        safety = self.env["fleetone.demo.safety"]
        safety.require_destructive_authority(rebuild=True)
        # Scope first for the same reason as Reset Preview/Reset: the ownership
        # proof traverses reusable Foundation anchors including stock.warehouse.
        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        service.env["fleetone.demo.safety"].assert_demo_company_owned(dataset)
        service.env["fleetone.demo.compatibility.service"].assert_compatible(dataset)

        quick_contract = service.env["fleetone.demo.quick.acceptance.contract"] if dataset.profile == "quick" else False
        rebuild_mode = quick_contract.assert_rebuild_source_ready(dataset) if quick_contract else "active_payload"
        before_revisions = (
            quick_contract.capture_binding_revisions(dataset, rebuild_mode)
            if quick_contract
            else {}
        )

        reset_service = service.env["fleetone.demo.reset.service"]
        fresh = reset_service.assert_fresh_preview(
            dataset, "rebuild", preview_fingerprint
        )
        expected = reset_service.expected_confirmation(
            dataset, "rebuild", fresh.fingerprint
        )
        if (typed_confirmation or "").strip() != expected:
            raise ValidationError(_("Rebuild confirmation text does not match."))
        if fresh.blocked_count:
            raise ValidationError(_("Rebuild Preview contains blocked rows."))
        if fresh.retained_count and not self._retained_rebuild_is_proven_safe(dataset):
            raise ValidationError(_(
                "Rebuild is blocked because retained immutable evidence would make "
                "same-Dataset deterministic regeneration unsafe."
            ))

        # This is the single Rebuild outer rollback boundary. Generation still
        # retains the frozen Phase7 single DOMAIN_PAYLOAD savepoint internally.
        with self.env.cr.savepoint():
            if quick_contract and rebuild_mode == "clean_reset":
                # The explicit acceptance Reset already completed.  Do not run a
                # second destructive pass or advance reset_revision again; prove
                # that the terminal ownership evidence is still clean, then
                # continue with deterministic rebind/generation.
                reset_result = reset_service.verify_reset(dataset)
            else:
                reset_result = reset_service._execute_reset(
                    dataset, fresh, operation_type="rebuild"
                )
            if not reset_result.get("clean"):
                raise ValidationError(_("Rebuild Reset verification is not clean."))
            dataset.action_generate()
            dataset.invalidate_recordset()
            # Generation establishes the same Demo Company scope; rebind again
            # explicitly before checking deterministic registry rebind evidence.
            post_scope = service.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
            dataset = dataset.with_env(post_scope.env)
            service = service.with_env(post_scope.env)
            if quick_contract:
                quick_contract = service.env["fleetone.demo.quick.acceptance.contract"]
                quick_contract.assert_rebuild_rebound(dataset, before_revisions)
                quick_contract.assert_semantic_reset_ready(dataset)
            dataset.action_validate_dataset()
            dataset.invalidate_recordset()
            if dataset.state != "ready" or dataset.validation_status != "pass":
                raise ValidationError(
                    _("Rebuild did not return Dataset to exact Ready/PASS state.")
                )

        return {
            "ok": True,
            "dataset_id": dataset.id,
            "state": dataset.state,
            "validation_status": dataset.validation_status,
            "reset": reset_result,
        }

    @api.model
    def _retained_rebuild_is_proven_safe(self, dataset):
        # Quick remains strict zero-retained. Enterprise retained rows are safe
        # only when every one is the exact Demo-company owner sequence created by
        # the bounded producer. Master-spine rows stay active and are adopted by
        # the same shared Journey Engine; no broad identity adoption is allowed.
        dataset.ensure_one()
        if dataset.profile == "quick":
            return False
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("registry_state", "=", "retained"),
        ])
        for row in rows:
            if row.ownership_type != "retained_immutable" or row.model_name != "ir.sequence":
                return False
            if not self.env["ir.sequence"].browse(row.record_id).exists():
                return False
        return True
