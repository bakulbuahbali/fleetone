

# -*- coding: utf-8 -*-
"""Bounded enterprise journey producers for Model-by-Model generation.

The service deliberately reuses proven Quick producers for transaction families where
FleetOne Demo already has an owner-safe implementation. For higher-layer domains it
invokes only explicit owner APIs or adopts existing company-scoped owner evidence.
No arbitrary model execution, sequence identity, external transport, or broad unlink is used.
"""
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneDemoEnterpriseJourneyProducer(models.AbstractModel):
    _name = "fleetone.demo.enterprise.journey.producer"
    _description = "FleetOne Demo Enterprise Bounded Journey Producer"

    # v28 reporting sufficiency uses gate-specific, owner-generated immutable
    # Reporting evidence. One generic Reporting Run must never satisfy all L1-L8.
    # Every run uses the Dataset reference date, a deterministic 24-month window,
    # compare-previous evidence and an exact Demo note marker for idempotency.
    REPORTING_EVIDENCE_PREFIX = "FleetOne Demo MBM3 Reporting Sufficiency"
    REPORTING_GATE_CONTRACTS = {
        "l1_operational": {
            "codes": ("unit_overview", "meter_history", "fuel", "repair", "trip"),
            "min_done": 4, "min_lines": 8,
        },
        "l2_exception": {
            "codes": ("alerts", "compliance", "violation", "pm_due", "tire"),
            "min_done": 4, "min_lines": 4, "min_exceptions": 1,
        },
        "l3_management": {
            "codes": ("cost_analytics", "inventory", "purchase", "maintenance", "assignment"),
            "min_done": 4, "min_lines": 6,
        },
        "l4_kpi": {
            "codes": ("unit_overview", "driver_overview", "repair", "fuel", "alerts"),
            "min_done": 4, "min_lines": 8, "min_kpis": 15,
        },
        "l5_analytical": {
            # L5 is intentionally cross-domain.  Reuse owner-generated reports over
            # already-PASS source Journeys instead of weakening the analytical gate
            # or manufacturing filler rows.  This gives decision-support evidence
            # across fleet master, workforce, inventory/tire and transactions.
            "codes": (
                "unit_overview", "driver_overview", "inventory", "tire",
                "cost_analytics", "fuel", "repair", "maintenance", "trip",
            ),
            "min_done": 7, "min_lines": 16, "min_source_models": 5, "min_categories": 5,
        },
        "l6_executive": {
            "codes": ("unit_overview", "alerts", "cost_analytics"),
            "min_done": 3, "min_lines": 6, "dashboard": True,
        },
        "l7_compliance": {
            # L7 is a compliance/audit composition, not a single-source row-count gate.
            # Reuse the dedicated compliance and expiry reports together with the
            # Unit/Driver governance summaries that carry compliance state, alerts,
            # violations and credential outcomes.  All rows remain owner-derived;
            # no synthetic/filler Reporting lines are created.
            "codes": (
                "compliance", "vehicle_license", "driver_credential", "documents",
                "insurance_policy", "contract", "violation", "alerts",
                "unit_overview", "driver_overview",
            ),
            "min_done": 7, "min_lines": 10,
            "min_exceptions": 1, "min_non_exceptions": 1,
            "min_source_models": 3, "min_categories": 3,
        },
        "l8_stakeholder": {
            "codes": ("vendor", "driver_overview", "unit_overview", "contract", "purchase"),
            "min_done": 4, "min_lines": 8, "min_stakeholders": 3,
        },
    }
    DEMO_DASHBOARD_TILE_CONTRACTS = (
        ("DEMO-COMPLETED-RUNS", "Completed Report Runs", "completed_report_runs"),
        ("DEMO-OPEN-ALERTS", "Open Alerts", "open_alerts"),
        ("DEMO-REPORT-EXCEPTIONS", "Reporting Exceptions", "report_exceptions"),
    )

    QUICK_GROUP = {
        "inventory": "inventory",
        "fluid": "fuel_fluid",
        "fuel": "fuel_fluid",
        "transfer": "inventory_movement",
        "supplies": "inventory_movement",
        "purchase": "purchase",
        "tire": "tire",
        "pm": "pm",
        "tickler": "tickler",
        "tool_inventory": "tools",
        "tool": "tools",
        "assignment": "assignment",
        "trip": "trip",
    }

    # Enterprise Journeys that map one-to-one to a historical Quick bounded group
    # must be resumable against an earlier Quick Dataset in the same Demo Company.
    # Every contract below is explicit: exact registry slots, source-owner model keys,
    # payload bucket/index, ownership shape and parent relation for side effects.
    # No registry-supplied model dispatch is accepted.
    QUICK_GROUP_REUSE_SPECS = {
        "inventory": {
            "step": "quick.transaction.inventory",
            "roots": tuple(
                (f"QUICK/INVENTORY/MASTER/{i:02d}", "quick.inventory.master",
                 "inventory_master_vals", i - 1)
                for i in range(1, 7)
            ),
            "children": (),
        },
        "purchase": {
            "step": "quick.transaction.purchase",
            "roots": (
                ("QUICK/PURCHASE/RFQ/01", "standard.purchase.order",
                 "purchase_order_vals", 0),
            ),
            "children": (
                ("QUICK/PURCHASE/RFQ/01/LINE/01", "standard.purchase.order.line",
                 "QUICK/PURCHASE/RFQ/01", "order_id", "purchase_line_vals", 0, False),
            ),
        },
        "tire": {
            "step": "quick.transaction.tire",
            "roots": tuple(
                (f"QUICK/TIRE/{i:02d}", "quick.tire", "tire_vals", i - 1)
                for i in range(1, 5)
            ),
            "children": (),
        },
        "pm": {
            "step": "quick.transaction.pm",
            "roots": (
                ("QUICK/PM/SCHEDULE/01", "quick.pm.schedule", "pm_schedule_vals", 0),
            ),
            "children": (),
        },
        "tickler": {
            "step": "quick.transaction.tickler",
            "roots": (
                ("QUICK/TICKLER/01", "quick.tickler", "tickler_vals", 0),
            ),
            "children": (
                ("QUICK/TICKLER/01/EVENT/CREATED", "quick.tickler.event.created",
                 "QUICK/TICKLER/01", "tickler_id", False, False, "created"),
            ),
        },
        "assignment": {
            "step": "quick.transaction.assignment",
            "roots": (
                ("QUICK/ASSIGNMENT/01", "quick.assignment", "assignment_vals", 0),
            ),
            "children": (
                ("QUICK/ASSIGNMENT/01/HISTORY/CREATED", "quick.assignment.history.created",
                 "QUICK/ASSIGNMENT/01", "assignment_id", False, False, "created"),
            ),
        },
        "trip": {
            "step": "quick.transaction.trip",
            "roots": (
                ("QUICK/TRIP/01", "quick.trip", "trip_vals", 0),
            ),
            "children": (
                ("QUICK/TRIP/01/EVENT/CREATED", "quick.trip.event.created",
                 "QUICK/TRIP/01", "trip_id", False, False, "created"),
            ),
        },
    }

    QUICK_GROUP_EXPECTED_STATE = {
        "purchase": "draft",
        "tire": "inventory",
        "pm": "active",
        "tickler": "draft",
        "assignment": "draft",
        "trip": "draft",
    }

    QUICK_GROUP_COLLISION_FIELDS = {
        "inventory": ("company_id", "part_id", "location_id"),
        "purchase": ("company_id", "name"),
        "tire": ("company_id", "tire_id"),
        "pm": ("vehicle_id", "repair_code"),
        "tickler": ("company_id", "code"),
        "assignment": ("company_id", "name"),
        "trip": ("company_id", "name"),
    }

    # Enterprise splits several Quick aggregates into independent owner Journeys.
    # These aliases are evidence-only handles for the exact deterministic records
    # already created/adopted by an Enterprise slice.  Existing legacy/Quick
    # records are referenced, never silently re-owned.
    QUICK_SLICE_REGISTRY_KEYS = {
        "fuel": ("ENTERPRISE/FUEL/TICKET/01", "ENTERPRISE/FUEL/TICKET/02"),
        "fluid": ("ENTERPRISE/FLUID/TICKET/01",),
        "transfer": ("ENTERPRISE/TRANSFER/01",),
        "supplies": ("ENTERPRISE/SUPPLIES/01",),
        "tool_inventory": ("ENTERPRISE/TOOL/INVENTORY/01", "ENTERPRISE/TOOL/INVENTORY/02"),
        "tool": ("ENTERPRISE/TOOL/ASSIGNMENT/01",),
    }

    QUICK_SLICE_BUCKETS = {
        "fuel": "fuel_ticket_vals",
        "fluid": "fluid_ticket_vals",
        "transfer": "transfer_vals",
        "supplies": "supplies_vals",
        "tool_inventory": "tool_inventory_vals",
        "tool": "tool_assignment_vals",
    }

    QUICK_SLICE_MODEL_KEYS = {
        "fuel": "quick.fuel.ticket",
        "fluid": "quick.fluid.ticket",
        "transfer": "quick.inventory.transfer",
        "supplies": "quick.supplies.tx",
        "tool_inventory": "quick.tool.inventory",
        "tool": "quick.tool.assignment",
    }

    # Legacy split-domain reconciliation is deliberately narrower than create payload.
    # Exact identity/company are never rewritten.  Only owner-editable business
    # inputs are eligible, and mutation additionally requires historical Demo
    # ownership evidence plus a lifecycle state from which the public owner API can
    # safely reach the Journey's expected state.
    QUICK_SLICE_RECONCILE_FIELDS = {
        "fuel": (
            "transaction_date", "vehicle_id", "driver_id", "fuel_type_id",
            "quantity", "uom_id", "source_kind", "external_unit_cost",
        ),
        "fluid": (
            "transaction_date", "vehicle_id", "fluid_type_id", "quantity",
            "uom_id", "inventory_mode", "external_unit_cost",
        ),
        "transfer": ("transaction_date", "source_location_id", "destination_location_id"),
        "supplies": ("transaction_date", "recipient_id", "source_location_id", "consumption_location_id"),
        "tool_inventory": (),
        "tool": (),
    }

    # Related/computed payload fields are validated after their authoritative
    # writable source field is reconciled; they are never written directly.
    QUICK_SLICE_DERIVED_FIELDS = {
        "supplies": ("employee_id",),
    }

    @api.model
    def _slice_alias_owner_count(self, dataset, short):
        """Return None before a slice owns/references evidence, else 1 when complete.

        This preserves already-PASS legacy progress because pre-v20 Journeys without
        Enterprise aliases still use the original owner metrics.  Once v20 executes
        a slice, its exact alias set becomes the authoritative resumability evidence.
        """
        logical_keys = self.QUICK_SLICE_REGISTRY_KEYS.get(short)
        if not logical_keys:
            return None
        Registry = self.env["fleetone.demo.record"]
        rows = Registry.search([
            ("dataset_id", "=", dataset.id),
            ("logical_demo_key", "in", list(logical_keys)),
            ("registry_state", "=", "active"),
        ])
        if not rows:
            return None
        if len(rows) != len(logical_keys):
            raise ValidationError(_(
                "Enterprise %(domain)s evidence is PARTIAL: expected %(expected)s exact aliases, found %(found)s.",
                domain=short, expected=len(logical_keys), found=len(rows),
            ))
        if set(rows.mapped("logical_demo_key")) != set(logical_keys):
            raise ValidationError(_("Enterprise %s alias identity drift detected.") % short)
        # Alias rows are bounded evidence. Verify the exact target through the
        # fixed reset adapter registry rather than dynamic model execution.
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in rows:
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter or adapter.get("model_name") != row.model_name:
                raise ValidationError(_("Enterprise alias reset identity binding is invalid: %s") % row.logical_demo_key)
            if not adapters._fleetone_demo_phase25_rebind_probe(row):
                raise ValidationError(_("Enterprise alias target is missing: %s") % row.logical_demo_key)
            if row.company_id and row.company_id != dataset.demo_company_id:
                raise ValidationError(_("Enterprise alias target company drift: %s") % row.logical_demo_key)
        return 1

    @api.model
    def _quick_group_contract_rows(self, group):
        spec = self.QUICK_GROUP_REUSE_SPECS.get(group)
        if not spec:
            return ()
        rows = []
        for logical_key, model_key, bucket, index in spec["roots"]:
            rows.append({
                "logical_key": logical_key,
                "model_key": model_key,
                "bucket": bucket,
                "index": index,
                "ownership_type": "created_owned",
                "parent_key": False,
                "relation_field": False,
                "event_type": False,
            })
        for logical_key, model_key, parent_key, relation_field, bucket, index, event_type in spec["children"]:
            rows.append({
                "logical_key": logical_key,
                "model_key": model_key,
                "bucket": bucket,
                "index": index,
                "ownership_type": "side_effect_owned",
                "parent_key": parent_key,
                "relation_field": relation_field,
                "event_type": event_type,
            })
        return tuple(rows)

    @api.model
    def _quick_group_alias_owner_count(self, dataset, short):
        """Use exact current-Dataset Quick-group bindings as Enterprise owner evidence.

        This closes the gap where a one-to-one Enterprise Journey reused a Quick
        producer but owner metrics later ignored unmounted/config-style records
        (notably Tire inventory).  Once exact group rows exist, their registry
        bindings—not broad company searches—become the resumability contract.
        """
        group = self.QUICK_GROUP.get(short)
        spec = self.QUICK_GROUP_REUSE_SPECS.get(group)
        if not spec:
            return None
        expected = self._quick_group_contract_rows(group)
        Registry = self.env["fleetone.demo.record"]
        rows = Registry.search([
            ("dataset_id", "=", dataset.id),
            ("generation_step", "=", spec["step"]),
            ("registry_state", "=", "active"),
        ])
        if not rows:
            return None
        expected_by_key = {item["logical_key"]: item for item in expected}
        actual_keys = set(rows.mapped("logical_demo_key"))
        if actual_keys != set(expected_by_key) or len(rows) != len(expected_by_key):
            raise ValidationError(_(
                "Enterprise %(domain)s Quick-group evidence is PARTIAL/DRIFTED: expected %(expected)s exact slots, found %(found)s.",
                domain=short, expected=len(expected_by_key), found=len(rows),
            ))
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in rows:
            contract = expected_by_key[row.logical_demo_key]
            if row.model_key != contract["model_key"]:
                raise ValidationError(_(
                    "Enterprise %(domain)s Quick-group model-key drift for %(key)s.",
                    domain=short, key=row.logical_demo_key,
                ))
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter or adapter.get("model_name") != row.model_name:
                raise ValidationError(_("Enterprise Quick-group reset identity binding is invalid: %s") % row.logical_demo_key)
            if not adapters._fleetone_demo_phase25_rebind_probe(row):
                raise ValidationError(_("Enterprise Quick-group target is missing: %s") % row.logical_demo_key)
            if row.company_id and row.company_id != dataset.demo_company_id:
                raise ValidationError(_("Enterprise Quick-group target company drift: %s") % row.logical_demo_key)
        return 1

    @api.model
    def _validate_foreign_quick_group_owner(
        self, dataset, group, source_dataset, rows, source_payload,
    ):
        """Validate a complete legacy Quick group before reference-only adoption."""
        spec = self.QUICK_GROUP_REUSE_SPECS[group]
        expected = self._quick_group_contract_rows(group)
        expected_by_key = {item["logical_key"]: item for item in expected}
        rows_by_key = {row.logical_demo_key: row for row in rows}
        if set(rows_by_key) != set(expected_by_key) or len(rows) != len(expected_by_key):
            raise ValidationError(_(
                "Enterprise %(group)s foreign Quick owner is PARTIAL: expected %(expected)s exact slots, found %(found)s.",
                group=group, expected=len(expected_by_key), found=len(rows),
            ))
        if source_dataset.profile != "quick":
            raise ValidationError(_(
                "Enterprise %(group)s foreign group owner %(dataset)s is not a canonical Quick Dataset.",
                group=group, dataset=source_dataset.code,
            ))
        if not source_dataset.demo_company_id or source_dataset.demo_company_id != dataset.demo_company_id:
            raise ValidationError(_(
                "Enterprise %(group)s foreign Quick owner company does not match the current Demo Company.",
                group=group,
            ))
        if source_dataset.state in {"resetting", "reset", "reset_partial"}:
            raise ValidationError(_(
                "Enterprise %(group)s foreign Quick Dataset %(dataset)s is in reset lifecycle state %(state)s.",
                group=group, dataset=source_dataset.code, state=source_dataset.state,
            ))

        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        source_reset = self.env["fleetone.demo.quick.transaction.reset"]
        resolved = {}
        for logical_key, contract in expected_by_key.items():
            row = rows_by_key[logical_key]
            if row.model_key != contract["model_key"]:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick provenance model-key drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            if row.ownership_type != contract["ownership_type"]:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick ownership type drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            if row.generation_step != spec["step"]:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick generation-step drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter or adapter.get("model_name") != row.model_name:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick reset identity binding is invalid at %(key)s.",
                    group=group, key=logical_key,
                ))
            if not adapters._fleetone_demo_phase25_rebind_probe(row):
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick target is missing at %(key)s.",
                    group=group, key=logical_key,
                ))
            if row.company_id and row.company_id != dataset.demo_company_id:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick target company drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            record = self.env[adapter["model_name"]].sudo().with_context(
                active_test=False,
            ).with_company(dataset.demo_company_id).browse(row.record_id).exists()
            if not record:
                raise ValidationError(_("Enterprise foreign Quick target disappeared: %s") % logical_key)
            resolved[logical_key] = record

        # Root payload semantics are reconstructed from the source Dataset's own
        # deterministic clock/support masters.  Current-Dataset dates are never
        # imposed on a valid foreign owner.
        for logical_key, contract in expected_by_key.items():
            if contract["ownership_type"] != "created_owned":
                continue
            record = resolved[logical_key]
            vals = dict(source_payload[contract["bucket"]][contract["index"]])
            self._assert_payload_match(record, vals, domain=group, logical_key=logical_key)
            adapter = adapters.get_fixed_adapter(contract["model_key"])
            if contract["model_key"].startswith("quick."):
                source_reset._assert_resettable_contract(
                    rows_by_key[logical_key], record, adapter
                )

        expected_state = self.QUICK_GROUP_EXPECTED_STATE.get(group)
        if expected_state:
            for logical_key, contract in expected_by_key.items():
                if contract["ownership_type"] != "created_owned":
                    continue
                record = resolved[logical_key]
                if "state" in record._fields and record.state != expected_state:
                    raise ValidationError(_(
                        "Enterprise %(group)s foreign Quick record %(key)s has workflow state %(actual)s; expected %(expected)s.",
                        group=group, key=logical_key,
                        actual=record.state, expected=expected_state,
                    ))

        # Child/side-effect rows must retain exact parent provenance and relation.
        for logical_key, contract in expected_by_key.items():
            if contract["ownership_type"] != "side_effect_owned":
                continue
            row = rows_by_key[logical_key]
            parent = resolved[contract["parent_key"]]
            child = resolved[logical_key]
            if row.parent_logical_key != contract["parent_key"]:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick child parent-key drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            if row.provenance_model_key != parent._name or row.provenance_record_id != parent.id:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick child provenance drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            relation_field = contract["relation_field"]
            if relation_field:
                relation = child[relation_field]
                relation_id = relation.id if relation else False
                if relation_id != parent.id:
                    raise ValidationError(_(
                        "Enterprise %(group)s foreign Quick child relation drift at %(key)s.",
                        group=group, key=logical_key,
                    ))
            if contract["event_type"] and "event_type" in child._fields and child.event_type != contract["event_type"]:
                raise ValidationError(_(
                    "Enterprise %(group)s foreign Quick child event-type drift at %(key)s.",
                    group=group, key=logical_key,
                ))
            if contract["bucket"]:
                vals = dict(source_payload[contract["bucket"]][contract["index"]])
                if relation_field:
                    vals[relation_field] = parent.id
                self._assert_payload_match(child, vals, domain=group, logical_key=logical_key)
        return resolved

    @api.model
    def _adopt_complete_foreign_quick_group(self, dataset, group):
        """Adopt one complete active Quick-owned group as reference-only evidence.

        Partial/multiple/non-Quick ownership never falls through to owner create,
        because that would merely move the failure to a database unique constraint.
        """
        spec = self.QUICK_GROUP_REUSE_SPECS.get(group)
        if not spec:
            return 0
        expected_keys = {item["logical_key"] for item in self._quick_group_contract_rows(group)}
        Registry = self.env["fleetone.demo.record"]
        foreign = Registry.sudo().search([
            ("dataset_id", "!=", dataset.id),
            ("dataset_id.demo_company_id", "=", dataset.demo_company_id.id),
            ("generation_step", "=", spec["step"]),
            ("registry_state", "=", "active"),
            ("ownership_type", "in", ("created_owned", "side_effect_owned")),
        ])
        if not foreign:
            return 0

        owner_sets = {}
        for row in foreign:
            owner_sets.setdefault(row.dataset_id.id, self.env["fleetone.demo.record"])
            owner_sets[row.dataset_id.id] |= row
        if len(owner_sets) != 1:
            owners = ", ".join(sorted(set(foreign.mapped("dataset_id.code"))))
            raise ValidationError(_(
                "Enterprise %(group)s has ambiguous active Quick-group ownership across Demo Datasets: %(owners)s.",
                group=group, owners=owners,
            ))
        rows = next(iter(owner_sets.values()))
        source_dataset = rows[:1].dataset_id
        actual_keys = set(rows.mapped("logical_demo_key"))
        if actual_keys != expected_keys or len(rows) != len(expected_keys):
            raise ValidationError(_(
                "Enterprise %(group)s active foreign Quick ownership is PARTIAL/DRIFTED; owner create is refused.",
                group=group,
            ))

        source_engine = self.env["fleetone.demo.journey.engine"]
        source_env, source_dataset, _clock, _foundation, _master, source_prerequisites = (
            source_engine._quick_context(source_dataset)
        )
        source_payload = source_env["fleetone.demo.quick.transaction.generator"]._validate_prerequisites(
            source_dataset, source_prerequisites
        )
        resolved = self._validate_foreign_quick_group_owner(
            dataset, group, source_dataset, rows, source_payload
        )
        registry = self.env["fleetone.demo.registry.service"]
        for contract in self._quick_group_contract_rows(group):
            registry.register_reference(
                dataset,
                resolved[contract["logical_key"]],
                contract["logical_key"],
                spec["step"],
                model_key=contract["model_key"],
            )
        return len(resolved)

    @api.model
    def _assert_no_unregistered_quick_group_collision(self, dataset, group, payload):
        """Fail before owner create when an exact legacy target lacks canonical ownership."""
        spec = self.QUICK_GROUP_REUSE_SPECS.get(group)
        fields_by_group = self.QUICK_GROUP_COLLISION_FIELDS.get(group)
        if not spec or not fields_by_group:
            return True
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        Registry = self.env["fleetone.demo.record"]
        for logical_key, model_key, bucket, index in spec["roots"]:
            vals = payload[bucket][index]
            adapter = adapters.get_fixed_adapter(model_key)
            if not adapter:
                raise ValidationError(_("Enterprise Quick-group collision guard has no fixed adapter for %s.") % model_key)
            Model = self.env[adapter["model_name"]]
            domain = []
            for field_name in fields_by_group:
                if field_name not in Model._fields:
                    raise ValidationError(_(
                        "Enterprise %(group)s collision identity field is unavailable: %(field)s.",
                        group=group, field=field_name,
                    ))
                value = vals.get(field_name)
                if not value:
                    raise ValidationError(_(
                        "Enterprise %(group)s collision identity is incomplete at %(key)s (%(field)s).",
                        group=group, key=logical_key, field=field_name,
                    ))
                domain.append((field_name, "=", value))
            candidates = Model.sudo().with_context(active_test=False).with_company(
                dataset.demo_company_id
            ).search(domain)
            if len(candidates) > 1:
                raise ValidationError(_(
                    "Enterprise %(group)s collision identity %(key)s is ambiguous: %(count)s records.",
                    group=group, key=logical_key, count=len(candidates),
                ))
            if not candidates:
                continue
            candidate = candidates[:1]
            owner_rows = Registry.sudo().search([
                ("model_name", "=", candidate._name),
                ("record_id", "=", candidate.id),
                ("registry_state", "=", "active"),
                ("ownership_type", "in", ("created_owned", "side_effect_owned")),
            ])
            if owner_rows:
                owners = ", ".join(sorted(set(owner_rows.mapped("dataset_id.code"))))
                raise ValidationError(_(
                    "Enterprise %(group)s deterministic target %(key)s already exists but its active ownership is not the canonical complete Quick group (%(owners)s); owner create is refused.",
                    group=group, key=logical_key, owners=owners,
                ))
            raise ValidationError(_(
                "Enterprise %(group)s deterministic target %(key)s already exists without canonical active Demo ownership; owner create is refused.",
                group=group, key=logical_key,
            ))
        return True

    @api.model
    def _payload_drift(self, record, vals):
        """Return normalized payload drift without mutating owner evidence."""
        ignored = {"responsible_user_id"}
        drift = {}
        for field_name, expected in vals.items():
            if field_name in ignored or field_name not in record._fields:
                continue
            field = record._fields[field_name]
            actual = record[field_name]
            if field.type == "many2one":
                actual = actual.id if actual else False
                expected = int(expected or 0) or False
            elif field.type in ("many2many", "one2many"):
                continue
            elif field.type == "datetime":
                actual = fields.Datetime.to_datetime(actual) if actual else False
                expected = fields.Datetime.to_datetime(expected) if expected else False
            elif field.type == "date":
                actual = fields.Date.to_date(actual) if actual else False
                expected = fields.Date.to_date(expected) if expected else False
            elif field.type in ("float", "monetary"):
                actual = float(actual or 0.0)
                expected = float(expected or 0.0)
                if abs(actual - expected) < 1e-9:
                    continue
            if actual != expected:
                drift[field_name] = {"expected": expected, "actual": actual}
        return drift

    @api.model
    def _raise_payload_drift(self, drift, *, domain, logical_key):
        first = sorted(drift)[0]
        values = drift[first]
        raise ValidationError(_(
            "Existing deterministic %(domain)s record %(key)s has semantic drift on %(field)s: expected %(expected)s, found %(actual)s.",
            domain=domain, key=logical_key, field=first,
            expected=values["expected"], actual=values["actual"],
        ))

    @api.model
    def _assert_payload_match(self, record, vals, *, domain, logical_key):
        """Validate semantic identity/relations after adoption or reconciliation."""
        drift = self._payload_drift(record, vals)
        if drift:
            self._raise_payload_drift(drift, domain=domain, logical_key=logical_key)
        return True

    @api.model
    def _prove_quick_slice_reconcile_ownership(self, dataset, domain, record):
        """Require historical created/side-effect ownership before legacy mutation."""
        model_key = self.QUICK_SLICE_MODEL_KEYS[domain]
        rows = self.env["fleetone.demo.record"].sudo().search([
            ("model_key", "=", model_key),
            ("model_name", "=", record._name),
            ("record_id", "=", record.id),
            ("ownership_type", "in", ("created_owned", "side_effect_owned")),
        ])
        rows = rows.filtered(lambda row: not row.company_id or row.company_id == dataset.demo_company_id)
        if not rows:
            raise ValidationError(_(
                "Enterprise %(domain)s legacy record %(record)s has semantic drift but no Demo ownership provenance; bounded reconciliation is refused.",
                domain=domain, record=record.display_name,
            ))
        return rows

    @api.model
    def _normal_owner_record(self, dataset, record):
        """Rebrowse a sudo-discovered candidate through normal owner authority."""
        allowed_company_ids = self.env["fleetone.demo.company.scope"]._dataset_allowed_company_ids(dataset)
        return self.env[record._name].with_context(
            allowed_company_ids=allowed_company_ids,
        ).with_company(dataset.demo_company_id).browse(record.id)

    @api.model
    def _prepare_quick_slice_reconcile_state(self, record, domain, expected_state):
        """Reach a writable owner state only through public lifecycle actions."""
        if not expected_state or "state" not in record._fields:
            return False
        current = record.state
        if current == expected_state:
            # Fuel/Fluid business values are locked once validated, so a field
            # reconciliation must temporarily return them to Draft.  The caller
            # restores Validated through action_validate after the write.
            if expected_state == "validated" and domain in {"fuel", "fluid"}:
                record.action_reset_to_draft()
                return True
            return False
        if expected_state == "draft":
            if domain in {"fuel", "fluid"} and current == "validated":
                record.action_reset_to_draft()
                return True
            if domain in {"transfer", "supplies"} and current in {"ready", "cancelled"}:
                record.action_reset_to_draft()
                return True
            raise ValidationError(_(
                "Enterprise %(domain)s legacy record %(record)s cannot be reconciled from owner state %(state)s to Draft.",
                domain=domain, record=record.display_name, state=current,
            ))
        if expected_state == "validated" and domain in {"fuel", "fluid"}:
            if current == "draft":
                return False
            raise ValidationError(_(
                "Enterprise %(domain)s legacy record %(record)s cannot be reconciled from owner state %(state)s to Validated.",
                domain=domain, record=record.display_name, state=current,
            ))
        raise ValidationError(_(
            "Enterprise %(domain)s has no bounded owner-state reconciliation contract for %(state)s.",
            domain=domain, state=expected_state,
        ))

    @api.model
    def _reconcile_existing_quick_slice_record(
        self, dataset, domain, record, vals, logical_key, *, expected_state=False,
    ):
        """Boundedly reconcile proven Demo-owned legacy semantic drift.

        Exact identity and company are immutable.  The method performs no sudo
        mutation and never writes workflow state directly.  It exists specifically
        for legacy Dataset migration where the deterministic business key survived
        but Dataset-relative business inputs (for example transaction_date) were
        generated under an earlier reference date.
        """
        drift = self._payload_drift(record, vals)
        state_drift = bool(expected_state and "state" in record._fields and record.state != expected_state)
        if not drift and not state_drift:
            return self._normal_owner_record(dataset, record), 0

        allowed = set(self.QUICK_SLICE_RECONCILE_FIELDS.get(domain, ()))
        derived = set(self.QUICK_SLICE_DERIVED_FIELDS.get(domain, ()))
        direct_drift = set(drift) - derived
        disallowed = direct_drift - allowed
        if disallowed:
            self._raise_payload_drift(
                {name: drift[name] for name in disallowed},
                domain=domain, logical_key=logical_key,
            )

        self._prove_quick_slice_reconcile_ownership(dataset, domain, record)
        owner_record = self._normal_owner_record(dataset, record)
        if not owner_record:
            raise ValidationError(_(
                "Enterprise %(domain)s legacy record %(record)s is not accessible through normal owner authority.",
                domain=domain, record=record.display_name,
            ))

        # If Validated Fuel/Fluid values drift, owner workflow must first unlock
        # business inputs.  For state-only Draft/Validated normalization this same
        # helper is still used; no direct state write is allowed.
        if direct_drift:
            if expected_state == "validated" and domain in {"fuel", "fluid"} and owner_record.state == "validated":
                self._prepare_quick_slice_reconcile_state(owner_record, domain, expected_state)
            elif expected_state == "draft" and owner_record.state != "draft":
                self._prepare_quick_slice_reconcile_state(owner_record, domain, expected_state)

            write_vals = {name: vals[name] for name in direct_drift if name in allowed}
            if write_vals:
                owner_record.write(write_vals)

        # Normalize workflow state through owner actions after business values are
        # current.  A Validated target is revalidated whether it was unlocked above
        # or was a Draft legacy record.
        if expected_state == "validated" and domain in {"fuel", "fluid"}:
            if owner_record.state == "draft":
                owner_record.action_validate()
            elif owner_record.state != "validated":
                raise ValidationError(_(
                    "Enterprise %(domain)s reconciliation did not reach Validated owner state.",
                    domain=domain,
                ))
        elif expected_state == "draft" and "state" in owner_record._fields and owner_record.state != "draft":
            self._prepare_quick_slice_reconcile_state(owner_record, domain, expected_state)

        self._assert_payload_match(owner_record, vals, domain=domain, logical_key=logical_key)
        return owner_record, 1

    @api.model
    def _validate_foreign_quick_owner_candidate(
        self, dataset, domain, record, vals, logical_key, foreign_rows, *,
        expected_state=False,
    ):
        """Validate one actively-owned legacy Quick target without stealing ownership.

        Enterprise migration may reuse an exact deterministic record still owned by
        an earlier Quick Dataset, but it must never mutate that foreign-owned target
        or silently transfer reset ownership.  The target is accepted only when one
        active Quick owner exists, the owner is the same Demo Company, the registry
        key/model key are the canonical Quick equivalents, and the record still
        matches the source Dataset's own deterministic payload and workflow state.
        """
        if len(foreign_rows) != 1:
            raise ValidationError(_(
                "Enterprise %(domain)s deterministic record %(identity)s has ambiguous active Demo ownership: %(count)s owners.",
                domain=domain, identity=record.display_name, count=len(foreign_rows),
            ))
        owner_row = foreign_rows[:1]
        owner_dataset = owner_row.dataset_id
        expected_legacy_key = logical_key.replace("ENTERPRISE/", "QUICK/", 1)
        expected_model_key = self.QUICK_SLICE_MODEL_KEYS[domain]

        if owner_dataset.profile != "quick":
            raise ValidationError(_(
                "Enterprise %(domain)s deterministic record %(identity)s is actively owned by non-Quick Demo Dataset %(dataset)s.",
                domain=domain, identity=record.display_name, dataset=owner_dataset.code,
            ))
        if not owner_dataset.demo_company_id or owner_dataset.demo_company_id != dataset.demo_company_id:
            raise ValidationError(_(
                "Enterprise %(domain)s deterministic record %(identity)s foreign owner company does not match the current Demo Company.",
                domain=domain, identity=record.display_name,
            ))
        if owner_row.logical_demo_key != expected_legacy_key or owner_row.model_key != expected_model_key:
            raise ValidationError(_(
                "Enterprise %(domain)s deterministic record %(identity)s foreign ownership provenance is not the canonical Quick slot.",
                domain=domain, identity=record.display_name,
            ))
        if owner_dataset.state in {"resetting", "reset", "reset_partial"}:
            raise ValidationError(_(
                "Enterprise %(domain)s deterministic record %(identity)s belongs to Quick Dataset %(dataset)s in reset lifecycle state %(state)s.",
                domain=domain, identity=record.display_name,
                dataset=owner_dataset.code, state=owner_dataset.state,
            ))

        # Reconstruct the foreign owner's own deterministic payload through the
        # shared Quick context.  This proves that legacy semantic differences are
        # source-valid rather than arbitrary drift in the current Dataset.
        source_engine = self.env["fleetone.demo.journey.engine"]
        source_env, source_dataset, _clock, _foundation, _master, source_prerequisites = (
            source_engine._quick_context(owner_dataset)
        )
        source_tx = source_env["fleetone.demo.quick.transaction.generator"]
        source_payload = source_tx._validate_prerequisites(source_dataset, source_prerequisites)
        bucket = self.QUICK_SLICE_BUCKETS[domain]
        contract = self.env["fleetone.demo.deterministic.identity"].contract_snapshot()[bucket]
        identity_field = contract["field"]
        identity_value = vals.get(identity_field)
        source_vals = [
            item for item in source_payload[bucket]
            if item.get(identity_field) == identity_value
        ]
        if len(source_vals) != 1:
            raise ValidationError(_(
                "Enterprise %(domain)s foreign Quick payload cannot resolve deterministic identity %(identity)s exactly once.",
                domain=domain, identity=identity_value,
            ))

        self._assert_payload_match(
            record, source_vals[0],
            domain=domain, logical_key=owner_row.logical_demo_key,
        )
        if expected_state and "state" in record._fields and record.state != expected_state:
            raise ValidationError(_(
                "Enterprise %(domain)s foreign Quick record %(identity)s has workflow state %(actual)s; expected %(expected)s.",
                domain=domain, identity=identity_value,
                actual=record.state, expected=expected_state,
            ))
        return owner_row

    @api.model
    def _find_existing_quick_slice_record(
        self, dataset, domain, vals, logical_key, *, expected_state=False,
    ):
        """Resolve one exact legacy/Quick record by deterministic owner identity.

        A sudo read is deliberately bounded to one owner model, Demo company and
        one deterministic identity value.  It is required to avoid SQL unique-key
        collisions when valid legacy evidence exists outside the current rule
        projection.  Any reconciliation is re-browsed through normal owner
        authority and is provenance-gated before mutation.
        """
        bucket = self.QUICK_SLICE_BUCKETS[domain]
        contract = self.env["fleetone.demo.deterministic.identity"].contract_snapshot()[bucket]
        model_name = contract["model"]
        identity_field = contract["field"]
        identity_value = vals.get(identity_field)
        if not identity_value:
            raise ValidationError(_("Enterprise %s deterministic identity is empty.") % domain)
        Model = self.env[model_name]
        search_domain = [(identity_field, "=", identity_value)]
        if "company_id" in Model._fields:
            search_domain.append(("company_id", "=", dataset.demo_company_id.id))
        candidates = Model.sudo().with_context(active_test=False).with_company(dataset.demo_company_id).search(search_domain)
        if len(candidates) > 1:
            raise ValidationError(_(
                "Enterprise %(domain)s deterministic identity %(identity)s is ambiguous: %(count)s candidates.",
                domain=domain, identity=identity_value, count=len(candidates),
            ))
        if not candidates:
            return Model.browse(), 0
        candidate = candidates[:1]

        # Active foreign ownership is not automatically a collision.  During
        # legacy migration an earlier Quick Dataset may still be the legitimate
        # reset owner of this exact deterministic record.  Validate that owner's
        # own payload and adopt the target as reference-only; never mutate or
        # steal ownership.  Ambiguous/non-Quick ownership remains fail-closed.
        foreign_owned = self.env["fleetone.demo.record"].sudo().search([
            ("dataset_id", "!=", dataset.id),
            ("model_name", "=", candidate._name),
            ("record_id", "=", candidate.id),
            ("registry_state", "=", "active"),
            ("ownership_type", "in", ("created_owned", "side_effect_owned")),
        ])
        if foreign_owned:
            self._validate_foreign_quick_owner_candidate(
                dataset, domain, candidate, vals, logical_key, foreign_owned,
                expected_state=expected_state,
            )
            return candidate, 0

        record, reconciled = self._reconcile_existing_quick_slice_record(
            dataset, domain, candidate, vals, logical_key, expected_state=expected_state,
        )
        return record, reconciled

    @api.model
    def _adopt_or_create_quick_slice_record(
        self, dataset, env, domain, vals, logical_key, step, *,
        model_key, delete_strategy, delete_priority, expected_state=False,
    ):
        existing, reconciled = self._find_existing_quick_slice_record(
            dataset, domain, vals, logical_key, expected_state=expected_state,
        )
        Tx = env["fleetone.demo.quick.transaction.generator"]
        if existing:
            self.env["fleetone.demo.registry.service"].register_reference(
                dataset, existing, logical_key, step, model_key=model_key
            )
            return existing, 0, 1, reconciled
        model_name = self.env["fleetone.demo.deterministic.identity"].contract_snapshot()[self.QUICK_SLICE_BUCKETS[domain]]["model"]
        record = env[model_name].create(vals)
        Tx._register_demo_record(
            dataset, model_key=model_key, record=record,
            logical_key=logical_key, step=step,
            delete_strategy=delete_strategy, delete_priority=delete_priority,
        )
        return record, 1, 0, 0

    @api.model
    def _domain_model(self, spec):
        model_name = spec.get("primary")
        if not model_name or model_name not in self.env:
            raise ValidationError(_("Enterprise bounded producer owner model is unavailable: %s") % (model_name or "<empty>"))
        return self.env[model_name]

    @api.model
    def _company_domain(self, dataset, Model):
        domain = []
        if "company_id" in Model._fields and dataset.demo_company_id:
            domain.append(("company_id", "=", dataset.demo_company_id.id))
        return domain

    @api.model
    def _owner_count(self, dataset, spec):
        Model = self._domain_model(spec)
        domain = self._company_domain(dataset, Model)
        short = (spec.get("key") or "").split(".", 1)[1] if (spec.get("key") or "").startswith("domain.") else False
        alias_count = self._slice_alias_owner_count(dataset, short)
        if alias_count is not None:
            return alias_count
        group_alias_count = self._quick_group_alias_owner_count(dataset, short)
        group = self.QUICK_GROUP.get(short)
        if group in self.QUICK_GROUP_REUSE_SPECS:
            # One-to-one Quick reuse is registry-exact.  Broad company/hero
            # heuristics must not bypass legacy adoption (PM/Tickler/Trip etc.).
            return group_alias_count if group_alias_count is not None else 0
        if group_alias_count is not None:
            return group_alias_count

        # v24 maintenance-family exact evidence: never allow a broad Unit/company
        # heuristic to satisfy Repair, Workshop, or Maintenance History.  They are
        # one deterministic aggregate rooted at DEMO-REPAIR-A001.
        if short in {"repair", "workshop", "maintenance_history"}:
            repair = self._find_repair_evidence(dataset)
            if not repair:
                return 0
            location = self._enterprise_workshop_location(dataset)
            if repair.repair_type != "inside" or repair.location_id != location:
                return 0
            if short == "repair":
                return 1
            if short == "workshop":
                orders = self.env["fleetone.workshop.order"].sudo().with_company(dataset.demo_company_id).search([
                    ("repair_order_id", "=", repair.id),
                ], limit=2)
                if len(orders) != 1:
                    return len(orders)
                return 1 if orders.site_id.location_id == location and orders.site_id.company_id == dataset.demo_company_id else 0
            histories = self.env["fleetone.maintenance.history"].sudo().with_company(dataset.demo_company_id).search([
                ("repair_order_id", "=", repair.id),
            ], limit=2)
            return len(histories)

        # v25 Recall-family exact evidence: the campaign is valid only when it
        # consumes the canonical fleetone.pm.repair.code registry target and
        # preserves the deterministic manufacturer/model/action relationships.
        # A subject match alone must never make Recall PASS.
        if short == "recall":
            campaign = self._find_recall_evidence(dataset)
            if not campaign:
                return 0
            repair_code = self._recall_repair_code(dataset)
            return 0 if self._recall_contract_drift(
                dataset, campaign, repair_code=repair_code
            ) else 1

        # v26 Alerts-family exact evidence.  The Alerts journey is satisfied only
        # by the DEMO-CONTRACT-EXPIRY rule bound to DEMO-CONTRACT-001.  Any other
        # Contract alert in the same company is unrelated evidence and must not
        # short-circuit deterministic generation.
        if short == "alerts":
            contract = self._find_alert_contract(dataset)
            rule = self._find_alert_rule(dataset)
            event = self._find_alert_event(dataset, contract=contract, rule=rule)
            if not contract or not rule or not event:
                return 0
            return 0 if self._alert_event_contract_drift(
                dataset, event, contract=contract, rule=rule
            ) else 1

        if short == "reporting":
            Run = self.env["fleetone.reporting.run"].sudo().with_company(dataset.demo_company_id)
            runs = Run.search([
                ("company_id", "=", dataset.demo_company_id.id),
                ("state", "=", "done"),
            ])
            return 1 if runs.filtered(lambda run: int(run.line_count or 0) > 0) else 0

        if short == "dashboard":
            Workspace = self.env["fleetone.dashboard.workspace"].sudo().with_company(dataset.demo_company_id)
            workspace = Workspace.search([
                ("company_id", "in", [False, dataset.demo_company_id.id]),
                ("code", "=", "DEMO-FLEET"),
            ], limit=1)
            if not workspace or workspace.state != "active":
                return 0
            required_codes = {code for code, _name, _source in self.DEMO_DASHBOARD_TILE_CONTRACTS}
            tile_codes = set(workspace.tile_ids.filtered(lambda tile: tile.active).mapped("code"))
            if not required_codes.issubset(tile_codes):
                return 0
            run = self.env["fleetone.dashboard.refresh.run"].sudo().with_company(dataset.demo_company_id).search([
                ("workspace_id", "=", workspace.id),
                ("company_id", "=", dataset.demo_company_id.id),
                ("state", "=", "done"),
            ], order="started_at desc,id desc", limit=1)
            return 1 if run and int(run.snapshot_count or 0) >= len(required_codes) else 0

        exact = {
            "component": [("serial_no", "=", "DEMO-COMP-A-001")],
            "license_cert": [("certificate_number", "=", "DEMO-CERT-A-001")],
            "license": [("registration_number", "=", "DEMO-STNK-A001")],
            "documents": [("doc_no", "=", "DEMO-DOC-A001")],
            "meter": [("reference", "=", "DEMO-METER-A001")],
            "repair": [("notes", "ilike", "DEMO-REPAIR-A001")],
            "recall": [("subject", "=", "DEMO Recall E001")],
            "payroll_time": [("note", "ilike", "DEMO-PAYROLL-A001")],
            "violation": [("notes", "ilike", "DEMO-VIOL-A001")],
            "contract": [("contract_code", "=", "DEMO-CONTRACT-001")],
            "insurance": [("policy_number", "=", "DEMO-POLICY-001")],
            "compliance": [("title", "=", "Demo Unit Registration Compliance")],
            "dashboard": [("code", "=", "DEMO-FLEET")],
            "mobile": [("idempotency_key", "=", "DEMO-MOBILE-A001")],
        }.get(short, [])
        for field_name, operator, value in exact:
            if field_name not in Model._fields:
                raise ValidationError(_("Deterministic owner field is unavailable for %(domain)s: %(field)s", domain=short, field=field_name))
            domain.append((field_name, operator, value))
        # For the remaining owner domains, constrain Unit-bound evidence to the Enterprise heroes.
        if not exact and "vehicle_id" in Model._fields:
            heroes = self.env["fleet.vehicle"].search([
                ("company_id", "=", dataset.demo_company_id.id),
                ("fleetone_unit_id", "ilike", "NLD-%"),
            ]) if dataset.demo_company_id and "fleetone_unit_id" in self.env["fleet.vehicle"]._fields else self.env["fleet.vehicle"]
            if heroes:
                domain.append(("vehicle_id", "in", heroes.ids))
        if short == "integration" and {"source_model", "source_res_id"}.issubset(Model._fields):
            hero = self._hero_vehicle(dataset, "A")
            domain += [("source_model", "=", "fleet.vehicle"), ("source_res_id", "=", hero.id), ("direction", "=", "outbound")]
        if short == "ai_predictive" and "vehicle_id" in Model._fields:
            hero = self._hero_vehicle(dataset, "F")
            domain += [("vehicle_id", "=", hero.id), ("state", "=", "active")]
        if short == "alerts" and {"source_model", "source_res_id"}.issubset(Model._fields):
            contract = self.env["fleetone.contract"].search([("company_id", "=", dataset.demo_company_id.id), ("contract_code", "=", "DEMO-CONTRACT-001")], limit=1)
            if contract:
                domain += [("source_model", "=", "fleetone.contract"), ("source_res_id", "=", contract.id)]
            else:
                domain += [("source_model", "=", "fleetone.contract"), ("source_res_id", "=", 0)]
        return Model.search_count(domain)

    @api.model
    def metrics(self, dataset, spec):
        try:
            existing = int(self._owner_count(dataset, spec))
            return {
                "existing": 1 if existing else 0,
                "invalid": 0,
                "missing": 0 if existing else 1,
                "duplicates": 0,
                "message": ("Owner evidence available (%s record(s))." % existing) if existing else "Owner evidence is not present yet; bounded producer is READY.",
            }
        except Exception as exc:
            return {"existing": 0, "invalid": 1, "missing": 1, "duplicates": 0, "message": str(exc)}

    @api.model
    def _run_quick_group(self, dataset, group):
        engine = self.env["fleetone.demo.journey.engine"]
        env, scoped_dataset, clock, foundation, master, prerequisites = engine._quick_context(dataset)
        Tx = env["fleetone.demo.quick.transaction.generator"]
        payload = Tx._validate_prerequisites(scoped_dataset, prerequisites)
        before = env["fleetone.demo.record"].search_count([
            ("dataset_id", "=", scoped_dataset.id), ("registry_state", "=", "active")
        ])

        # One-to-one Enterprise/Quick groups are migration-aware too.  Reuse one
        # complete canonical Quick-owned group reference-only before any owner
        # create.  This is the family-wide closure for Inventory, Purchase, Tire,
        # PM, Tickler, Assignment and Trip.
        if group in self.QUICK_GROUP_REUSE_SPECS:
            if self._adopt_complete_foreign_quick_group(scoped_dataset, group):
                return 0
            self._assert_no_unregistered_quick_group_collision(
                scoped_dataset, group, payload
            )

        Tx.generate_quick_group(scoped_dataset, clock, group, prerequisites)
        after = env["fleetone.demo.record"].search_count([
            ("dataset_id", "=", scoped_dataset.id), ("registry_state", "=", "active")
        ])
        return max(after - before, 0)


    @api.model
    def _run_quick_domain_slice(self, dataset, domain):
        """Execute exactly one Enterprise member of a shared Quick aggregate.

        v21 resolves exact deterministic identities first, adopts exact legacy
        evidence, and boundedly RECONCILES proven Demo-owned owner-safe drift
        before creating anything.  Shared Quick aggregates are never replayed.
        """
        engine = self.env["fleetone.demo.journey.engine"]
        env, scoped_dataset, _clock, _foundation, _master, prerequisites = engine._quick_context(dataset)
        Tx = env["fleetone.demo.quick.transaction.generator"]
        b = Tx._validate_prerequisites(scoped_dataset, prerequisites)
        step = "enterprise.domain.%s" % domain
        created_total = 0
        reconciled_total = 0

        if domain == "fuel":
            for i, vals in enumerate(b["fuel_ticket_vals"], 1):
                logical_key = f"ENTERPRISE/FUEL/TICKET/{i:02d}"
                record, created, _adopted, reconciled = self._adopt_or_create_quick_slice_record(
                    scoped_dataset, env, domain, vals, logical_key, step,
                    model_key="quick.fuel.ticket",
                    delete_strategy="OWNER_ACTION_THEN_RESETTABLE",
                    delete_priority=9200 + i,
                    expected_state="draft" if i == 1 else "validated",
                )
                created_total += created
                reconciled_total += reconciled
                if i == 2:
                    if created:
                        record.action_validate()
                    if record.state != "validated":
                        raise ValidationError(_("Enterprise Fuel Ticket 02 must be Validated through the owner workflow."))
                elif record.state != "draft":
                    raise ValidationError(_("Enterprise Fuel Ticket 01 must remain Draft."))

        elif domain == "fluid":
            vals = b["fluid_ticket_vals"][0]
            record, created, _adopted, reconciled = self._adopt_or_create_quick_slice_record(
                scoped_dataset, env, domain, vals, "ENTERPRISE/FLUID/TICKET/01", step,
                model_key="quick.fluid.ticket",
                delete_strategy="OWNER_ACTION_THEN_RESETTABLE",
                delete_priority=9210,
                expected_state="validated",
            )
            created_total += created
            reconciled_total += reconciled
            if created:
                record.action_validate()
            if record.state != "validated":
                raise ValidationError(_("Enterprise Fluid Ticket must be Validated through the owner workflow."))

        elif domain == "transfer":
            vals = b["transfer_vals"][0]
            record, created, _adopted, reconciled = self._adopt_or_create_quick_slice_record(
                scoped_dataset, env, domain, vals, "ENTERPRISE/TRANSFER/01", step,
                model_key="quick.inventory.transfer",
                delete_strategy="OWNER_ACTION_THEN_RESETTABLE",
                delete_priority=9300,
                expected_state="draft",
            )
            created_total += created
            reconciled_total += reconciled
            if record.state != "draft":
                raise ValidationError(_("Enterprise Inventory Transfer must remain Draft."))

        elif domain == "supplies":
            vals = b["supplies_vals"][0]
            record, created, _adopted, reconciled = self._adopt_or_create_quick_slice_record(
                scoped_dataset, env, domain, vals, "ENTERPRISE/SUPPLIES/01", step,
                model_key="quick.supplies.tx",
                delete_strategy="OWNER_ACTION_THEN_RESETTABLE",
                delete_priority=9310,
                expected_state="draft",
            )
            created_total += created
            reconciled_total += reconciled
            if record.state != "draft":
                raise ValidationError(_("Enterprise Supplies Transaction must remain Draft."))

        elif domain == "tool_inventory":
            for i, vals in enumerate(b["tool_inventory_vals"], 1):
                logical_key = f"ENTERPRISE/TOOL/INVENTORY/{i:02d}"
                tool, created, adopted, reconciled = self._adopt_or_create_quick_slice_record(
                    scoped_dataset, env, domain, vals, logical_key, step,
                    model_key="quick.tool.inventory",
                    delete_strategy="CASCADE_RESETTABLE",
                    delete_priority=9700 + i,
                )
                created_total += created
                reconciled_total += reconciled
                Event = env["fleetone.tool.event"]
                event = Event.sudo().search([
                    ("tool_id", "=", tool.id), ("event_type", "=", "created")
                ])
                if len(event) != 1:
                    raise ValidationError(_("Enterprise Tool Inventory must have exactly one created owner event."))
                event_key = logical_key + "/EVENT/CREATED"
                if adopted:
                    self.env["fleetone.demo.registry.service"].register_reference(
                        scoped_dataset, event, event_key, step,
                        model_key="quick.tool.event.created",
                    )
                else:
                    Tx._register_demo_record(
                        scoped_dataset, model_key="quick.tool.event.created", record=event,
                        logical_key=event_key, step=step,
                        ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
                        delete_priority=9705 + i, parent_logical_key=logical_key,
                        provenance_record=tool,
                    )

        elif domain == "tool":
            vals = b["tool_assignment_vals"][0]
            logical_key = "ENTERPRISE/TOOL/ASSIGNMENT/01"
            assignment, created, adopted, reconciled = self._adopt_or_create_quick_slice_record(
                scoped_dataset, env, domain, vals, logical_key, step,
                model_key="quick.tool.assignment",
                delete_strategy="CASCADE_RESETTABLE",
                delete_priority=9800,
            )
            created_total += created
            reconciled_total += reconciled
            Event = env["fleetone.tool.assignment.event"]
            event = Event.sudo().search([
                ("assignment_id", "=", assignment.id), ("event_type", "=", "created")
            ])
            if len(event) != 1:
                raise ValidationError(_("Enterprise Tool Assignment must have exactly one created owner event."))
            event_key = logical_key + "/EVENT/CREATED"
            if adopted:
                self.env["fleetone.demo.registry.service"].register_reference(
                    scoped_dataset, event, event_key, step,
                    model_key="quick.tool.assignment.event.created",
                )
            else:
                Tx._register_demo_record(
                    scoped_dataset, model_key="quick.tool.assignment.event.created", record=event,
                    logical_key=event_key, step=step,
                    ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
                    delete_priority=9805, parent_logical_key=logical_key,
                    provenance_record=assignment,
                )
        else:
            raise ValidationError(_("Unsupported Enterprise Quick domain slice: %s") % domain)

        return created_total, reconciled_total


    @api.model
    def _registry_record(self, dataset, logical_key, expected_model=None):
        row = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("logical_demo_key", "=", logical_key),
            ("registry_state", "=", "active"),
        ], limit=1)
        if not row:
            return False
        if expected_model and row.model_name != expected_model:
            raise ValidationError(_(
                "Demo Registry model drift for %(key)s: expected %(expected)s, found %(actual)s.",
                key=logical_key, expected=expected_model, actual=row.model_name,
            ))
        if not expected_model:
            raise ValidationError(_("Exact expected model is required for Demo Registry resolution."))
        if expected_model not in self.env:
            raise ValidationError(_("Registered owner model is unavailable: %s") % expected_model)
        return self.env[expected_model].browse(row.record_id).exists()

    @api.model
    def _driver_a(self, dataset):
        driver = self._registry_record(dataset, "DRV-A", "fleetone.driver")
        if not driver:
            driver = self.env["fleetone.driver"].search([
                ("company_id", "=", dataset.demo_company_id.id), ("code", "=", "NLD-DRV-A")
            ], limit=1)
        if not driver:
            raise ValidationError(_("Enterprise Driver A is required before downstream owner producers run."))
        return driver

    @api.model
    def _employee_a(self, dataset):
        employee = self._registry_record(dataset, "EMP-DRV-A", "hr.employee")
        if not employee:
            driver = self._driver_a(dataset)
            employee = driver.employee_id
        if not employee:
            raise ValidationError(_("Enterprise Employee A is required before credential producers run."))
        return employee

    @api.model
    def _hero_vehicle(self, dataset, letter="A"):
        if not dataset.demo_company_id:
            raise ValidationError(_("Enterprise Demo Company is required before domain producers run."))
        unit_id = "NLD-%s%s" % (letter, {"A":"001","B":"002","C":"003","D":"004","E":"005","F":"006"}.get(letter, "001"))
        vehicle = self.env["fleet.vehicle"].search([
            ("company_id", "=", dataset.demo_company_id.id),
            ("fleetone_unit_id", "=", unit_id),
        ], limit=1)
        if not vehicle:
            raise ValidationError(_("Enterprise Hero Unit is missing: %s") % unit_id)
        return vehicle

    @api.model
    def _ensure_demo_company_sequence(self, dataset, *, code, name, prefix, padding, logical_key, generation_step):
        """Provide a bounded company-specific owner sequence for the Demo company.

        Several FleetOne owner models correctly fall back to ``New`` when their
        ``ir.sequence`` code is unavailable.  That fallback is not safe for models
        whose identity is unique per company and whose lifecycle can create more
        than one record in a single bounded journey (Component receive + install is
        the runtime-proven example).

        The demo engine does not rewrite or reactivate owner configuration.  It
        creates one company-specific compatibility sequence only when the Demo
        company has no active sequence for the exact owner code.  Company scope
        makes the binding deterministic for ``next_by_code`` while preserving any
        global/other-company owner sequence untouched.  Sequence display numbers
        are never used as Demo business identity.
        """
        dataset.ensure_one()
        company = dataset.demo_company_id
        if not company:
            raise ValidationError(_("Enterprise Demo Company is required before owner sequence reconciliation."))
        # Odoo 19 sequence resolution must follow ``env.company``.  The owner models
        # call ``next_by_code`` from their own environment, so compatibility
        # sequence reconciliation is bound with ``with_company(company)``.
        # Do not use the removed/deprecated ``force_company`` context key.
        # Owner business records run with Demo Company as env.company, but the
        # Demo ownership registry is protected by the Dataset control-company
        # rule.  Keep both authorized companies enabled so nested owner APIs can
        # register exact ownership evidence without weakening record rules.
        allowed_company_ids = self.env["fleetone.demo.company.scope"]._dataset_allowed_company_ids(dataset)
        company_context = {
            "allowed_company_ids": allowed_company_ids,
        }
        Sequence = self.env["ir.sequence"].sudo().with_company(company).with_context(**company_context)
        company_sequences = Sequence.search([
            ("code", "=", code),
            ("company_id", "=", company.id),
            ("active", "=", True),
        ])
        if len(company_sequences) > 1:
            raise ValidationError(_(
                "Ambiguous owner sequence configuration for %(code)s in Demo company %(company)s: %(count)s active sequences.",
                code=code, company=company.display_name, count=len(company_sequences),
            ))
        sequence = company_sequences[:1]
        created = False
        if not sequence:
            sequence = Sequence.create({
                "name": name,
                "code": code,
                "prefix": prefix,
                "padding": int(padding),
                "company_id": company.id,
                "active": True,
            })
            created = True

        registry = self.env["fleetone.demo.registry.service"]
        existing_slot = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("logical_demo_key", "=", logical_key),
        ], limit=1)
        if existing_slot:
            # Existing compatibility infrastructure is intentionally retained across
            # reset/rebuild; do not rebound a stable slot to another sequence.
            if existing_slot.model_name != "ir.sequence" or existing_slot.record_id != sequence.id:
                raise ValidationError(_(
                    "Demo owner sequence registry drift for %(key)s; exact rebind is refused.",
                    key=logical_key,
                ))
        elif created:
            registry.register_exact(
                dataset=dataset, model_key="support.ir.sequence", record=sequence,
                logical_demo_key=logical_key, generation_step=generation_step,
                ownership_type="retained_immutable", delete_strategy="IMMUTABLE_RETAINED",
                delete_priority=0,
            )
        else:
            registry.register_reference(
                dataset, sequence, logical_key, generation_step,
                model_key="support.ir.sequence",
            )
        return sequence

    @api.model
    def _ensure_component_owner_sequences(self, dataset):
        """Close the complete Component lifecycle sequence family before mutation."""
        step = "enterprise_domain:component"
        self._ensure_demo_company_sequence(
            dataset, code="fleetone.component.registry",
            name="FleetOne Demo Component Registry", prefix="COM-DEMO-", padding=5,
            logical_key="SUPPORT/SEQ/COMPONENT-REGISTRY", generation_step=step,
        )
        self._ensure_demo_company_sequence(
            dataset, code="fleetone.component.event",
            name="FleetOne Demo Component Event", prefix="CME-DEMO-", padding=5,
            logical_key="SUPPORT/SEQ/COMPONENT-EVENT", generation_step=step,
        )

    @api.model
    def _ensure_domain_owner_sequences(self, dataset, domain):
        """Reconcile sequence-backed owner paths used by custom Enterprise producers.

        This is intentionally explicit rather than introspective.  Only sequence codes
        proven by the supplied owner source and actually traversed by the bounded Demo
        producers are included.  It prevents older databases from silently falling back
        to generic identities such as ``New``/``MOBILE`` after addon source evolved.
        """
        if domain == "component":
            self._ensure_component_owner_sequences(dataset)
            return True
        specs = {
            "license_cert": [("fleetone.driver.certification", "FleetOne Demo Driver Certification", "DEMO/DC/%(year)s/", 5)],
            "license": [("fleetone.vehicle.license", "FleetOne Demo Vehicle License", "DEMO/VL/%(year)s/", 6)],
            "repair": [("fleetone.repair.order", "FleetOne Demo Repair Order", "DEMO/RO/%(year)s/", 6)],
            "workshop": [("fleetone.workshop.order", "FleetOne Demo Workshop Order", "DEMO/WS/%(year)s/", 6)],
            "recall": [("fleetone.recall.campaign", "FleetOne Demo Recall Campaign", "DEMO/RECALL/%(year)s/", 5)],
            "payroll_time": [
                ("fleetone.payroll.period", "FleetOne Demo Payroll Period", "DEMO/PTM/%(year)s/", 5),
                ("fleetone.payroll.time.line", "FleetOne Demo Payroll Time Line", "DEMO/PTL/%(year)s/", 6),
            ],
            "violation": [("fleetone.driver.violation", "FleetOne Demo Violation", "DEMO/VIOL/%(year)s/", 6)],
            "compliance": [("fleetone.compliance.task", "FleetOne Demo Compliance Task", "DEMO/CMP/%(year)s/", 6)],
            "alerts": [
                ("fleetone.alert.event", "FleetOne Demo Alert Event", "DEMO/ALT/%(year)s/", 6),
                ("fleetone.alert.execution", "FleetOne Demo Alert Execution", "DEMO/ALRUN/%(year)s/", 6),
            ],
            "reporting": [("fleetone.reporting.run", "FleetOne Demo Reporting Run", "DEMO/RPT/%(year)s/", 6)],
            "dashboard": [("fleetone.dashboard.refresh.run", "FleetOne Demo Dashboard Refresh Run", "DEMO/DBRUN/%(year)s/", 6)],
            "integration": [("fleetone.integration.event", "FleetOne Demo Integration Event", "DEMO/INTG/%(year)s/", 7)],
            "mobile": [
                ("fleetone.mobile.device", "FleetOne Demo Mobile Device", "DEMO/MOBDEV/%(year)s/", 5),
                ("fleetone.mobile.session", "FleetOne Demo Mobile Session", "DEMO/MOBSES/%(year)s/", 6),
                ("fleetone.mobile.sync", "FleetOne Demo Mobile Sync", "DEMO/MOBSYNC/%(year)s/", 7),
            ],
            "ai_predictive": [
                ("fleetone.ai.feature.snapshot", "FleetOne Demo AI Feature", "DEMO/AIFEA/%(year)s/", 6),
                ("fleetone.ai.prediction", "FleetOne Demo AI Prediction", "DEMO/AIPRED/%(year)s/", 6),
            ],
        }
        for code, name, prefix, padding in specs.get(domain, []):
            logical = "SUPPORT/SEQ/%s" % code.upper().replace(".", "-")
            self._ensure_demo_company_sequence(
                dataset, code=code, name=name, prefix=prefix, padding=padding,
                logical_key=logical, generation_step="enterprise_domain:%s" % domain,
            )
        return True

    @api.model
    def _ensure_component_owner_evidence(self, dataset):
        """Create one deterministic serialized component through the real component lifecycle.

        The Component Registry is a protected lifecycle model: a new component must
        start in Draft, then enter stock and be installed through owner actions.  Demo
        generation therefore uses a narrowly scoped technical recordset only for those
        owner lifecycle calls; no broad model bypass or direct lifecycle write is used.
        """
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "A")
        Registry = self.env["fleetone.component.registry"].sudo().with_company(company)
        existing = Registry.search([
            ("company_id", "=", company.id),
            ("serial_no", "=", "DEMO-COMP-A-001"),
        ], limit=1)
        if existing:
            if existing.state != "installed" or existing.vehicle_id != vehicle:
                raise ValidationError(_(
                    "Deterministic component DEMO-COMP-A-001 exists but is not installed on Hero A; "
                    "automatic ambiguity repair is refused."
                ))
            return existing

        Category = self.env["fleetone.component.category"].sudo().with_company(company)
        category = Category.search([
            ("company_id", "in", [False, company.id]),
            ("code", "=", "DEMO-ENG"),
        ], limit=1)
        if not category:
            category = Category.create({
                "name": "Demo Engine Components",
                "code": "DEMO-ENG",
                "company_id": company.id,
            })

        Template = self.env["fleetone.component.template"].sudo().with_company(company)
        template = Template.search([
            ("company_id", "in", [False, company.id]),
            ("code", "=", "DEMO-ENGINE-A"),
        ], limit=1)
        if not template:
            template = Template.create({
                "name": "Demo Engine Assembly A",
                "code": "DEMO-ENGINE-A",
                "company_id": company.id,
                "category_id": category.id,
                "serial_required": True,
                "track_installation": True,
                "warranty_months": 24,
                "warranty_km": 100000,
                "pm_enabled": True,
                # Actual fleetone_component contract requires a positive interval
                # for the selected PM interval type. Keep the deterministic demo
                # template aligned with the owner's own Engine Assembly baseline.
                "pm_interval_type": "km",
                "pm_interval_km": 20000,
                "pm_interval_hours": 0,
                "pm_interval_days": 0,
                "pm_due_advance_km": 1000,
            })

        # Physical component creation itself is valid only in Draft.
        component = Registry.create({
            "company_id": company.id,
            "template_id": template.id,
            "serial_no": "DEMO-COMP-A-001",
            "manufacturer_part_no": "DM-ENG-A-001",
            "internal_part_no": "NLD-ENG-A-001",
            "warranty_months": 24,
            "warranty_limit_km": 100000,
        })
        # Owner lifecycle actions are authorization-protected.  Use technical authority
        # only on this exact deterministic record; the owner methods still enforce all
        # state/company/vehicle invariants and create lifecycle event evidence.
        technical_component = component.sudo().with_company(company).with_context(
            _fleetone_demo_component_event_identity=True,
        )
        technical_component.action_set_in_stock()
        technical_component._action_install_component(
            vehicle.sudo(),
            install_date=fields.Date.context_today(component),
            odometer_km=0.0,
            hour_meter=0.0,
            note=_("FleetOne Demo deterministic component installation."),
        )
        component.invalidate_recordset()
        return component

    @api.model
    def _ensure_license_cert_evidence(self, dataset):
        company = dataset.demo_company_id
        employee = self._employee_a(dataset)
        Cert = self.env["fleetone.driver.certification"].sudo().with_company(company)
        existing = Cert.search([("company_id", "=", company.id), ("certificate_number", "=", "DEMO-CERT-A-001")], limit=1)
        if existing:
            return existing
        Type = self.env["fleetone.certification.type"].sudo().with_company(company)
        cert_type = Type.search([("company_id", "=", company.id), ("code", "=", "DEMO-SAFETY")], limit=1)
        if not cert_type:
            cert_type = Type.create({
                "name": "Demo Defensive Driving", "code": "DEMO-SAFETY", "company_id": company.id,
                "category": "safety", "scope": "person", "default_result_status": "pass", "default_medical_status": "na",
            })
        today = fields.Date.context_today(self)
        return Cert.create({
            "company_id": company.id, "employee_id": employee.id, "certification_type_id": cert_type.id,
            "certificate_number": "DEMO-CERT-A-001", "issue_date": today,
            "expiry_date": today + timedelta(days=365), "result_status": "pass", "document_received": True,
        })

    @api.model
    def _ensure_vehicle_license_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "A")
        License = self.env["fleetone.vehicle.license"].sudo().with_company(company)
        existing = License.search([("vehicle_id", "=", vehicle.id), ("registration_number", "=", "DEMO-STNK-A001")], limit=1)
        if existing:
            return existing
        Type = self.env["fleetone.license.type"].sudo().with_company(company)
        lic_type = Type.search([("company_id", "=", company.id), ("code", "=", "DEMO-VEH-REG")], limit=1)
        if not lic_type:
            lic_type = Type.create({
                "name": "Demo Vehicle Registration", "code": "DEMO-VEH-REG", "company_id": company.id,
                "category": "vehicle", "scope": "external", "mandatory_for_vehicle": True,
            })
        today = fields.Date.context_today(self)
        return License.create({
            "vehicle_id": vehicle.id, "license_type_id": lic_type.id,
            "registration_number": "DEMO-STNK-A001", "license_number": "DEMO-STNK-A001",
            "issue_date": today, "expiry_date": today + timedelta(days=365), "state": "draft",
        })

    @api.model
    def _ensure_document_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "A")
        Doc = self.env["fleetone.document"].sudo().with_company(company)
        existing = Doc.search([("company_id", "=", company.id), ("doc_no", "=", "DEMO-DOC-A001")], limit=1)
        if existing:
            return existing
        return Doc.create({
            "company_id": company.id, "name": "Demo Hero A Registration Evidence", "doc_no": "DEMO-DOC-A001",
            "vehicle_id": vehicle.id, "document_scope": "vehicle", "confidentiality": "internal",
            "date_document": fields.Date.context_today(self),
        })

    @api.model
    def _ensure_meter_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "A")
        Line = self.env["fleetone.vehicle.meter.line"].sudo().with_company(company)
        existing = Line.search([("vehicle_id", "=", vehicle.id), ("reference", "=", "DEMO-METER-A001")], limit=1)
        if existing:
            return existing
        Meter = self.env["fleetone.vehicle.meter"].sudo().with_company(company)
        meter = Meter.search([("vehicle_id", "=", vehicle.id), ("is_primary", "=", True), ("state", "=", "active")], limit=1)
        if not meter:
            meter = Meter.create({
                "vehicle_id": vehicle.id, "name": "Demo Primary Odometer", "meter_type": "odometer",
                "uom": "kilometers", "is_primary": True, "device_serial": "DEMO-METER-A001",
            })
        value = max(float(meter.current_value or 0.0) + 100.0, 100.0)
        return Meter.create_reading_from_source(
            vehicle, value, reading_date=fields.Datetime.now(), source="api", reference="DEMO-METER-A001", post=True,
        )

    @api.model
    def _enterprise_workshop_location(self, dataset):
        """Resolve the canonical Enterprise workshop location without relying on RO defaults."""
        dataset.ensure_one()
        company = dataset.demo_company_id
        if not company:
            raise ValidationError(_("Enterprise Demo Company is required before Repair/Workshop execution."))

        location = self._registry_record(dataset, "LOC-NLD-WS", "fleetone.location")
        if not location:
            candidates = self.env["fleetone.location"].with_context(active_test=False).search([
                ("company_id", "=", company.id),
                ("code", "=", "NLD-WS"),
            ])
            if len(candidates) > 1:
                raise ValidationError(_("Multiple NLD-WS workshop locations exist; deterministic Repair execution is blocked."))
            location = candidates[:1]
        if not location:
            raise ValidationError(_("NLD Workshop location is required before Repair/Workshop producer runs."))
        if (
            location.company_id != company
            or not location.active
            or location.location_type != "workshop"
            or not location.is_workshop
        ):
            raise ValidationError(
                _("NLD-WS must be an active Workshop Location owned by the Enterprise Demo Company.")
            )
        return location

    @api.model
    def _find_repair_evidence(self, dataset):
        """Return the single deterministic Enterprise Repair Order, without mutating it."""
        dataset.ensure_one()
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "A")
        Repair = self.env["fleetone.repair.order"].sudo().with_company(company)
        candidates = Repair.with_context(active_test=False).search([
            ("company_id", "=", company.id),
            ("vehicle_id", "=", vehicle.id),
            ("notes", "ilike", "DEMO-REPAIR-A001"),
        ])
        if len(candidates) > 1:
            raise ValidationError(_("Multiple DEMO-REPAIR-A001 Repair Orders exist; deterministic owner evidence is ambiguous."))
        return candidates[:1]

    @api.model
    def _ensure_repair_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "A")
        location = self._enterprise_workshop_location(dataset)
        existing = self._find_repair_evidence(dataset)
        if existing:
            if existing.repair_type != "inside":
                raise ValidationError(_("DEMO-REPAIR-A001 must remain an Inside Repair Order."))
            if existing.location_id != location:
                if existing.state != "draft":
                    raise ValidationError(
                        _("DEMO-REPAIR-A001 Repair Location drift cannot be reconciled outside Draft state.")
                    )
                existing.write({"location_id": location.id})
            if existing.location_id != location:
                raise ValidationError(_("DEMO-REPAIR-A001 did not reconcile to the canonical Workshop Location."))
            return existing

        Repair = self.env["fleetone.repair.order"].sudo().with_company(company)
        repair = Repair.create({
            "company_id": company.id,
            "vehicle_id": vehicle.id,
            "repair_type": "inside",
            "location_id": location.id,
            "notes": "DEMO-REPAIR-A001 - deterministic enterprise repair evidence",
        })
        if repair.location_id != location or repair.repair_type != "inside":
            raise ValidationError(_("Repair owner API did not preserve the deterministic Inside Repair scope."))
        return repair

    @api.model
    def _ensure_workshop_evidence(self, dataset):
        company = dataset.demo_company_id
        location = self._enterprise_workshop_location(dataset)
        repair = self._ensure_repair_evidence(dataset)

        Site = self.env["fleetone.workshop.site"].sudo().with_company(company)
        sites = Site.with_context(active_test=False).search([
            ("company_id", "=", company.id),
            ("code", "=", "DEMO-WS"),
        ])
        if len(sites) > 1:
            raise ValidationError(_("Multiple DEMO-WS Workshop Sites exist; deterministic Workshop execution is blocked."))
        site = sites[:1]
        if site:
            if not site.active or site.location_id != location:
                raise ValidationError(_("DEMO-WS Workshop Site must remain active and bound to NLD-WS."))
        else:
            site = Site.create({
                "name": "Demo Central Workshop",
                "code": "DEMO-WS",
                "company_id": company.id,
                "location_id": location.id,
            })

        Order = self.env["fleetone.workshop.order"].sudo().with_company(company)
        existing = Order.search([("repair_order_id", "=", repair.id)], limit=2)
        if len(existing) > 1:
            raise ValidationError(_("Multiple Workshop Orders reference DEMO-REPAIR-A001; deterministic ownership is ambiguous."))
        if existing:
            if existing.site_id != site:
                raise ValidationError(_("Workshop Order for DEMO-REPAIR-A001 is bound to the wrong Workshop Site."))
            return existing
        return Order.create({"repair_order_id": repair.id, "site_id": site.id})

    @api.model
    def _recall_repair_code(self, dataset):
        """Resolve the canonical PM Repair Code consumed by Recall.

        FleetOne has one authoritative maintenance work-code master:
        ``fleetone.pm.repair.code``.  Recall, Repair jobs, Ticklers and
        Maintenance History consume that owner model; there is no parallel Repair-owned work-code model.  Keep the deterministic Quick support
        registry as the only identity source so a broad/global fallback cannot
        silently bind a different company's work code.
        """
        dataset.ensure_one()
        company = dataset.demo_company_id
        repair_code = self._registry_record(
            dataset,
            "QUICK/MASTER/PM-REPAIR-CODE",
            "fleetone.pm.repair.code",
        )
        if not repair_code:
            raise ValidationError(
                _("Canonical PM Repair Code registry evidence is required before Recall producer runs.")
            )
        if not repair_code.active:
            raise ValidationError(_("Canonical PM Repair Code DEMO-PM-CHECK must remain active."))
        if repair_code.code != "DEMO-PM-CHECK":
            raise ValidationError(
                _("Recall PM Repair Code identity drift: expected DEMO-PM-CHECK, found %s.")
                % (repair_code.code or "<empty>")
            )
        if repair_code.company_id and repair_code.company_id != company:
            raise ValidationError(
                _("Recall PM Repair Code must be shared or belong to the Enterprise Demo Company.")
            )
        return repair_code

    @api.model
    def _find_recall_evidence(self, dataset):
        """Return the single deterministic Enterprise Recall Campaign."""
        dataset.ensure_one()
        company = dataset.demo_company_id
        Recall = self.env["fleetone.recall.campaign"].sudo().with_company(company)
        candidates = Recall.with_context(active_test=False).search([
            ("company_id", "=", company.id),
            ("subject", "=", "DEMO Recall E001"),
        ], limit=2)
        if len(candidates) > 1:
            raise ValidationError(
                _("Multiple DEMO Recall E001 campaigns exist; deterministic Recall ownership is ambiguous.")
            )
        return candidates[:1]

    @api.model
    def _recall_contract_drift(self, dataset, campaign, repair_code=False):
        """Return bounded deterministic identity/relationship drift for Recall."""
        dataset.ensure_one()
        campaign.ensure_one()
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "E")
        repair_code = repair_code or self._recall_repair_code(dataset)
        expected = {
            "company_id": company,
            "manufacturer_id": vehicle.model_id.brand_id,
            "model_id": vehicle.model_id,
            "repair_code_id": repair_code,
            "action_type": "repair_order",
        }
        drift = {}
        for field_name, expected_value in expected.items():
            current = campaign[field_name]
            if hasattr(expected_value, "id"):
                if current != expected_value:
                    drift[field_name] = expected_value.id
            elif current != expected_value:
                drift[field_name] = expected_value
        return drift

    @api.model
    def _ensure_recall_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "E")
        repair_code = self._recall_repair_code(dataset)
        Recall = self.env["fleetone.recall.campaign"].sudo().with_company(company)
        existing = self._find_recall_evidence(dataset)
        if existing:
            drift = self._recall_contract_drift(dataset, existing, repair_code=repair_code)
            if drift:
                # Recall owner permits identity edits only before action generation.
                # Never force an Active/terminal campaign back through workflow.
                if existing.state not in ("draft", "ready"):
                    raise ValidationError(
                        _("DEMO Recall E001 deterministic identity drift cannot be reconciled after action generation has started.")
                    )
                existing.write(drift)
            if self._recall_contract_drift(dataset, existing, repair_code=repair_code):
                raise ValidationError(_("DEMO Recall E001 did not reconcile to the canonical Recall contract."))
            return existing

        today = fields.Date.context_today(self)
        campaign = Recall.create({
            "subject": "DEMO Recall E001",
            "company_id": company.id,
            "manufacturer_id": vehicle.model_id.brand_id.id,
            "model_id": vehicle.model_id.id,
            "repair_code_id": repair_code.id,
            "action_type": "repair_order",
            "instructions": "Inspect and replace the demo recall component if required.",
            "responsible_user_id": self.env.user.id,
            "launch_date": today,
            "target_date": today + timedelta(days=45),
        })
        if self._recall_contract_drift(dataset, campaign, repair_code=repair_code):
            raise ValidationError(_("Recall owner API did not preserve the deterministic DEMO Recall E001 contract."))
        return campaign

    @api.model
    def _ensure_payroll_evidence(self, dataset):
        company = dataset.demo_company_id
        driver = self._driver_a(dataset)
        Line = self.env["fleetone.payroll.time.line"].sudo().with_company(company)
        existing = Line.search([("driver_id", "=", driver.id), ("note", "ilike", "DEMO-PAYROLL-A001")], limit=1)
        if existing:
            return existing
        Period = self.env["fleetone.payroll.period"].sudo().with_company(company)
        today = fields.Date.context_today(self)
        start = today.replace(day=1)
        period = Period.search([("company_id", "=", company.id), ("date_start", "=", start)], limit=1)
        if not period:
            period = Period.create({"company_id": company.id, "date_start": start, "date_end": today, "responsible_user_id": self.env.user.id})
        return Line.create({
            "period_id": period.id, "work_date": today, "driver_id": driver.id,
            "regular_hours": 8.0, "overtime_hours": 1.0, "cost_rate": 75000.0,
            "source": "manual", "note": "DEMO-PAYROLL-A001",
        })

    @api.model
    def _ensure_violation_evidence(self, dataset):
        company = dataset.demo_company_id
        driver = self._driver_a(dataset)
        Violation = self.env["fleetone.driver.violation"].sudo().with_company(company)
        existing = Violation.search([("company_id", "=", company.id), ("driver_id", "=", driver.id), ("notes", "ilike", "DEMO-VIOL-A001")], limit=1)
        if existing:
            return existing
        return Violation.create({
            "company_id": company.id, "violation_date": fields.Date.context_today(self), "driver_id": driver.id,
            "responsible_user_id": self.env.user.id, "notes": "DEMO-VIOL-A001 deterministic warning evidence",
        })

    @api.model
    def _ensure_contract_evidence(self, dataset):
        company = dataset.demo_company_id
        Contract = self.env["fleetone.contract"].sudo().with_company(company)
        existing = Contract.search([("company_id", "=", company.id), ("contract_code", "=", "DEMO-CONTRACT-001")], limit=1)
        if existing:
            if existing.state == "draft":
                existing.action_activate()
            return existing
        Type = self.env["fleetone.contract.type"].sudo().with_company(company)
        ctype = Type.search([("code", "=", "DEMO-SLA")], limit=1)
        if not ctype:
            ctype = Type.create({"name": "Demo Fleet Service SLA", "code": "DEMO-SLA", "contract_scope": "operational"})
        partner = self._registry_record(dataset, "CUSTOMER-EAST", "res.partner") or self.env["res.partner"].search([("email", "=", "operations-east@example.invalid")], limit=1)
        if not partner:
            raise ValidationError(_("Demo customer partner is required before Contract producer runs."))
        today = fields.Date.context_today(self)
        contract = Contract.create({
            "name": "Demo East Fleet Service Contract", "contract_code": "DEMO-CONTRACT-001",
            "company_id": company.id, "contract_type_id": ctype.id, "partner_id": partner.id,
            "responsible_user_id": self.env.user.id, "date_start": today, "date_end": today + timedelta(days=15),
            "commercial_basis": "fixed",
        })
        contract.action_activate()
        return contract

    @api.model
    def _ensure_insurance_evidence(self, dataset):
        company = dataset.demo_company_id
        Policy = self.env["fleetone.insurance.policy"].sudo().with_company(company)
        existing = Policy.search([("company_id", "=", company.id), ("policy_number", "=", "DEMO-POLICY-001")], limit=1)
        if existing:
            return existing
        insurer = self._registry_record(dataset, "INSURER-DEMO", "res.partner") or self.env["res.partner"].search([("email", "=", "claims@example.invalid")], limit=1)
        if not insurer:
            raise ValidationError(_("Demo insurer partner is required before Insurance producer runs."))
        today = fields.Date.context_today(self)
        return Policy.create({
            "name": "Demo Fleet Comprehensive Policy", "policy_number": "DEMO-POLICY-001",
            "company_id": company.id, "insurer_id": insurer.id, "responsible_user_id": self.env.user.id,
            "date_start": today, "date_end": today + timedelta(days=365), "currency_id": company.currency_id.id,
        })

    @api.model
    def _ensure_compliance_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "D")
        Task = self.env["fleetone.compliance.task"].sudo().with_company(company)
        existing = Task.search([("company_id", "=", company.id), ("vehicle_id", "=", vehicle.id), ("title", "=", "Demo Unit Registration Compliance")], limit=1)
        if existing:
            return existing
        Category = self.env["fleetone.compliance.category"].sudo().with_company(company)
        category = Category.search([("code", "=", "DEMO-REG")], limit=1)
        if not category:
            category = Category.create({"name": "Demo Regulatory Compliance", "code": "DEMO-REG", "category_type": "regulatory", "criticality": "high"})
        Requirement = self.env["fleetone.compliance.requirement"].sudo().with_company(company)
        req = Requirement.search([("code", "=", "DEMO-VEH-REG")], limit=1)
        if not req:
            req = Requirement.create({
                "name": "Demo Unit Registration Validity", "code": "DEMO-VEH-REG", "category_id": category.id,
                "company_id": company.id, "target_scope": "vehicle", "evidence_source": "manual",
            })
        return Task.create({
            "title": "Demo Unit Registration Compliance", "company_id": company.id,
            "requirement_id": req.id, "vehicle_id": vehicle.id, "assigned_user_id": self.env.user.id,
            "due_date": fields.Date.context_today(self) + timedelta(days=30),
        })

    @api.model
    def _find_alert_contract(self, dataset):
        """Resolve only the deterministic Contract source consumed by Alerts."""
        company = dataset.demo_company_id
        Contract = self.env["fleetone.contract"].sudo().with_company(company)
        rows = Contract.search([
            ("company_id", "=", company.id),
            ("contract_code", "=", "DEMO-CONTRACT-001"),
        ], limit=2)
        if len(rows) > 1:
            raise ValidationError(_("DEMO-CONTRACT-001 is ambiguous; Alerts generation remains fail-closed."))
        return rows[:1]

    @api.model
    def _find_alert_rule(self, dataset):
        """Resolve the exact Demo Alert Rule without creating or mutating it."""
        company = dataset.demo_company_id
        Rule = self.env["fleetone.alert.rule"].sudo().with_company(company)
        rows = Rule.search([
            ("company_id", "=", company.id),
            ("code", "=", "DEMO-CONTRACT-EXPIRY"),
        ], limit=2)
        if len(rows) > 1:
            raise ValidationError(_("DEMO-CONTRACT-EXPIRY Alert Rule is ambiguous."))
        rule = rows[:1]
        if rule and (rule.source_type != "contract" or not rule.active):
            raise ValidationError(_(
                "DEMO-CONTRACT-EXPIRY Alert Rule drift: expected active source_type=contract."
            ))
        return rule

    @api.model
    def _find_alert_event(self, dataset, contract=False, rule=False):
        """Resolve only the deterministic Event for the exact Demo rule/source pair."""
        if not contract or not rule:
            return self.env["fleetone.alert.event"]
        company = dataset.demo_company_id
        Event = self.env["fleetone.alert.event"].sudo().with_company(company)
        rows = Event.search([
            ("company_id", "=", company.id),
            ("rule_id", "=", rule.id),
            ("source_model", "=", "fleetone.contract"),
            ("source_res_id", "=", contract.id),
        ], limit=2)
        if len(rows) > 1:
            raise ValidationError(_(
                "Deterministic Contract Alert Event is ambiguous for DEMO-CONTRACT-001."
            ))
        return rows[:1]

    @api.model
    def _alert_event_contract_drift(self, dataset, event, contract=False, rule=False):
        """Return semantic drift for the exact Contract-expiry Alert aggregate."""
        contract = contract or self._find_alert_contract(dataset)
        rule = rule or self._find_alert_rule(dataset)
        if not contract or not rule or not event:
            return {"missing": True}
        expected_payload = rule._evaluate_record(contract)
        if not expected_payload:
            return {"source_condition": "DEMO-CONTRACT-001 does not satisfy the Contract expiry rule"}
        expected_dedupe = "%s:fleetone.contract:%s" % (rule.id, contract.id)
        expected = {
            "company_id": dataset.demo_company_id.id,
            "rule_id": rule.id,
            "source_model": "fleetone.contract",
            "source_res_id": contract.id,
            "dedupe_key": expected_dedupe,
            "severity": expected_payload.get("severity") or rule.default_severity,
            "due_date": expected_payload.get("due_date") or False,
        }
        drift = {}
        for field_name, wanted in expected.items():
            current = event[field_name]
            if hasattr(current, "id"):
                current = current.id
            if current != wanted:
                drift[field_name] = {"expected": wanted, "actual": current}
        if event.state not in ("open", "acknowledged"):
            drift["state"] = {"expected": "open|acknowledged", "actual": event.state}
        return drift

    @api.model
    def _ensure_alert_evidence(self, dataset):
        """Produce exactly one Demo Contract-expiry Alert through the owner rule API.

        v26 intentionally does not run every Contract rule and does not accept an
        unrelated Contract Alert as evidence.  The fixed owner adapter evaluates
        DEMO-CONTRACT-001 only; existing resolved/dismissed evidence is reopened by
        the owner's upsert lifecycle when the source still satisfies the rule.
        """
        company = dataset.demo_company_id
        contract = self._ensure_contract_evidence(dataset)

        Rule = self.env["fleetone.alert.rule"].sudo().with_company(company)
        rule = self._find_alert_rule(dataset)
        if not rule:
            rule = Rule.create({
                "name": "Demo Contract Expiry",
                "code": "DEMO-CONTRACT-EXPIRY",
                "company_id": company.id,
                "source_type": "contract",
                "default_severity": "warning",
                "lead_days": 30,
            })

        existing = self._find_alert_event(dataset, contract=contract, rule=rule)
        if existing and not self._alert_event_contract_drift(
            dataset, existing, contract=contract, rule=rule
        ):
            return existing

        # Use the fixed owner adapter for one deterministic source.  Do not call
        # the broad rule runner, which scans every candidate Contract and can create
        # unrelated Alert evidence.
        event = rule._evaluate_single_source(
            "fleetone.contract", contract.id, notify=False
        )
        if not event:
            raise ValidationError(_(
                "DEMO-CONTRACT-001 does not satisfy DEMO-CONTRACT-EXPIRY; "
                "the deterministic Alert requirement remains fail-closed."
            ))

        event = self._find_alert_event(dataset, contract=contract, rule=rule)
        drift = self._alert_event_contract_drift(
            dataset, event, contract=contract, rule=rule
        )
        if drift:
            raise ValidationError(_(
                "Deterministic Contract Alert Event failed semantic validation: %s"
            ) % drift)
        return event

    @api.model
    def _reporting_window(self, dataset):
        date_to = fields.Date.to_date(dataset.reference_date or fields.Date.context_today(self))
        return date_to - timedelta(days=729), date_to

    @api.model
    def _reporting_run_note(self, report_code):
        return "%s / %s" % (self.REPORTING_EVIDENCE_PREFIX, report_code)

    @api.model
    def _ensure_reporting_run(self, dataset, report_code):
        """Create/reuse one exact source-owned Reporting Run for Demo sufficiency.

        Identity is report code + Demo company + Dataset reference window + exact
        note marker.  Production sequence values remain display-only.
        """
        company = dataset.demo_company_id
        date_from, date_to = self._reporting_window(dataset)
        Report = self.env["fleetone.reporting.report"].sudo().with_company(company)
        reports = Report.search([
            ("code", "=", report_code),
            ("company_id", "in", [False, company.id]),
        ])
        if len(reports) != 1:
            raise ValidationError(_(
                "Reporting catalog identity %(code)s is ambiguous/missing for Demo Company: %(count)s candidate(s).",
                code=report_code, count=len(reports),
            ))
        report = reports
        if report.state != "active":
            report.action_activate()

        Run = self.env["fleetone.reporting.run"].sudo().with_company(company)
        note = self._reporting_run_note(report_code)
        runs = Run.search([
            ("report_id", "=", report.id),
            ("company_id", "=", company.id),
            ("date_from", "=", date_from),
            ("date_to", "=", date_to),
            ("notes", "=", note),
        ])
        if len(runs) > 1:
            raise ValidationError(_(
                "Deterministic Reporting evidence %(code)s is duplicated: %(count)s runs.",
                code=report_code, count=len(runs),
            ))
        if runs:
            run = runs
            if run.state == "failed":
                run.action_retry()
            elif run.state == "draft":
                run.action_execute()
        else:
            run = Run.create({
                "report_id": report.id,
                "company_id": company.id,
                "date_from": date_from,
                "date_to": date_to,
                "compare_previous": True,
                "notes": note,
            })
            run.action_execute()
        run.invalidate_recordset(["state", "error_message", "line_count", "exception_count"] )
        if run.state != "done":
            raise ValidationError(_(
                "Reporting owner run %(code)s did not reach Done: %(error)s",
                code=report_code, error=run.error_message or run.state,
            ))
        return run

    @api.model
    def _ensure_reporting_evidence(self, dataset):
        # Domain.Reporting establishes one real source-derived owner run. L1-L8
        # subsequently expand the same owner contract with gate-specific runs.
        return self._ensure_reporting_run(dataset, "unit_overview")

    @api.model
    def _ensure_dashboard_evidence(self, dataset):
        company = dataset.demo_company_id
        Workspace = self.env["fleetone.dashboard.workspace"].sudo().with_company(company)
        workspaces = Workspace.search([
            ("company_id", "in", [False, company.id]),
            ("code", "=", "DEMO-FLEET"),
        ])
        if len(workspaces) > 1:
            raise ValidationError(_("DEMO-FLEET Dashboard Workspace is ambiguous."))
        workspace = workspaces[:1]
        if not workspace:
            workspace = Workspace.create({
                "name": "Demo Fleet Operations",
                "code": "DEMO-FLEET",
                "company_id": company.id,
                "default_period": "last_90",
            })
        if workspace.company_id and workspace.company_id != company:
            raise ValidationError(_("DEMO-FLEET Dashboard Workspace belongs to another company."))
        if workspace.state == "archived":
            workspace.action_restore_draft()

        Tile = self.env["fleetone.dashboard.tile"].sudo().with_company(company)
        for sequence, (code, name, source_type) in enumerate(self.DEMO_DASHBOARD_TILE_CONTRACTS, 1):
            tiles = Tile.search([("workspace_id", "=", workspace.id), ("code", "=", code)])
            if len(tiles) > 1:
                raise ValidationError(_("Dashboard Tile identity %s is duplicated.") % code)
            if not tiles:
                Tile.create({
                    "workspace_id": workspace.id,
                    "name": name,
                    "code": code,
                    "sequence": sequence * 10,
                    "source_type": source_type,
                    "display_type": "number",
                    "unit_label": "Count",
                    "show_trend": True,
                    "show_target": False,
                    "threshold_direction": "none",
                })
        workspace.invalidate_recordset(["state", "tile_ids"] )
        if workspace.state == "draft":
            workspace.action_activate()
        workspace.action_refresh_now()
        workspace.invalidate_recordset(["state", "tile_ids", "refresh_run_ids", "metric_snapshot_ids"] )
        return workspace

    @api.model
    def _ensure_integration_evidence(self, dataset):
        company = dataset.demo_company_id
        Event = self.env["fleetone.integration.event"].sudo().with_company(company)
        vehicle = self._hero_vehicle(dataset, "A")
        existing = Event.search([
            ("company_id", "=", company.id), ("source_model", "=", "fleet.vehicle"),
            ("source_res_id", "=", vehicle.id), ("direction", "=", "outbound"),
        ], order="id desc", limit=1)
        if existing:
            return existing
        Provider = self.env["fleetone.integration.provider"].sudo().with_company(company)
        provider = Provider.search([("company_id", "=", company.id), ("code", "=", "DEMO")], limit=1)
        if not provider:
            provider = Provider.create({"name": "Demo External Integration", "code": "DEMO", "company_id": company.id, "provider_type": "other"})
        Channel = self.env["fleetone.integration.channel"].sudo().with_company(company)
        channel = Channel.search([("company_id", "=", company.id), ("code", "=", "DEMO-OUT")], limit=1)
        if not channel:
            channel = Channel.create({
                "name": "Demo Outbound Channel", "code": "DEMO-OUT", "company_id": company.id,
                "provider_id": provider.id, "direction": "outbound", "auth_type": "none",
                "run_as_user_id": self.env.user.id,
                "endpoint_url": "https://example.invalid/fleetone-demo", "allowed_host": "example.invalid",
            })
        if channel.state != "active":
            channel.action_activate()
        Profile = self.env["fleetone.integration.sync.profile"].sudo().with_company(company)
        profile = Profile.search([("company_id", "=", company.id), ("code", "=", "DEMO-VEHICLE")], limit=1)
        if not profile:
            profile = Profile.create({
                "name": "Demo Vehicle Outbound", "code": "DEMO-VEHICLE", "company_id": company.id,
                "channel_id": channel.id, "source_type": "vehicle",
            })
        if profile.state != "active":
            profile.action_activate()
        event, _created = Event._queue_outbound_record(profile, vehicle)
        if event.state in ("queued", "retry"):
            event.action_cancel()
        return event

    @api.model
    def _ensure_mobile_evidence(self, dataset):
        company = dataset.demo_company_id
        Sync = self.env["fleetone.mobile.sync"].sudo().with_company(company)
        existing = Sync.search([("company_id", "=", company.id), ("idempotency_key", "=", "DEMO-MOBILE-A001")], limit=1)
        if existing:
            return existing
        Device = self.env["fleetone.mobile.device"].sudo().with_company(company)
        device = Device.search([("company_id", "=", company.id), ("name", "=", "Demo Driver Device A")], limit=1)
        if not device:
            device = Device.create({"name": "Demo Driver Device A", "company_id": company.id, "user_id": self.env.user.id, "platform": "browser"})
        if device.state != "paired":
            raw = device._issue_pairing_code(minutes=10)
            device._consume_pairing_code(raw, self.env.user, device_uuid="DEMO-MOBILE-DEVICE-A001", user_agent="FleetOne Demo")
        Session = self.env["fleetone.mobile.session"].sudo().with_company(company)
        session = Session.search([("device_id", "=", device.id), ("state", "=", "active")], limit=1)
        if not session:
            result = Session._issue_for_device(device, user_agent="FleetOne Demo")
            session = Session.browse(result["session_id"])
        vehicle = self._hero_vehicle(dataset, "A")
        return Sync._enqueue(session, {
            "idempotency_key": "DEMO-MOBILE-A001", "operation": "meter_reading",
            "payload": {"vehicle_id": vehicle.id, "value": 100.0},
        })

    @api.model
    def _ensure_ai_evidence(self, dataset):
        company = dataset.demo_company_id
        vehicle = self._hero_vehicle(dataset, "F")
        Prediction = self.env["fleetone.ai.prediction"].sudo().with_company(company)
        existing = Prediction.search([("company_id", "=", company.id), ("vehicle_id", "=", vehicle.id), ("state", "=", "active")], order="id desc", limit=1)
        if existing:
            return existing
        Model = self.env["fleetone.ai.model.profile"].sudo().with_company(company)
        model = Model.search([("company_id", "=", company.id), ("state", "=", "production")], limit=1)
        if not model:
            model = Model.search([("company_id", "=", company.id), ("code", "=", "DEMO-FLEET-RISK")], limit=1)
            if not model:
                model = Model.create({"name": "Demo Fleet Risk", "code": "DEMO-FLEET-RISK", "version": "1.0", "company_id": company.id})
            if model.state == "draft":
                model.action_validate()
            if model.state == "validated":
                model.action_publish()
        return self.env["fleetone.ai.service"].sudo().with_company(company).score_vehicle(vehicle, model=model)

    @api.model
    def _run_owner_api(self, dataset, domain):
        """Run each custom owner workflow in the authoritative Demo-company context.

        Odoo 19 uses ``with_company`` / ``env.company`` for company-scoped owner
        execution; the deprecated ``force_company`` context key is intentionally
        forbidden.  Bind the complete owner call graph (preflight + mutation) to
        the same explicit Demo-company context while preserving the Dataset control
        company in ``allowed_company_ids`` for registry/security rules.
        """
        company = dataset.demo_company_id
        if not company:
            raise ValidationError(_("Enterprise Demo Company is required before owner-domain execution."))
        allowed_company_ids = self.env["fleetone.demo.company.scope"]._dataset_allowed_company_ids(dataset)
        runner = self.with_context(
            allowed_company_ids=allowed_company_ids,
        ).with_company(company)
        producers = {
            "component": runner._ensure_component_owner_evidence,
            "license_cert": runner._ensure_license_cert_evidence,
            "license": runner._ensure_vehicle_license_evidence,
            "documents": runner._ensure_document_evidence,
            "meter": runner._ensure_meter_evidence,
            "repair": runner._ensure_repair_evidence,
            "workshop": runner._ensure_workshop_evidence,
            "recall": runner._ensure_recall_evidence,
            "payroll_time": runner._ensure_payroll_evidence,
            "violation": runner._ensure_violation_evidence,
            "contract": runner._ensure_contract_evidence,
            "insurance": runner._ensure_insurance_evidence,
            "compliance": runner._ensure_compliance_evidence,
            "alerts": runner._ensure_alert_evidence,
            "reporting": runner._ensure_reporting_evidence,
            "dashboard": runner._ensure_dashboard_evidence,
            "integration": runner._ensure_integration_evidence,
            "mobile": runner._ensure_mobile_evidence,
            "ai_predictive": runner._ensure_ai_evidence,
        }
        producer = producers.get(domain)
        if producer:
            runner._ensure_domain_owner_sequences(dataset, domain)
            producer(dataset)
            return True
        if domain == "tracker" and "fleetone.tracker.unit" in self.env:
            self.env["fleetone.tracker.unit"].sudo().action_sync_missing_from_vehicle_master()
            return True
        if domain == "maintenance_history" and "fleetone.maintenance.history" in self.env:
            repair = runner._ensure_repair_evidence(dataset)
            if not repair:
                raise ValidationError(_("DEMO-REPAIR-A001 is required before Maintenance History synchronization."))
            histories = self.env["fleetone.maintenance.history"].sudo().sync_from_repair_orders(repair)
            history = self.env["fleetone.maintenance.history"].sudo().search([
                ("repair_order_id", "=", repair.id),
            ], limit=2)
            if len(history) != 1:
                raise ValidationError(_("Maintenance History must contain exactly one snapshot for DEMO-REPAIR-A001."))
            return True
        return False

    @api.model
    def execute_domain(self, dataset, spec, domain):
        dataset.ensure_one()
        before = self._owner_count(dataset, spec)
        if before:
            return {"created": 0, "reconciled": 0}

        created = 0
        reconciled = 0
        group = self.QUICK_GROUP.get(domain)
        if domain in {"fuel", "fluid", "transfer", "supplies", "tool_inventory", "tool"}:
            slice_created, slice_reconciled = self._run_quick_domain_slice(dataset, domain)
            created += slice_created
            reconciled += slice_reconciled
        elif group:
            created += self._run_quick_group(dataset, group)
        else:
            self._run_owner_api(dataset, domain)

        after = self._owner_count(dataset, spec)
        if not after:
            raise ValidationError(_(
                "Bounded Enterprise producer executed but owner evidence is still missing for %(domain)s (%(model)s). "
                "The requirement remains fail-closed; no scope was dropped.",
                domain=domain, model=spec.get("primary"),
            ))
        return {"created": int(created), "reconciled": int(reconciled)}

    @api.model
    def _reporting_gate_runs(self, dataset, gate):
        contract = self.REPORTING_GATE_CONTRACTS.get(gate)
        if not contract:
            raise ValidationError(_("Unknown Reporting sufficiency gate: %s") % gate)
        company = dataset.demo_company_id
        date_from, date_to = self._reporting_window(dataset)
        Run = self.env["fleetone.reporting.run"].sudo().with_company(company)
        notes = [self._reporting_run_note(code) for code in contract["codes"]]
        return Run.search([
            ("company_id", "=", company.id),
            ("date_from", "=", date_from),
            ("date_to", "=", date_to),
            ("notes", "in", notes),
        ])

    @api.model
    def reporting_metrics(self, dataset, spec):
        gate = (spec.get("key") or "").split(".", 1)[1] if (spec.get("key") or "").startswith("reporting.") else False
        contract = self.REPORTING_GATE_CONTRACTS.get(gate)
        if not contract or not dataset.demo_company_id:
            return {"existing": 0, "invalid": 1, "missing": 1, "duplicates": 0,
                    "message": "Reporting gate contract or Demo Company is unavailable."}
        runs = self._reporting_gate_runs(dataset, gate)
        expected_notes = {self._reporting_run_note(code) for code in contract["codes"]}
        duplicates = sum(max(len(runs.filtered(lambda r, note=note: r.notes == note)) - 1, 0) for note in expected_notes)
        done = runs.filtered(lambda run: run.state == "done")
        failed = runs.filtered(lambda run: run.state == "failed")
        current_lines = done.mapped("line_ids").filtered(lambda line: line.period_key == "current")
        total_lines = len(current_lines)
        exception_lines = len(current_lines.filtered(lambda line: line.is_exception))
        non_exception_lines = max(total_lines - exception_lines, 0)
        source_models = len(set(current_lines.mapped("source_model")))
        categories = len({value for value in current_lines.mapped("category") if value})
        stakeholders = len(
            {("vehicle", rid) for rid in current_lines.mapped("vehicle_id").ids}
            | {("driver", rid) for rid in current_lines.mapped("driver_id").ids}
            | {("partner", rid) for rid in current_lines.mapped("partner_id").ids}
        )
        problems = []
        if len(done) < int(contract.get("min_done", 1)):
            problems.append("done_runs=%s<%s" % (len(done), contract.get("min_done", 1)))
        if total_lines < int(contract.get("min_lines", 1)):
            problems.append("current_lines=%s<%s" % (total_lines, contract.get("min_lines", 1)))
        if exception_lines < int(contract.get("min_exceptions", 0)):
            problems.append("exceptions=%s<%s" % (exception_lines, contract.get("min_exceptions", 0)))
        if non_exception_lines < int(contract.get("min_non_exceptions", 0)):
            problems.append("non_exceptions=%s<%s" % (non_exception_lines, contract.get("min_non_exceptions", 0)))
        if source_models < int(contract.get("min_source_models", 0)):
            problems.append("source_models=%s<%s" % (source_models, contract.get("min_source_models", 0)))
        if categories < int(contract.get("min_categories", 0)):
            problems.append("categories=%s<%s" % (categories, contract.get("min_categories", 0)))
        if stakeholders < int(contract.get("min_stakeholders", 0)):
            problems.append("stakeholders=%s<%s" % (stakeholders, contract.get("min_stakeholders", 0)))
        if int(contract.get("min_kpis", 0)):
            KPI = self.env["fleetone.reporting.kpi"].sudo().with_company(dataset.demo_company_id)
            kpi_count = KPI.search_count([
                ("active", "=", True),
                ("company_id", "in", [False, dataset.demo_company_id.id]),
            ])
            if kpi_count < int(contract["min_kpis"]):
                problems.append("active_kpis=%s<%s" % (kpi_count, contract["min_kpis"]))
        if contract.get("dashboard"):
            Workspace = self.env["fleetone.dashboard.workspace"].sudo().with_company(dataset.demo_company_id)
            workspace = Workspace.search([
                ("company_id", "in", [False, dataset.demo_company_id.id]),
                ("code", "=", "DEMO-FLEET"), ("state", "=", "active"),
            ], limit=1)
            required_codes = {code for code, _name, _source in self.DEMO_DASHBOARD_TILE_CONTRACTS}
            if not workspace or not required_codes.issubset(set(workspace.tile_ids.filtered(lambda tile: tile.active).mapped("code"))):
                problems.append("dashboard_workspace_or_tiles")
            else:
                d_run = self.env["fleetone.dashboard.refresh.run"].sudo().with_company(dataset.demo_company_id).search([
                    ("workspace_id", "=", workspace.id), ("company_id", "=", dataset.demo_company_id.id), ("state", "=", "done"),
                ], order="started_at desc,id desc", limit=1)
                if not d_run or int(d_run.snapshot_count or 0) < len(required_codes):
                    problems.append("dashboard_refresh_snapshot")
        if failed:
            problems.append("failed_runs=%s" % len(failed))
        # Missing/insufficient owner evidence is executable READY work, not an
        # ambiguity block. Only duplicate deterministic evidence is invalid here.
        # A failed marked run is retried by execute_reporting_gate through owner API.
        invalid = int(bool(duplicates))
        return {
            "existing": 1 if not problems and not duplicates else 0,
            "invalid": invalid,
            "missing": 0 if not problems and not duplicates else 1,
            "duplicates": int(duplicates),
            "message": (
                "Reporting %s PASS: %s Done run(s), %s current line(s), %s exception(s), %s non-exception(s), %s source model(s), %s categories."
                % (gate, len(done), total_lines, exception_lines, non_exception_lines, source_models, categories)
                if not problems and not duplicates else
                "Reporting %s not sufficient: %s" % (gate, ", ".join(problems) or "duplicate deterministic evidence")
            ),
        }

    @api.model
    def execute_reporting_gate(self, dataset, spec, gate):
        contract = self.REPORTING_GATE_CONTRACTS.get(gate)
        if not contract:
            raise ValidationError(_("Unknown Reporting sufficiency gate: %s") % gate)
        before_ids = set(self._reporting_gate_runs(dataset, gate).ids)
        for code in contract["codes"]:
            self._ensure_reporting_run(dataset, code)
        if contract.get("dashboard"):
            self._ensure_dashboard_evidence(dataset)
        metrics = self.reporting_metrics(dataset, spec)
        if not metrics["existing"] or metrics["invalid"] or metrics["duplicates"]:
            raise ValidationError(_(
                "Reporting sufficiency gate %(gate)s remains fail-closed: %(message)s",
                gate=gate, message=metrics["message"],
            ))
        after_ids = set(self._reporting_gate_runs(dataset, gate).ids)
        return {"created": max(len(after_ids - before_ids), 0), "reconciled": 0}


