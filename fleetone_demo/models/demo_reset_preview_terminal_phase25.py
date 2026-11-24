# -*- coding: utf-8 -*-
"""Phase24 Reset Preview plus Phase25 terminal-row semantics."""
import hashlib
import json

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneDemoResetPreviewWizard(models.TransientModel):
    _name = "fleetone.demo.reset.preview.wizard"
    _description = "FleetOne Demo Reset / Rebuild Preview"

    dataset_id = fields.Many2one("fleetone.demo.dataset", required=True, readonly=True)
    operation_type = fields.Selection(
        [("reset", "Reset"), ("rebuild", "Rebuild")],
        required=True,
        default="reset",
        readonly=True,
    )
    fingerprint = fields.Char(readonly=True, index=True)
    generated_at = fields.Datetime(readonly=True)
    line_ids = fields.One2many(
        "fleetone.demo.reset.preview.line", "wizard_id", readonly=True
    )
    owned_count = fields.Integer(readonly=True)
    side_effect_count = fields.Integer(readonly=True)
    reference_count = fields.Integer(readonly=True)
    retained_count = fields.Integer(readonly=True)
    blocked_count = fields.Integer(readonly=True)
    already_deleted_count = fields.Integer(readonly=True)
    warning_count = fields.Integer(readonly=True)

    @api.model
    def _fingerprint(self, dataset, operation_type, specs):
        stable = {
            "dataset_id": dataset.id,
            "dataset_code": dataset.code,
            "operation": operation_type,
            "reset_revision": dataset.reset_revision,
            "registry": specs,
        }
        return hashlib.sha256(
            json.dumps(stable, sort_keys=True, default=str).encode()
        ).hexdigest()

    @api.model
    def _assert_planned_action_contract(self, specs):
        """Fail closed before transient-row creation if any Preview producer drifts."""
        allowed = {
            "reference_only", "retain", "blocked", "missing_verify",
            "cascade_verify", "owner_reset_unlink", "owner_cancel_then_unlink",
            "exact_unlink", "already_reset", "preserve_owned_master",
        }
        invalid = sorted({spec.get("planned_action") for spec in specs} - allowed)
        if invalid:
            raise ValidationError(
                _("Reset/Rebuild Preview planned-action contract mismatch: %s")
                % ", ".join(invalid)
            )
        return True

    @api.model
    def build_preview(self, dataset, operation_type):
        dataset.ensure_one()
        if operation_type not in ("reset", "rebuild"):
            raise ValidationError(_("Unknown Demo destructive operation."))

        # Preview is part of the destructive acceptance path.  Rebind the
        # request to the exact Demo Company first and validate the whole Quick
        # registry/owner-role shape before inspecting individual rows.
        safety = self.env["fleetone.demo.safety"]
        safety.require_destructive_authority(rebuild=(operation_type == "rebuild"))
        # IMPORTANT: establish the Demo+control company context before the
        # ownership proof.  Quick ownership proof validates the reusable
        # Foundation and reads its Stock warehouse; doing that in the browser's
        # incidental company context triggers stock.warehouse multi-company rules.
        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
        scoped = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        scoped.env["fleetone.demo.safety"].assert_demo_company_owned(dataset)
        if dataset.profile == "quick":
            quick_contract = scoped.env["fleetone.demo.quick.acceptance.contract"]
            if operation_type == "rebuild":
                # Rebuild is valid both before Reset (55 active slots) and after
                # the explicit acceptance Reset (55 clean terminal slots).
                quick_contract.assert_rebuild_preview_shape(dataset)
            else:
                quick_contract.assert_registry_shape_and_roles(dataset)

        rows = scoped.env["fleetone.demo.record"].search(
            [("dataset_id", "=", dataset.id)],
            order="delete_priority desc,id desc",
        )
        adapter_registry = scoped.env["fleetone.demo.reset.adapter.registry"]
        specs = []
        counts = {
            "owned_count": 0,
            "side_effect_count": 0,
            "reference_count": 0,
            "retained_count": 0,
            "blocked_count": 0,
            "already_deleted_count": 0,
            "warning_count": 0,
        }

        for row in rows:
            spec = {
                "registry_row_id": row.id,
                "model_name": row.model_name,
                "logical_demo_key": row.logical_demo_key,
                "ownership_type": row.ownership_type,
                "delete_strategy": row.delete_strategy,
                "priority": row.delete_priority,
                "record_exists": False,
                "planned_action": "blocked",
                "warning": False,
                "blocking": False,
                "note": "",
            }

            if row.ownership_type == "created_owned":
                counts["owned_count"] += 1
            elif row.ownership_type == "side_effect_owned":
                counts["side_effect_count"] += 1
            elif row.ownership_type == "reference_only":
                counts["reference_count"] += 1

            # Shared reference safety is cross-Dataset, not merely local.  If a
            # different active Demo Dataset references this exact owned target,
            # deleting it would invalidate that Dataset's deterministic evidence.
            # The owner therefore remains authoritative but its reset is blocked
            # until no active foreign reference depends on the target.
            foreign_references = scoped.env["fleetone.demo.record"].sudo().search([
                ("dataset_id", "!=", dataset.id),
                ("model_name", "=", row.model_name),
                ("record_id", "=", row.record_id),
                ("registry_state", "=", "active"),
                ("ownership_type", "=", "reference_only"),
            ]) if row.ownership_type in ("created_owned", "side_effect_owned") else scoped.env["fleetone.demo.record"]

            if row.registry_state in _TERMINAL_RESET_STATES:
                spec.update(
                    planned_action="already_reset",
                    record_exists=False,
                    note="Registry row is already in a terminal reset state.",
                )
                counts["already_deleted_count"] += 1
            elif row.ownership_type == "reference_only":
                spec.update(
                    planned_action="reference_only",
                    record_exists=True,
                    note="Reference-only row is preserved and never deleted.",
                )
            elif (
                row.registry_state == "retained"
                or row.ownership_type == "retained_immutable"
                or row.delete_strategy == "IMMUTABLE_RETAINED"
            ):
                spec.update(
                    planned_action="retain",
                    record_exists=True,
                    warning=True,
                    note="Owner immutability requires retained evidence.",
                )
                counts["retained_count"] += 1
                counts["warning_count"] += 1
            elif row.registry_state == "reset_blocked":
                spec.update(
                    planned_action="blocked",
                    blocking=True,
                    note="Registry row is reset-blocked by its owner contract.",
                )
                counts["blocked_count"] += 1
            elif row.delete_strategy == "RESET_UNSUPPORTED":
                # Enterprise master-spine rows are intentionally non-destructive:
                # Driver/Unit owner contracts do not provide a legal reverse-to-Draft
                # delete workflow.  Preserve the exact registered target as an active
                # deterministic rebuild anchor, but only after proving the fixed literal
                # adapter still resolves that exact record.  Quick never uses this path.
                adapter = adapter_registry.get_fixed_adapter(row.model_key)
                bound_exists = bool(adapter) and adapter_registry._fleetone_demo_phase25_rebind_probe(row)
                if dataset.profile != "quick" and adapter and bound_exists:
                    spec.update(
                        planned_action="preserve_owned_master",
                        record_exists=True,
                        warning=True,
                        blocking=False,
                        note="Exact Enterprise master-spine target is preserved as a deterministic rebuild anchor; owner lifecycle forbids destructive reset.",
                    )
                    counts["warning_count"] += 1
                else:
                    spec.update(
                        planned_action="blocked",
                        record_exists=bool(bound_exists),
                        blocking=True,
                        note="Registry row is reset-blocked by its owner contract or its exact fixed target is missing.",
                    )
                    counts["blocked_count"] += 1
            elif foreign_references:
                dependent_codes = ", ".join(sorted(set(foreign_references.mapped("dataset_id.code"))))
                spec.update(
                    planned_action="blocked",
                    record_exists=True,
                    blocking=True,
                    note=(
                        "Owned target is referenced by another active Demo Dataset"
                        + (": " + dependent_codes if dependent_codes else ".")
                    ),
                )
                counts["blocked_count"] += 1
            else:
                adapter = adapter_registry.get_fixed_adapter(row.model_key)
                if not adapter:
                    spec.update(
                        planned_action="blocked",
                        blocking=True,
                        note="No fixed reset adapter exists for this exact model key.",
                    )
                    counts["blocked_count"] += 1
                else:
                    # Phase25 exact-binding probe: an active ownership slot may not
                    # silently become "already reset" merely because its target is missing.
                    bound_exists = adapter_registry._fleetone_demo_phase25_rebind_probe(row)
                    if not bound_exists:
                        spec.update(
                            planned_action="missing_verify",
                            record_exists=False,
                            blocking=True,
                            note="Active ownership target is unexpectedly missing.",
                        )
                        counts["blocked_count"] += 1
                    else:
                        try:
                            preview = adapter_registry.preview_exact(row, adapter)
                        except (ValidationError, AccessError) as exc:
                            # Accumulate semantic blockers across all rows instead
                            # of failing on the first owner constraint.
                            spec.update(
                                planned_action="blocked",
                                record_exists=True,
                                blocking=True,
                                note=str(exc),
                            )
                            counts["blocked_count"] += 1
                        else:
                            if preview.get("planned_action") == "already_reset":
                                spec.update(
                                    planned_action="missing_verify",
                                    record_exists=False,
                                    blocking=True,
                                    note="Active ownership target is unexpectedly missing.",
                                )
                                counts["blocked_count"] += 1
                            else:
                                spec.update(
                                    planned_action=preview.get("planned_action") or "blocked",
                                    record_exists=bool(preview.get("record_exists")),
                                    warning=bool(preview.get("warning")),
                                    blocking=bool(preview.get("blocking")),
                                    note=preview.get("note") or "",
                                )
                                if spec["blocking"]:
                                    counts["blocked_count"] += 1
                                if spec["warning"]:
                                    counts["warning_count"] += 1
            specs.append(spec)

        self._assert_planned_action_contract(specs)
        registry_by_id = {row.id: row for row in rows}
        fp_rows = [
            {
                "id": s["registry_row_id"],
                "logical_key": s["logical_demo_key"],
                # Fingerprint the lifecycle/rebind baseline as well as the
                # planned action.  A stale terminal revision must never be
                # reusable for a later Rebuild confirmation.
                "registry_state": registry_by_id[s["registry_row_id"]].registry_state,
                "binding_revision": registry_by_id[s["registry_row_id"]].binding_revision,
                "planned_action": s["planned_action"],
                "record_exists": s["record_exists"],
                "blocking": s["blocking"],
                "priority": s["priority"],
            }
            for s in specs
        ]
        fingerprint = self._fingerprint(dataset, operation_type, fp_rows)
        wizard = scoped.create(
            {
                "dataset_id": dataset.id,
                "operation_type": operation_type,
                "fingerprint": fingerprint,
                "generated_at": fields.Datetime.now(),
                **counts,
            }
        )
        Line = scoped.env["fleetone.demo.reset.preview.line"]
        Line.create([{**s, "wizard_id": wizard.id} for s in specs])
        return wizard

    def action_refresh_preview(self):
        self.ensure_one()
        scope_service = self.env["fleetone.demo.company.scope"]
        scope = scope_service.activate_for_dataset(self.dataset_id)
        dataset = self.dataset_id.with_env(scope.env)
        fresh = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(
            dataset, self.operation_type
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Reset / Rebuild Preview"),
            "res_model": "fleetone.demo.reset.preview.wizard",
            "res_id": fresh.id,
            "view_mode": "form",
            "target": "new",
            "context": scope_service.action_context_for_dataset(dataset),
        }

    def action_continue_to_confirmation(self):
        """Continue from preview to a freshly materialized confirmation wizard.

        The fresh preview and confirmation record are created server-side in the
        exact Dataset company scope.  The returned action carries that same
        context so the next web RPC cannot fall back to the browser's incidental
        company selection while reading Foundation/Stock evidence.
        """
        self.ensure_one()
        self.env["fleetone.demo.safety"].require_destructive_authority(
            rebuild=(self.operation_type == "rebuild")
        )
        if self.blocked_count:
            raise ValidationError(_("Cannot continue while Reset/Rebuild Preview is blocked."))

        scope_service = self.env["fleetone.demo.company.scope"]
        scope = scope_service.activate_for_dataset(self.dataset_id)
        dataset = self.dataset_id.with_env(scope.env)
        operation = self.operation_type
        fresh = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(
            dataset, operation
        )
        if fresh.blocked_count:
            raise ValidationError(_("Cannot continue while the fresh Reset/Rebuild Preview is blocked."))
        confirmation = scope.env["fleetone.demo.reset.rebuild.wizard"].create({
            "dataset_id": dataset.id,
            "operation_type": operation,
            "preview_id": fresh.id,
        })
        action_context = scope_service.action_context_for_dataset(
            dataset,
            {
                "default_dataset_id": dataset.id,
                "default_operation_type": operation,
                "default_preview_id": fresh.id,
            },
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Confirm FleetOne Demo %s") % operation.title(),
            "res_model": "fleetone.demo.reset.rebuild.wizard",
            "res_id": confirmation.id,
            "view_mode": "form",
            "target": "new",
            "context": action_context,
        }


class FleetOneDemoResetPreviewLine(models.TransientModel):
    _name = "fleetone.demo.reset.preview.line"
    _description = "FleetOne Demo Reset Preview Line"
    _order = "priority desc,id"

    wizard_id = fields.Many2one(
        "fleetone.demo.reset.preview.wizard", required=True, ondelete="cascade"
    )
    registry_row_id = fields.Many2one("fleetone.demo.record", required=True, readonly=True)
    model_name = fields.Char(readonly=True)
    logical_demo_key = fields.Char(readonly=True)
    ownership_type = fields.Char(readonly=True)
    delete_strategy = fields.Char(readonly=True)
    priority = fields.Integer(readonly=True)
    record_exists = fields.Boolean(readonly=True)
    planned_action = fields.Selection([
        ("reference_only", "Reference Only — Preserve"),
        ("retain", "Retain Immutable"),
        ("blocked", "Blocked"),
        ("missing_verify", "Missing — Verify / Block"),
        ("cascade_verify", "Verify Parent Cascade"),
        ("owner_reset_unlink", "Owner Reset then Unlink"),
        ("owner_cancel_then_unlink", "Owner Cancel then Unlink"),
        ("exact_unlink", "Exact Unlink"),
        ("preserve_owned_master", "Preserve Enterprise Master — Rebuild Anchor"),
    ], required=True, readonly=True)
    warning = fields.Boolean(readonly=True)
    blocking = fields.Boolean(readonly=True)
    note = fields.Text(readonly=True)


class FleetOneDemoResetPreviewLinePhase25(models.TransientModel):
    _inherit = "fleetone.demo.reset.preview.line"

    planned_action = fields.Selection(
        selection_add=[("already_reset", "Already Reset — No Action")],
        ondelete={"already_reset": "cascade"},
    )


_TERMINAL_RESET_STATES = {"reset_deleted", "cascade_deleted"}
