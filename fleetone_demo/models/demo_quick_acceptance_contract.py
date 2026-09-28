

# -*- coding: utf-8 -*-
"""Complete Quick acceptance-path contract.

This service closes the runtime surface between a successful Generate Quick and
Reset/Rebuild.  It validates the exact ownership shape, owner-role authority,
fixed reset adapters, current exact targets and non-mutating reset semantics as
one contract instead of waiting for one ORM failure at a time.

19.0.1.0.20 also makes the ownership *distribution* authoritative.  A Purchase
Order Line is an owner-tree side effect of the registered Purchase Order and is
therefore ``side_effect_owned / CASCADE_RESETTABLE``.  The contract below is the
single Quick acceptance source for count + ownership + delete strategy, so those
three facts cannot silently drift apart again.

19.0.1.0.21 closes the *post-Reset → Rebuild* handoff.  Rebuild is valid from
either the generated/Ready shape (54 active owned slots) or the clean Reset shape
(54 terminal slots: created roots ``reset_deleted`` and owner side effects
``cascade_deleted``).  This keeps the published acceptance sequence
Validate → Reset Preview → Reset → Rebuild executable without inventing a new
logical-key set or falling back to mutable production sequences.
"""
from collections import Counter

from odoo import api, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneDemoQuickAcceptanceContract(models.AbstractModel):
    _name = "fleetone.demo.quick.acceptance.contract"
    _description = "FleetOne Demo Quick Acceptance Contract"

    # Exact active owned/side-effect registry shape produced by the frozen Quick
    # Master Supplement + Phase25E4 transaction generator. Foundation anchors
    # are reference-only and are validated separately by Foundation binding.
    #
    # Keep one literal map for all acceptance semantics.  Validators derive the
    # legacy count projection from this map; they do not maintain a second list
    # of side-effect model keys.
    EXPECTED_ACTIVE_OWNED_CONTRACT = {
        "quick.stock.location": {"count": 2, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.product": {"count": 6, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.part": {"count": 6, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.fuel.type": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.fluid.type": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.tire.manufacturer": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.tire.definition": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.tire.location": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.pm.repair.code": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.tickler.category": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.tool.category": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.vendor": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "standard.purchase.order": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "OWNER_ACTION_THEN_RESETTABLE"},
        "standard.purchase.order.line": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.inventory.master": {"count": 6, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.fuel.ticket": {"count": 2, "ownership_type": "created_owned", "delete_strategy": "OWNER_ACTION_THEN_RESETTABLE"},
        "quick.fluid.ticket": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "OWNER_ACTION_THEN_RESETTABLE"},
        "quick.inventory.transfer": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "OWNER_ACTION_THEN_RESETTABLE"},
        "quick.supplies.tx": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "OWNER_ACTION_THEN_RESETTABLE"},
        "quick.tire": {"count": 4, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.pm.schedule": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "OWNER_ACTION_THEN_RESETTABLE"},
        "quick.workshop.site": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},
        "quick.tickler": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.tickler.event.created": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.tool.inventory": {"count": 2, "ownership_type": "created_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.tool.event.created": {"count": 2, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.tool.assignment": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.tool.assignment.event.created": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.assignment": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.assignment.history.created": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.trip": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "CASCADE_RESETTABLE"},
        "quick.trip.event.created": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"},
    }
    EXPECTED_ACTIVE_OWNED_COUNTS = {
        key: spec["count"] for key, spec in EXPECTED_ACTIVE_OWNED_CONTRACT.items()
    }
    EXPECTED_ACTIVE_OWNED_TOTAL = sum(EXPECTED_ACTIVE_OWNED_COUNTS.values())
    EXPECTED_ACTIVE_CREATED_TOTAL = sum(
        spec["count"] for spec in EXPECTED_ACTIVE_OWNED_CONTRACT.values()
        if spec["ownership_type"] == "created_owned"
    )
    EXPECTED_ACTIVE_SIDE_EFFECT_TOTAL = sum(
        spec["count"] for spec in EXPECTED_ACTIVE_OWNED_CONTRACT.values()
        if spec["ownership_type"] == "side_effect_owned"
    )
    EXPECTED_FOUNDATION_REFERENCE_TOTAL = 20

    # Full Quick protected-child deletion family.  All six relations must stay
    # exact parent cascades.  Five families rely only on database cascade.
    # Tickler is the deliberate outlier: its owner explicitly ORM-unlinks the
    # baseline Event first, so the narrow manager Event-unlink ACL is also a
    # source/runtime requirement.
    PROTECTED_CHILD_RELATIONS = (
        ("purchase.order.line", "order_id", "purchase.order"),
        ("fleetone.tickler.event", "tickler_id", "fleetone.vehicle.tickler"),
        ("fleetone.tool.event", "tool_id", "fleetone.tool.inventory"),
        ("fleetone.tool.assignment.event", "assignment_id", "fleetone.tool.assignment"),
        ("fleetone.assignment.history", "assignment_id", "fleetone.assignment"),
        ("fleetone.trip.event", "trip_id", "fleetone.trip"),
    )
    TICKLER_EVENT_DELETE_ACL_XMLID = "fleetone_tickler.access_tickler_event_manager"
    TICKLER_MANAGER_GROUP_XMLID = "fleetone_tickler.group_fleetone_tickler_manager"

    @api.model
    def _active_owned_rows(self, dataset):
        return self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("registry_state", "=", "active"),
            ("ownership_type", "in", ("created_owned", "side_effect_owned")),
        ])

    @api.model
    def _owned_rows(self, dataset):
        """Return all stable Quick owned slots regardless of reset state."""
        return self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("ownership_type", "in", ("created_owned", "side_effect_owned")),
        ])

    @api.model
    def other_active_quick_dataset_issues(self, dataset):
        """Reject cross-Dataset competition for the reusable deterministic slot."""
        other_rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "!=", dataset.id),
            ("dataset_id.profile", "=", "quick"),
            ("registry_state", "=", "active"),
            ("ownership_type", "in", ("created_owned", "side_effect_owned")),
        ])
        if not other_rows:
            return []
        other_datasets = sorted(set(other_rows.mapped("dataset_id.code")))
        return ["other_active_quick_dataset:%s" % ",".join(other_datasets[:10])]

    @api.model
    def protected_child_source_issues(self):
        """Validate the entire six-family parent/cascade source contract."""
        issues = []
        for child_model, field_name, parent_model in self.PROTECTED_CHILD_RELATIONS:
            if child_model not in self.env:
                issues.append("protected_child_model:%s" % child_model)
                continue
            field = self.env[child_model]._fields.get(field_name)
            if not field:
                issues.append("protected_child_field:%s.%s" % (child_model, field_name))
                continue
            if getattr(field, "comodel_name", None) != parent_model:
                issues.append(
                    "protected_child_relation:%s.%s:expected=%s:actual=%s"
                    % (child_model, field_name, parent_model, getattr(field, "comodel_name", None))
                )
            if getattr(field, "ondelete", None) != "cascade":
                issues.append(
                    "protected_child_ondelete:%s.%s:expected=cascade:actual=%s"
                    % (child_model, field_name, getattr(field, "ondelete", None))
                )

        acl = self.env.ref(self.TICKLER_EVENT_DELETE_ACL_XMLID, raise_if_not_found=False)
        manager = self.env.ref(self.TICKLER_MANAGER_GROUP_XMLID, raise_if_not_found=False)
        if not acl:
            issues.append("tickler_event_delete_acl:missing")
        else:
            if acl.model_id.model != "fleetone.tickler.event":
                issues.append("tickler_event_delete_acl:model")
            if not manager or acl.group_id != manager:
                issues.append("tickler_event_delete_acl:manager_group")
            if not acl.perm_read or not acl.perm_unlink:
                issues.append("tickler_event_delete_acl:read_unlink")
            if acl.perm_write or acl.perm_create:
                issues.append("tickler_event_delete_acl:not_narrow")
        return issues

    @api.model
    def reset_root_source_capability_issues(self):
        """Verify every Quick created root has some installed unlink ACL grant.

        This is source/registry metadata, not current-actor readiness.  It is safe
        for Source Compatibility because the result is invariant to web company
        selection and user group possession.  Read-only ``sudo`` is limited to
        Odoo security metadata; no business record is read, mutated, or unlinked.
        """
        issues = []
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        roots = []
        for model_key, spec in self.EXPECTED_ACTIVE_OWNED_CONTRACT.items():
            if spec["ownership_type"] != "created_owned":
                continue
            adapter = adapters.get_fixed_adapter(model_key)
            if not adapter:
                issues.append("reset_root_adapter:%s" % model_key)
                continue
            roots.append((model_key, adapter["model_name"]))

        model_names = sorted(set(model_name for _, model_name in roots))
        ir_models = self.env["ir.model"].sudo().search([("model", "in", model_names)])
        model_by_name = {row.model: row for row in ir_models}
        model_ids = ir_models.ids
        unlink_acls = self.env["ir.model.access"].sudo().search([
            ("model_id", "in", model_ids),
            ("perm_unlink", "=", True),
        ]) if model_ids else self.env["ir.model.access"]
        unlink_models = set(unlink_acls.mapped("model_id.model"))
        for model_key, model_name in roots:
            if model_name not in model_by_name:
                issues.append("reset_root_model:%s:%s" % (model_key, model_name))
            elif model_name not in unlink_models:
                issues.append("reset_root_no_unlink_acl:%s:%s" % (model_key, model_name))
        return list(dict.fromkeys(issues))

    @api.model
    def foundation_reference_shape_issues(self, dataset):
        """Require the exact reusable Foundation reference binding for Quick."""
        dataset.ensure_one()
        if not dataset.foundation_id:
            return ["foundation_reference:no_foundation"]
        expected = {
            "FOUNDATION/" + row.logical_anchor_key
            for row in dataset.foundation_id.record_ids
        }
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("ownership_type", "=", "reference_only"),
            ("registry_state", "=", "active"),
        ])
        actual = set(rows.mapped("logical_demo_key"))
        issues = []
        if len(expected) != self.EXPECTED_FOUNDATION_REFERENCE_TOTAL:
            issues.append(
                "foundation_reference_contract:expected=%s:actual=%s"
                % (self.EXPECTED_FOUNDATION_REFERENCE_TOTAL, len(expected))
            )
        if len(rows) != self.EXPECTED_FOUNDATION_REFERENCE_TOTAL:
            issues.append(
                "foundation_reference_total:expected=%s:actual=%s"
                % (self.EXPECTED_FOUNDATION_REFERENCE_TOTAL, len(rows))
            )
        for key in sorted(expected - actual):
            issues.append("foundation_reference_missing:%s" % key)
        for key in sorted(actual - expected):
            issues.append("foundation_reference_unexpected:%s" % key)
        return issues

    @api.model
    def reset_unlink_access_issues(self, dataset):
        """Collect current-user unlink ACL/rule gaps for the whole Quick Reset.

        Direct-created roots are checked one-by-one through fixed literal reset
        adapters.  Side-effect children are database-cascade-only and do not
        need child unlink authority, except Tickler Event because Tickler's
        canonical owner explicitly ORM-unlinks that child before deleting the
        parent.
        """
        dataset.ensure_one()
        if dataset.profile != "quick":
            return []
        issues = []
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        roots = self._active_owned_rows(dataset).filtered(
            lambda row: row.ownership_type == "created_owned"
        )
        for row in roots.sorted(lambda rec: (-rec.delete_priority, rec.id)):
            try:
                adapters.check_exact_unlink_access(row)
            except (AccessError, ValidationError) as exc:
                issues.append("unlink_access:%s:%s" % (row.logical_demo_key, exc))

        tickler_events = self._active_owned_rows(dataset).filtered(
            lambda row: row.model_key == "quick.tickler.event.created"
        )
        for row in tickler_events:
            try:
                adapters.check_exact_unlink_access(row)
            except (AccessError, ValidationError) as exc:
                issues.append("unlink_access:%s:%s" % (row.logical_demo_key, exc))
        return issues

    @api.model
    def owner_role_issues(self):
        """Return every missing source-owner role; never stop at the first role."""
        if self.env.is_superuser():
            return []
        generator = self.env["fleetone.demo.quick.transaction.generator"]
        return [
            "missing_owner_role:%s" % role
            for role in generator.REQUIRED_ROLES
            if not self.env.user.has_group(role)
        ]

    @api.model
    def runtime_reset_authority_issues(self, dataset):
        """Collect current-operator reset authority under Dataset company scope.

        This is intentionally *not* a Source Compatibility concern.  It combines
        the caller's source-owner role possession with exact current-record unlink
        ACL/rule checks and is consumed only by runtime acceptance paths such as
        Validate / Reset Preview / Reset / Rebuild.
        """
        dataset.ensure_one()
        issues = []
        issues.extend(self.owner_role_issues())
        issues.extend(self.reset_unlink_access_issues(dataset))
        return list(dict.fromkeys(issues))

    @api.model
    def generation_guard_issues(self, dataset):
        """Return all reasons a direct Quick Generate would violate clean-slate rules.

        Quick intentionally shares one reusable Foundation/Demo Company.  Therefore
        two active Quick payloads cannot coexist safely: their deterministic business
        identities (for example DEMO-DIESEL) are company-unique.  Fail before the
        payload savepoint instead of waiting for a SQL uniqueness error.
        """
        dataset.ensure_one()
        if dataset.profile != "quick":
            return []
        issues = []
        current = self._active_owned_rows(dataset)
        if current:
            issues.append("current_dataset_active_payload:%s" % len(current))

        issues.extend(self.other_active_quick_dataset_issues(dataset))
        return issues

    @api.model
    def assert_generation_clean_slate(self, dataset):
        issues = self.generation_guard_issues(dataset)
        if issues:
            raise ValidationError(
                _(
                    "Generate Quick requires a clean resettable payload slot. "
                    "Do not Generate over an existing Quick dataset. Use Validate, "
                    "Reset/Rebuild, or reset the other active Quick dataset first.\n- %s"
                ) % "\n- ".join(issues)
            )
        return True

    @api.model
    def _contract_shape_issues(self, rows):
        """Validate count + ownership + delete strategy for an exact slot set."""
        actual = Counter(rows.mapped("model_key"))
        expected = Counter(self.EXPECTED_ACTIVE_OWNED_COUNTS)
        issues = []

        for key in sorted(set(expected) | set(actual)):
            if actual.get(key, 0) != expected.get(key, 0):
                issues.append(
                    "registry_count:%s:expected=%s:actual=%s"
                    % (key, expected.get(key, 0), actual.get(key, 0))
                )
        if len(rows) != self.EXPECTED_ACTIVE_OWNED_TOTAL:
            issues.append(
                "registry_total:expected=%s:actual=%s"
                % (self.EXPECTED_ACTIVE_OWNED_TOTAL, len(rows))
            )

        actual_created = len(rows.filtered(lambda r: r.ownership_type == "created_owned"))
        actual_side_effect = len(rows.filtered(lambda r: r.ownership_type == "side_effect_owned"))
        if actual_created != self.EXPECTED_ACTIVE_CREATED_TOTAL:
            issues.append(
                "created_total:expected=%s:actual=%s"
                % (self.EXPECTED_ACTIVE_CREATED_TOTAL, actual_created)
            )
        if actual_side_effect != self.EXPECTED_ACTIVE_SIDE_EFFECT_TOTAL:
            issues.append(
                "side_effect_total:expected=%s:actual=%s"
                % (self.EXPECTED_ACTIVE_SIDE_EFFECT_TOTAL, actual_side_effect)
            )

        for row in rows:
            spec = self.EXPECTED_ACTIVE_OWNED_CONTRACT.get(row.model_key)
            if not spec:
                issues.append("unexpected_model_key:%s" % row.logical_demo_key)
                continue
            if row.ownership_type != spec["ownership_type"]:
                issues.append(
                    "ownership_type:%s:expected=%s:actual=%s"
                    % (row.logical_demo_key, spec["ownership_type"], row.ownership_type)
                )
            if row.delete_strategy != spec["delete_strategy"]:
                issues.append(
                    "delete_strategy:%s:expected=%s:actual=%s"
                    % (row.logical_demo_key, spec["delete_strategy"], row.delete_strategy)
                )
            if row.ownership_type == "side_effect_owned" and (
                not row.parent_logical_key
                or not row.provenance_model_key
                or not row.provenance_record_id
            ):
                issues.append("side_effect_provenance:%s" % row.logical_demo_key)
        return issues

    @api.model
    def registry_shape_issues(self, dataset):
        dataset.ensure_one()
        if dataset.profile != "quick":
            return ["profile_not_quick"]
        issues = self._contract_shape_issues(self._active_owned_rows(dataset))
        issues.extend(self.foundation_reference_shape_issues(dataset))
        return issues

    @api.model
    def clean_reset_shape_issues(self, dataset):
        """Validate the exact terminal Quick shape produced by a clean Reset.

        This is intentionally different from ``registry_shape_issues``: after
        Reset there must be *zero* active owned rows, but the same 54 logical
        slots remain as audit evidence and are the only legal rebind baseline.
        """
        dataset.ensure_one()
        if dataset.profile != "quick":
            return ["profile_not_quick"]
        issues = []
        # v30 clean-reset must preserve the exact reusable Foundation binding too;
        # Rebuild may not accept missing or unexpected reference-only rows.
        issues.extend(self.foundation_reference_shape_issues(dataset))
        rows = self._owned_rows(dataset)
        issues.extend(self._contract_shape_issues(rows))
        if dataset.state != "reset":
            issues.append("dataset_state:expected=reset:actual=%s" % dataset.state)

        active = rows.filtered(lambda row: row.registry_state == "active")
        if active:
            issues.append("post_reset_active_owned:%s" % len(active))

        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in rows:
            spec = self.EXPECTED_ACTIVE_OWNED_CONTRACT.get(row.model_key)
            if not spec:
                continue
            expected_state = (
                "cascade_deleted"
                if spec["ownership_type"] == "side_effect_owned"
                else "reset_deleted"
            )
            if row.registry_state != expected_state:
                issues.append(
                    "terminal_state:%s:expected=%s:actual=%s"
                    % (row.logical_demo_key, expected_state, row.registry_state)
                )
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter:
                issues.append("missing_adapter:%s" % row.logical_demo_key)
                continue
            if adapter.get("model_name") != row.model_name:
                issues.append("adapter_model:%s" % row.logical_demo_key)
                continue
            if adapters._fleetone_demo_phase25_rebind_probe(row):
                issues.append("terminal_target_still_exists:%s" % row.logical_demo_key)

        all_rows = self.env["fleetone.demo.record"].search([("dataset_id", "=", dataset.id)])
        if all_rows.filtered(lambda r: r.registry_state == "retained" or r.ownership_type == "retained_immutable"):
            issues.append("retained_immutable_rows_present")
        if all_rows.filtered(lambda r: r.registry_state == "reset_blocked"):
            issues.append("reset_blocked_rows_present")
        if all_rows.filtered(lambda r: r.ownership_type == "reference_only" and r.registry_state != "active"):
            issues.append("reference_only_registry_drift")

        try:
            self.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)
        except (ValidationError, AccessError) as exc:
            issues.append("foundation:%s" % exc)
        return issues

    @api.model
    def rebuild_preview_shape_issues(self, dataset):
        """Accept exactly one of the two legal Rebuild starting shapes."""
        dataset.ensure_one()
        active = self._active_owned_rows(dataset)
        if active:
            mode = "active_payload"
            issues = self.owner_role_issues() + self.registry_shape_issues(dataset)
        else:
            mode = "clean_reset"
            issues = self.owner_role_issues() + self.clean_reset_shape_issues(dataset)
        issues.extend(self.other_active_quick_dataset_issues(dataset))
        return mode, issues

    @api.model
    def assert_rebuild_preview_shape(self, dataset):
        mode, issues = self.rebuild_preview_shape_issues(dataset)
        if issues:
            raise ValidationError(
                _("Quick Rebuild start-shape contract is not ready:\n- %s")
                % "\n- ".join(issues)
            )
        return mode

    @api.model
    def semantic_reset_issues(self, dataset):
        """Collect the complete non-mutating reset contract for every Quick row."""
        dataset.ensure_one()
        issues = []
        issues.extend(self.runtime_reset_authority_issues(dataset))
        issues.extend(self.registry_shape_issues(dataset))
        issues.extend(self.protected_child_source_issues())

        try:
            self.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)
        except (ValidationError, AccessError) as exc:
            issues.append("foundation:%s" % exc)

        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
        ])
        if rows.filtered(lambda r: r.registry_state == "retained" or r.ownership_type == "retained_immutable"):
            issues.append("retained_immutable_rows_present")
        if rows.filtered(lambda r: r.registry_state == "reset_blocked"):
            issues.append("reset_blocked_rows_present")

        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in self._active_owned_rows(dataset).sorted(
            lambda rec: (-rec.delete_priority, rec.id)
        ):
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter:
                issues.append("missing_adapter:%s" % row.logical_demo_key)
                continue
            if adapter.get("model_name") != row.model_name:
                issues.append("adapter_model:%s" % row.logical_demo_key)
                continue
            if not adapters._fleetone_demo_phase25_rebind_probe(row):
                issues.append("missing_target:%s" % row.logical_demo_key)
                continue
            try:
                preview = adapters.preview_exact(row, adapter)
            except (ValidationError, AccessError) as exc:
                issues.append("semantic:%s:%s" % (row.logical_demo_key, exc))
                continue
            if preview.get("blocking") or preview.get("planned_action") in {
                "blocked", "missing_verify", "already_reset"
            }:
                issues.append(
                    "semantic:%s:%s"
                    % (row.logical_demo_key, preview.get("note") or preview.get("planned_action"))
                )
        return issues

    @api.model
    def assert_registry_shape_and_roles(self, dataset):
        issues = self.owner_role_issues() + self.registry_shape_issues(dataset)
        if issues:
            raise ValidationError(
                _("Quick acceptance contract is not reset-ready:\n- %s")
                % "\n- ".join(issues)
            )
        return True

    @api.model
    def assert_semantic_reset_ready(self, dataset):
        issues = self.semantic_reset_issues(dataset)
        if issues:
            raise ValidationError(
                _("Quick reset semantic preflight found contract drift:\n- %s")
                % "\n- ".join(issues)
            )
        return True

    @api.model
    def assert_rebuild_source_ready(self, dataset):
        """Run the complete semantic contract for the selected Rebuild start mode."""
        mode = self.assert_rebuild_preview_shape(dataset)
        if mode == "active_payload":
            issues = self.semantic_reset_issues(dataset)
        else:
            # Terminal target absence, reference preservation and Foundation
            # binding are already part of the clean-reset shape contract.
            issues = self.clean_reset_shape_issues(dataset)
        issues.extend(self.other_active_quick_dataset_issues(dataset))
        if issues:
            raise ValidationError(
                _("Quick Rebuild source contract drifted:\n- %s")
                % "\n- ".join(issues)
            )
        return mode

    @api.model
    def capture_binding_revisions(self, dataset, rebuild_mode=None):
        mode = rebuild_mode or self.assert_rebuild_preview_shape(dataset)
        if mode == "active_payload":
            self.assert_registry_shape_and_roles(dataset)
            rows = self._active_owned_rows(dataset)
        elif mode == "clean_reset":
            issues = self.owner_role_issues() + self.clean_reset_shape_issues(dataset)
            if issues:
                raise ValidationError(
                    _("Quick clean-Reset binding baseline is not rebuild-ready:\n- %s")
                    % "\n- ".join(issues)
                )
            rows = self._owned_rows(dataset)
        else:
            raise ValidationError(_("Unknown Quick Rebuild start mode: %s") % mode)
        return {row.logical_demo_key: row.binding_revision for row in rows}

    @api.model
    def assert_rebuild_rebound(self, dataset, before_revisions):
        self.assert_registry_shape_and_roles(dataset)
        rows = self._active_owned_rows(dataset)
        actual_keys = set(rows.mapped("logical_demo_key"))
        before_keys = set(before_revisions)
        if actual_keys != before_keys:
            raise ValidationError(_("Rebuild changed the deterministic Quick logical-key set."))
        drift = []
        for row in rows:
            expected_revision = int(before_revisions[row.logical_demo_key]) + 1
            if row.binding_revision != expected_revision:
                drift.append(
                    "%s expected revision %s, got %s"
                    % (row.logical_demo_key, expected_revision, row.binding_revision)
                )
        if drift:
            raise ValidationError(
                _("Quick Rebuild registry rebind revision drift:\n- %s")
                % "\n- ".join(drift)
            )
        return True


