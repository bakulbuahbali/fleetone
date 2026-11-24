# -*- coding: utf-8 -*-
"""Single shared Model-by-Model / Bounded-Journey deterministic execution engine.

This engine is the only active generation orchestrator. Execute Current, Execute Next,
Generate Full, legacy action_generate(), and legacy Source Compatibility all converge
here. Existing deterministic generators remain bounded producer implementations only.
"""
import base64
import json
import logging
import re
import traceback
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .demo_internal import internal_context

_logger = logging.getLogger(__name__)


class FleetOneDemoJourneyEngine(models.AbstractModel):
    _name = "fleetone.demo.journey.engine"
    _description = "FleetOne Demo Shared Bounded Journey Execution Engine"

    CATALOG_VERSION = "2026.09.21.MBM3"

    QUICK_CATALOG = (
        dict(sequence=10, key="source.compatibility", name="Validate Source Contract",
             owner="fleetone_demo", primary="ir.module.module", deps=(), expected=1,
             handler="source_compatibility", validation="source_contract", reconcile="source_contract",
             reset="control_evidence", workflow="Non-mutating source/registry contract validation.",
             identity="Installed module/model/field/method/XMLID contracts.", prompt="Governing Migration §30"),
        dict(sequence=20, key="quick.foundation", name="Reusable Quick Foundation",
             owner="fleetone_base/fleetone_vehicle/fleetone_driver/stock", primary="fleetone.demo.foundation",
             deps=("source.compatibility",), expected=20, handler="quick_foundation",
             validation="foundation_binding", reconcile="foundation_binding",
             reset="reference_only_retained", workflow="Owner APIs build stable reusable Foundation.",
             identity="NLD-QUICK-FOUNDATION-V1 + 20 FOUNDATION/* logical keys.", prompt="Legacy Quick Foundation"),
        dict(sequence=30, key="quick.master.supplement", name="Quick Reset-Safe Masters",
             owner="fleetone_inventory/fleetone_fuel/fleetone_fluid/fleetone_tire/fleetone_pm/fleetone_tickler/fleetone_tool_inventory",
             primary="fleetone.demo.record", deps=("quick.foundation",), expected=23,
             evidence_step="quick.master.supplement", handler="quick_master",
             validation="registry_exact", reconcile="registry_exact",
             reset="owned_exact", workflow="Create only after exact empty/rebindable slot proof.",
             identity="23 deterministic registry logical keys.", prompt="Quick reset-safe supporting masters"),
        dict(sequence=40, key="quick.inventory.master", name="Inventory Masters",
             owner="fleetone_inventory", primary="fleetone.inventory.master",
             deps=("quick.master.supplement",), expected=6, evidence_step="quick.transaction.inventory",
             handler="quick_group:inventory", validation="registry_exact", reconcile="registry_exact",
             reset="owned_exact", workflow="Standard owner create.", identity="QUICK/INVENTORY/MASTER/01..06", prompt="Quick Inventory"),
        dict(sequence=50, key="quick.fuel_fluid", name="Fuel & Fluid",
             owner="fleetone_fuel/fleetone_fluid", primary="fleetone.fuel.ticket",
             dependent="fleetone.fluid.ticket", deps=("quick.inventory.master",), expected=3,
             evidence_step="quick.transaction.fuel_fluid", handler="quick_group:fuel_fluid",
             validation="registry_exact", reconcile="registry_exact", reset="owner_action_then_resettable",
             workflow="Fuel #1 Draft; Fuel #2 Validate; Fluid Validate through owner actions.",
             identity="NLD-Q-FUEL-01/02 + NLD-Q-FLUID-01", prompt="Quick Fuel/Fluid"),
        dict(sequence=60, key="quick.inventory_movement", name="Transfer & Supplies",
             owner="fleetone_transfer/fleetone_supplies", primary="fleetone.inventory.transfer",
             dependent="fleetone.supplies.tx", deps=("quick.fuel_fluid",), expected=2,
             evidence_step="quick.transaction.inventory_movement", handler="quick_group:inventory_movement",
             validation="registry_exact", reconcile="registry_exact", reset="owner_action_then_resettable",
             workflow="Draft-only owner documents.", identity="NLD-Q-TRF-01 + NLD-Q-SUP-01", prompt="Quick movement"),
        dict(sequence=70, key="quick.purchase", name="Purchase RFQ Aggregate",
             owner="fleetone_purchase/purchase", primary="purchase.order", dependent="purchase.order.line",
             deps=("quick.inventory_movement",), expected=2, evidence_step="quick.transaction.purchase",
             handler="quick_group:purchase", validation="registry_exact", reconcile="registry_exact",
             reset="owner_cancel_then_cascade", workflow="RFQ header + line aggregate; cancel before unlink.",
             identity="NLD-Q-RFQ-01 + owned line side effect", prompt="Quick Purchase"),
        dict(sequence=80, key="quick.tire", name="Tire Inventory",
             owner="fleetone_tire", primary="fleetone.tire", deps=("quick.purchase",), expected=4,
             evidence_step="quick.transaction.tire", handler="quick_group:tire",
             validation="registry_exact", reconcile="registry_exact", reset="owned_exact",
             workflow="Un-mounted inventory tires.", identity="NLDQTIRE000001..000004", prompt="Quick Tire"),
        dict(sequence=90, key="quick.pm", name="Preventive Maintenance Schedule",
             owner="fleetone_pm", primary="fleetone.vehicle.pm.schedule", deps=("quick.tire",), expected=1,
             evidence_step="quick.transaction.pm", handler="quick_group:pm",
             validation="registry_exact", reconcile="registry_exact", reset="owner_action_then_resettable",
             workflow="Owner PM schedule; protected completion evidence remains absent.",
             identity="QUICK/PM/SCHEDULE/01", prompt="Quick PM"),
        dict(sequence=100, key="quick.workshop", name="Workshop Site",
             owner="fleetone_workshop", primary="fleetone.workshop.site", deps=("quick.pm",), expected=1,
             evidence_step="quick.transaction.workshop", handler="quick_group:workshop",
             validation="registry_exact", reconcile="registry_exact", reset="owned_exact",
             workflow="Workshop uses retained Foundation workshop location.",
             identity="QUICK/WORKSHOP/SITE/01", prompt="Quick Workshop"),
        dict(sequence=110, key="quick.tickler", name="Tickler Aggregate",
             owner="fleetone_tickler", primary="fleetone.vehicle.tickler", dependent="fleetone.tickler.event",
             deps=("quick.workshop",), expected=2, evidence_step="quick.transaction.tickler",
             handler="quick_group:tickler", validation="registry_exact", reconcile="registry_exact",
             reset="cascade_resettable", workflow="Header + exact owner-created event.",
             identity="QUICK/TICKLER/01 + EVENT/CREATED", prompt="Quick Tickler"),
        dict(sequence=120, key="quick.tools", name="Tool Inventory & Assignment",
             owner="fleetone_tool_inventory/fleetone_tool", primary="fleetone.tool.inventory",
             dependent="fleetone.tool.event,fleetone.tool.assignment,fleetone.tool.assignment.event",
             deps=("quick.tickler",), expected=6, evidence_step="quick.transaction.tools",
             handler="quick_group:tools", validation="registry_exact", reconcile="registry_exact",
             reset="cascade_resettable", workflow="2 serialized tools + owner-created events + assignment aggregate.",
             identity="QUICK/TOOL/*", prompt="Quick Tools"),
        dict(sequence=130, key="quick.assignment", name="Fleet Assignment Aggregate",
             owner="fleetone_assignment", primary="fleetone.assignment", dependent="fleetone.assignment.history",
             deps=("quick.tools",), expected=2, evidence_step="quick.transaction.assignment",
             handler="quick_group:assignment", validation="registry_exact", reconcile="registry_exact",
             reset="cascade_resettable", workflow="Header-only assignment + exact created history.",
             identity="QUICK/ASSIGNMENT/01 + HISTORY/CREATED", prompt="Quick Assignment"),
        dict(sequence=140, key="quick.trip", name="Trip Aggregate",
             owner="fleetone_trip", primary="fleetone.trip", dependent="fleetone.trip.event",
             deps=("quick.assignment",), expected=2, evidence_step="quick.transaction.trip",
             handler="quick_group:trip", validation="registry_exact", reconcile="registry_exact",
             reset="cascade_resettable", workflow="Independent trip header + exact created event.",
             identity="QUICK/TRIP/01 + EVENT/CREATED", prompt="Quick Trip"),
        dict(sequence=150, key="final.validation", name="Final Dataset Validation",
             owner="fleetone_demo", primary="fleetone.demo.validation.line", deps=("quick.trip",),
             expected=1, handler="final_validation", validation="dataset_validation",
             reconcile="dataset_validation", reset="control_evidence",
             workflow="Full Quick acceptance, relations, semantics, reset-readiness and safety.",
             identity="Latest immutable validation token.", prompt="Final acceptance"),
    )

    ENTERPRISE_BASE = (
        dict(sequence=10, key="source.compatibility", name="Validate Source Contract",
             owner="fleetone_demo", primary="ir.module.module", deps=(), expected=1,
             handler="source_compatibility", validation="source_contract", reconcile="source_contract",
             reset="control_evidence", workflow="Non-mutating source/registry contract validation.",
             identity="Installed FleetOne #1-#40 runtime/source contract.", prompt="Governing Migration §30"),
        dict(sequence=20, key="enterprise.source.references", name="Source Foundation References",
             owner="fleetone_base/fleetone_cost/fleetone_vehicle", primary="fleetone.class.code",
             deps=("source.compatibility",), expected=7, handler="enterprise_refs",
             validation="enterprise_refs", reconcile="enterprise_refs", reset="reference_only",
             workflow="Reuse installed source masters; never duplicate them.",
             identity="Seven canonical XMLID references consumed by enterprise baseline.", prompt="Master/reference foundation"),
        dict(sequence=30, key="enterprise.company", name="Demo Company",
             owner="base/fleetone_base", primary="res.company", deps=("enterprise.source.references",),
             expected=1, evidence_step="master.company", handler="enterprise_stage:company",
             validation="registry_exact", reconcile="registry_exact", reset="reset_unsupported",
             workflow="Create reserved non-production Demo Company through safety service.",
             identity="COMPANY-NLD", prompt="Enterprise organization"),
        dict(sequence=40, key="enterprise.partners", name="Vendors, Customers & Insurer",
             owner="fleetone_vendor", primary="res.partner", deps=("enterprise.company",),
             expected=8, evidence_step="master.partners", handler="enterprise_stage:partners",
             validation="registry_exact", reconcile="registry_exact", reset="reset_unsupported",
             workflow="Company-bound fictional partners using example.invalid.",
             identity="8 named enterprise partner logical keys.", prompt="Enterprise vendor/customer master"),
        dict(sequence=50, key="enterprise.locations", name="Operational Locations",
             owner="fleetone_base", primary="fleetone.location", deps=("enterprise.partners",),
             expected=7, evidence_step="master.locations", handler="enterprise_stage:locations",
             validation="registry_exact", reconcile="registry_exact", reset="reset_unsupported",
             workflow="Operational yard/workshop/fuel/warehouse/customer-site master.",
             identity="LOC-NLD-*", prompt="Enterprise location master"),
        dict(sequence=60, key="enterprise.vehicle_models", name="Vehicle Brand & Models",
             owner="fleet/fleetone_vehicle", primary="fleet.vehicle.model", deps=("enterprise.locations",),
             expected=5, evidence_step="master.vehicle_models", handler="enterprise_stage:vehicle_models",
             validation="registry_exact", reconcile="registry_exact", reset="reset_unsupported",
             workflow="One brand + four deterministic models.",
             identity="BRAND-DEMOMOTORS + MODEL-*", prompt="Enterprise vehicle master"),
        dict(sequence=70, key="enterprise.people_drivers", name="Employees & Drivers",
             owner="fleetone_driver/hr/contacts", primary="fleetone.driver", deps=("enterprise.vehicle_models",),
             expected=24, evidence_step="master.people", handler="enterprise_stage:people",
             validation="registry_exact", reconcile="registry_exact", reset="reset_unsupported",
             workflow="Six partner/employee/driver/activation aggregates through owner action_activate().",
             identity="PARTNER-DRV/EMP-DRV/DRV/DRVHIST A-F", prompt="Enterprise workforce"),
        dict(sequence=80, key="enterprise.hero_units", name="Hero Units A-F",
             owner="fleetone_vehicle", primary="fleet.vehicle", deps=("enterprise.people_drivers",),
             expected=6, evidence_step="master.hero_units", handler="enterprise_stage:heroes",
             validation="registry_exact", reconcile="registry_exact", reset="reset_unsupported",
             workflow="Six Hero Units enter service through owner lifecycle.",
             identity="HERO-A..F", prompt="Enterprise Hero Units"),
    )

    DOMAIN_CATALOG = (
        ("component", "Components & Warranty", "fleetone_component", "fleetone.component.registry"),
        ("license_cert", "Driver License & Certification", "fleetone_license_cert", "fleetone.driver.certification"),
        ("license", "Vehicle License & Permit", "fleetone_license", "fleetone.vehicle.license"),
        ("documents", "Digital Documents", "fleetone_documents", "fleetone.document"),
        ("tracker", "Tracker & Movement History", "fleetone_tracker", "fleetone.tracker.unit"),
        ("meter", "Meter Continuity", "fleetone_meter", "fleetone.vehicle.meter.line"),
        ("inventory", "Inventory & Stock Depth", "fleetone_inventory", "fleetone.inventory.master"),
        ("fluid", "Fluid History", "fleetone_fluid", "fleetone.fluid.ticket"),
        ("fuel", "Fuel History & Exceptions", "fleetone_fuel", "fleetone.fuel.ticket"),
        ("transfer", "Inventory Transfers", "fleetone_transfer", "fleetone.inventory.transfer"),
        ("supplies", "Supplies Issues", "fleetone_supplies", "fleetone.supplies.tx"),
        ("purchase", "Purchasing History", "fleetone_purchase", "purchase.order"),
        ("tire", "Tire Lifecycle", "fleetone_tire", "fleetone.tire"),
        ("pm", "Preventive Maintenance", "fleetone_pm", "fleetone.vehicle.pm.schedule"),
        ("tickler", "Inspection & Tickler", "fleetone_tickler", "fleetone.vehicle.tickler"),
        ("repair", "Repair Orders", "fleetone_repair", "fleetone.repair.order"),
        ("workshop", "Workshop Execution", "fleetone_workshop", "fleetone.workshop.order"),
        ("maintenance_history", "Maintenance History", "fleetone_maintenance_history", "fleetone.maintenance.history"),
        ("recall", "Recall Campaign", "fleetone_recall", "fleetone.recall.campaign"),
        ("assignment", "Fleet Assignment", "fleetone_assignment", "fleetone.assignment"),
        ("trip", "Trip Operations", "fleetone_trip", "fleetone.trip"),
        ("payroll_time", "Payroll Time & Productivity", "fleetone_payroll_time", "fleetone.payroll.time.line"),
        ("violation", "Driver Violations", "fleetone_violation", "fleetone.driver.violation"),
        ("tool_inventory", "Tool Inventory", "fleetone_tool_inventory", "fleetone.tool.inventory"),
        ("tool", "Tool Assignment & Toolkit", "fleetone_tool", "fleetone.tool.assignment"),
        ("contract", "Contracts & SLA", "fleetone_contract", "fleetone.contract"),
        ("insurance", "Insurance & Claims", "fleetone_insurance", "fleetone.insurance.policy"),
        ("compliance", "Compliance Evidence", "fleetone_compliance", "fleetone.compliance.task"),
        ("alerts", "Alerts & Exceptions", "fleetone_alerts", "fleetone.alert.event"),
        ("reporting", "Enterprise Reporting Owner Evidence", "fleetone_reporting", "fleetone.reporting.run"),
        ("dashboard", "Dashboard & KPI Refresh", "fleetone_dashboard", "fleetone.dashboard.workspace"),
        ("integration", "Safe Integration Evidence", "fleetone_integration", "fleetone.integration.event"),
        ("mobile", "Safe Mobile Evidence", "fleetone_mobile", "fleetone.mobile.sync"),
        ("ai_predictive", "AI Predictive Evidence", "fleetone_ai_predictive", "fleetone.ai.prediction"),
    )

    EXPECTED_REGISTRY_KEYS = {
        "quick.master.supplement": (
            "QUICK/MASTER/STOCK-LOC/A", "QUICK/MASTER/STOCK-LOC/B",
            *tuple(f"QUICK/MASTER/PRODUCT/{i:02d}" for i in range(1, 7)),
            *tuple(f"QUICK/MASTER/PART/{i:02d}" for i in range(1, 7)),
            "QUICK/MASTER/FUEL-TYPE", "QUICK/MASTER/FLUID-TYPE",
            "QUICK/MASTER/TIRE-MANUFACTURER", "QUICK/MASTER/TIRE-DEFINITION",
            "QUICK/MASTER/TIRE-LOCATION", "QUICK/MASTER/PM-REPAIR-CODE",
            "QUICK/MASTER/TICKLER-CATEGORY", "QUICK/MASTER/TOOL-CATEGORY",
            "QUICK/MASTER/VENDOR",
        ),
        "quick.inventory.master": tuple(f"QUICK/INVENTORY/MASTER/{i:02d}" for i in range(1, 7)),
        "quick.fuel_fluid": ("QUICK/FUEL/TICKET/01", "QUICK/FUEL/TICKET/02", "QUICK/FLUID/TICKET/01"),
        "quick.inventory_movement": ("QUICK/TRANSFER/01", "QUICK/SUPPLIES/01"),
        "quick.purchase": ("QUICK/PURCHASE/RFQ/01", "QUICK/PURCHASE/RFQ/01/LINE/01"),
        "quick.tire": tuple(f"QUICK/TIRE/{i:02d}" for i in range(1, 5)),
        "quick.pm": ("QUICK/PM/SCHEDULE/01",),
        "quick.workshop": ("QUICK/WORKSHOP/SITE/01",),
        "quick.tickler": ("QUICK/TICKLER/01", "QUICK/TICKLER/01/EVENT/CREATED"),
        "quick.tools": (
            "QUICK/TOOL/INVENTORY/01", "QUICK/TOOL/INVENTORY/01/EVENT/CREATED",
            "QUICK/TOOL/INVENTORY/02", "QUICK/TOOL/INVENTORY/02/EVENT/CREATED",
            "QUICK/TOOL/ASSIGNMENT/01", "QUICK/TOOL/ASSIGNMENT/01/EVENT/CREATED",
        ),
        "quick.assignment": ("QUICK/ASSIGNMENT/01", "QUICK/ASSIGNMENT/01/HISTORY/CREATED"),
        "quick.trip": ("QUICK/TRIP/01", "QUICK/TRIP/01/EVENT/CREATED"),
        "enterprise.company": ("COMPANY-NLD",),
        "enterprise.partners": tuple(key for key, _name, _email, _kind in (
            ("VENDOR-PARTS", "", "", ""), ("VENDOR-FUEL", "", "", ""),
            ("VENDOR-REPAIR", "", "", ""), ("VENDOR-TIRE", "", "", ""),
            ("VENDOR-TELEM", "", "", ""), ("CUSTOMER-EAST", "", "", ""),
            ("CUSTOMER-WEST", "", "", ""), ("INSURER-DEMO", "", "", ""),
        )),
        "enterprise.locations": ("LOC-NLD-HO", "LOC-NLD-YARD", "LOC-NLD-WS", "LOC-NLD-FUEL", "LOC-NLD-WH", "LOC-NLD-CUST-E", "LOC-NLD-CUST-W"),
        "enterprise.vehicle_models": ("BRAND-DEMOMOTORS", "MODEL-HAULER-300", "MODEL-HAULER-420", "MODEL-TANKER-250", "MODEL-CARGO-220"),
        "enterprise.people_drivers": tuple(
            f"{prefix}-{letter}" for letter in "ABCDEF" for prefix in ("PARTNER-DRV", "EMP-DRV", "DRV", "DRVHIST")
        ),
        "enterprise.hero_units": tuple(f"HERO-{letter}" for letter in "ABCDEF"),
    }

    REPORTING_GATES = (
        ("l1_operational", "L1 Operational / Transaction"),
        ("l2_exception", "L2 Exception & Control"),
        ("l3_management", "L3 Management / Tactical"),
        ("l4_kpi", "L4 KPI / Performance"),
        ("l5_analytical", "L5 Analytical / Decision-Support"),
        ("l6_executive", "L6 Executive Dashboard / Scorecard"),
        ("l7_compliance", "L7 Compliance / Audit / Regulatory"),
        ("l8_stakeholder", "L8 Stakeholder / External"),
    )

    @api.model
    def _enterprise_catalog(self):
        specs = [dict(spec) for spec in self.ENTERPRISE_BASE]
        previous = specs[-1]["key"]
        seq = 90
        for short, title, owner, primary in self.DOMAIN_CATALOG:
            key = "domain." + short
            specs.append(dict(
                sequence=seq, key=key, name=title, owner=owner, primary=primary,
                deps=(previous,), expected=1, handler="enterprise_domain:%s" % short,
                validation="owner_contract", reconcile="owner_contract", reset="retained_or_owner_contract",
                workflow="Bounded Enterprise producer uses the actual owner model/API and reuses proven Quick producers where applicable.",
                identity="Deterministic owner evidence for domain.%s" % short,
                prompt="Authoritative FleetOne Demo Master Prompt / owner addon",
                implemented=True,
            ))
            previous = key
            seq += 10
        for short, title in self.REPORTING_GATES:
            key = "reporting." + short
            specs.append(dict(
                sequence=seq, key=key, name=title, owner="fleetone_reporting/fleetone_dashboard",
                primary="fleetone.reporting.run", deps=(previous,), expected=1,
                handler="reporting_gate:%s" % short, validation="reporting_sufficiency", reconcile="reporting_sufficiency",
                reset="retained_immutable",
                workflow="Reporting data sufficiency L1-L8 is a hard acceptance gate; evidence is source-derived and immutable.",
                identity="Source-derived reporting sufficiency evidence for %s." % short,
                prompt="Enterprise Reporting Data Sufficiency L1-L8",
                implemented=True,
            ))
            previous = key
            seq += 10
        specs.append(dict(
            sequence=seq, key="final.validation", name="Final Enterprise Dataset Validation",
            owner="fleetone_demo", primary="fleetone.demo.validation.line",
            deps=(previous,), expected=1, handler="final_validation",
            validation="dataset_validation", reconcile="dataset_validation",
            reset="control_evidence", workflow="Final full-path and reporting-sufficiency acceptance.",
            identity="Latest immutable validation token.", prompt="Final acceptance",
        ))
        return tuple(specs)

    @api.model
    def catalog_for(self, dataset):
        dataset.ensure_one()
        return self.QUICK_CATALOG if dataset.profile == "quick" else self._enterprise_catalog()

    @api.model
    def _notification(self, title, message, notification_type="info", sticky=False):
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": title,
                "message": message,
                "type": notification_type,
                "sticky": sticky,
            },
        }

    @api.model
    def _dataset_scope_pair(self, dataset):
        """Return this engine + Dataset in the explicit Dataset company scope.

        Reconciliation and journey validation read owner records that may belong to
        the Demo Company (notably the retained ``stock.warehouse`` Foundation
        anchor).  The web client may currently expose only the control company.
        Once a Demo Company exists, every Dataset-bound Journey read therefore uses
        the same least-privilege dual-company scope already proven by
        Validate/Reset/Rebuild.  No company is enrolled here and no sudo bypass is
        used.
        """
        dataset.ensure_one()
        marker = self.env.context.get("_fleetone_demo_journey_scope_dataset_id")
        if not dataset.demo_company_id:
            return self, dataset
        demo_company = dataset.demo_company_id
        control_company = dataset.control_company_id
        enabled_company_ids = set(self.env.companies.ids)
        already_scoped = (
            marker == dataset.id
            and self.env.company == demo_company
            and demo_company.id in enabled_company_ids
            and (not control_company or control_company.id in enabled_company_ids)
        )
        if already_scoped:
            return self, dataset
        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)
        scoped_scope = scope.with_context(_fleetone_demo_journey_scope_dataset_id=dataset.id)
        scoped_env = scoped_scope.env
        return self.with_env(scoped_env), dataset.with_env(scoped_env)

    @api.model
    def _scope_block(self, dataset, exc, journey_key=False):
        """Project company-scope failures into Journey evidence instead of an RPC traceback.

        Company/OU ambiguity is a Model-by-Model BLOCK condition.  Keep Source
        Compatibility independently validated, block the first affected Journey,
        and leave its dependants WAITING with an actionable diagnostic.
        """
        rows = self.ensure_catalog(dataset)
        self.env["fleetone.demo.compatibility.service"].run_preflight(dataset)
        spec_map = self._spec_map(dataset)
        source = rows.filtered(lambda rec: rec.journey_key == "source.compatibility")[:1]
        if source:
            self._apply_reconciled_row(source, spec_map[source.journey_key], self._source_metrics(dataset, spec_map[source.journey_key]))
        target = rows.filtered(lambda rec: rec.journey_key == journey_key)[:1] if journey_key else rows.filtered(lambda rec: rec.journey_key != "source.compatibility")[:1]
        if target:
            now = fields.Datetime.now()
            target.with_context(**internal_context()).write({
                "state": "blocked",
                "classification": "block",
                "invalid_count": 1,
                "last_validation_at": now,
                "last_message": "Dataset company scope blocked Journey reconciliation: %s" % exc,
                "last_error_model": target.primary_model or False,
                "last_error_business_key": target.business_key_contract or False,
                "last_error_operation": "activate_for_dataset/reconcile",
                "last_error_company": dataset.demo_company_id.display_name or dataset.control_company_id.display_name,
                "last_error_ou_branch": False,
                "last_error_dependency": target.prerequisite_keys or False,
                "last_exception_class": exc.__class__.__name__,
                "last_exception_message": str(exc),
                "last_error_at": now,
            })
            for later in rows.filtered(lambda rec: rec.sequence > target.sequence and rec.state != "pass"):
                later.with_context(**internal_context()).write({
                    "state": "waiting",
                    "classification": "not_checked",
                    "last_validation_at": now,
                    "last_message": "WAITING for Dataset company-scope blocker: %s" % target.journey_name,
                })
        rows.invalidate_recordset()
        passed = len(rows.filtered(lambda rec: rec.state == "pass"))
        first = rows.filtered(lambda rec: rec.state != "pass")[:1]
        detail = first.last_message if first else str(exc)
        return self._notification(
            _("FleetOne Demo Journey Reconciliation"),
            _("Existing dataset reconciled. %(passed)s/%(total)s journeys validated PASS. Next: %(next)s [%(state)s]. %(detail)s",
              passed=passed, total=len(rows),
              next=first.journey_name if first else _("None"),
              state=first.state.upper() if first else _("PASS"), detail=detail),
            "warning", True,
        )

    @api.model
    def _row_values(self, spec):
        return {
            "active_catalog": True,
            "catalog_version": self.CATALOG_VERSION,
            "sequence": spec["sequence"],
            "journey_key": spec["key"],
            "journey_name": spec["name"],
            "owner_addon": spec["owner"],
            "primary_model": spec.get("primary") or False,
            "dependent_models": spec.get("dependent") or False,
            "prerequisite_keys": ", ".join(spec.get("deps", ())) or False,
            "master_prompt_refs": spec.get("prompt") or False,
            "requirement_summary": spec.get("workflow") or False,
            "business_key_contract": spec.get("identity") or False,
            "company_scope_policy": "Dataset Demo Company + Control Company when Demo Company exists.",
            "generation_callable": spec.get("handler") or False,
            "validation_callable": spec.get("validation") or False,
            "reconciliation_callable": spec.get("reconcile") or False,
            "reset_ownership": spec.get("reset") or False,
            "workflow_policy": spec.get("workflow") or False,
            "idempotency_policy": "Resolve exact registry/business identity first; create only when expected slot is missing and safe.",
            "implementation_state": "implemented" if spec.get("implemented", True) else "pending",
            "expected_count": int(spec.get("expected", 0)),
        }

    @api.model
    def ensure_catalog(self, dataset):
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        Journey = self.env["fleetone.demo.journey"]
        specs = self.catalog_for(dataset)
        keys = {spec["key"] for spec in specs}
        existing = Journey.search([("dataset_id", "=", dataset.id)])
        for stale in existing.filtered(lambda row: row.journey_key not in keys or row.catalog_version != self.CATALOG_VERSION):
            if stale.journey_key not in keys:
                stale.with_context(**internal_context()).write({
                    "active_catalog": False,
                    "last_message": "Historical Journey Registry row retained after catalog migration.",
                })
        by_key = {row.journey_key: row for row in existing if row.journey_key in keys}
        for spec in specs:
            values = self._row_values(spec)
            row = by_key.get(spec["key"])
            if row:
                row.with_context(**internal_context()).write(values)
            else:
                values["dataset_id"] = dataset.id
                Journey.with_context(**internal_context()).create(values)
        return Journey.search([
            ("dataset_id", "=", dataset.id),
            ("active_catalog", "=", True),
        ], order="sequence,id")

    @api.model
    def _dependencies_pass(self, dataset, spec):
        deps = tuple(spec.get("deps", ()))
        if not deps:
            return True
        rows = self.env["fleetone.demo.journey"].search([
            ("dataset_id", "=", dataset.id),
            ("journey_key", "in", list(deps)),
            ("active_catalog", "=", True),
        ])
        return len(rows) == len(deps) and all(row.state == "pass" for row in rows)

    @api.model
    def _target_issues(self, rows):
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        issues = []
        for row in rows:
            if row.ownership_type == "reference_only":
                continue
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter:
                issues.append("missing_adapter:%s" % row.logical_demo_key)
                continue
            if adapter.get("model_name") != row.model_name:
                issues.append("adapter_model:%s" % row.logical_demo_key)
                continue
            if row.registry_state == "active" and not adapters._fleetone_demo_phase25_rebind_probe(row):
                issues.append("missing_target:%s" % row.logical_demo_key)
        return issues

    @api.model
    def _registry_metrics(self, dataset, spec):
        step = spec.get("evidence_step")
        expected = int(spec.get("expected", 0))
        if not step:
            return {
                "existing": 0, "invalid": 0, "missing": expected,
                "duplicates": 0, "message": False,
            }
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("generation_step", "=", step),
            ("registry_state", "=", "active"),
        ])
        issues = self._target_issues(rows)
        existing = len(rows)
        expected_keys = tuple(self.EXPECTED_REGISTRY_KEYS.get(spec.get("key"), ()))
        actual_keys = [row.logical_demo_key for row in rows]
        duplicate_keys = len(actual_keys) - len(set(actual_keys))
        missing_keys = sorted(set(expected_keys) - set(actual_keys)) if expected_keys else []
        unexpected_keys = sorted(set(actual_keys) - set(expected_keys)) if expected_keys else []
        if expected_keys and len(expected_keys) != expected:
            issues.append("expected_key_contract_cardinality:%s" % spec.get("key"))
        issues += ["unexpected_key:%s" % key for key in unexpected_keys]
        missing = max(len(missing_keys), max(expected - existing, 0))
        duplicates = max(duplicate_keys, max(existing - expected, 0))
        message_parts = list(issues)
        message_parts += ["missing_key:%s" % key for key in missing_keys]
        return {
            "existing": existing,
            "invalid": len(issues),
            "missing": missing,
            "duplicates": duplicates,
            "message": "; ".join(message_parts) if message_parts else False,
        }

    @api.model
    def _quick_foundation_metrics(self, dataset, spec):
        expected = int(spec["expected"])
        if not dataset.foundation_id:
            return dict(existing=0, invalid=0, missing=expected, duplicates=0,
                        message="Reusable Foundation is not bound yet.")
        try:
            self.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)
        except (ValidationError, AccessError) as exc:
            return dict(existing=0, invalid=1, missing=expected, duplicates=0, message=str(exc))
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("ownership_type", "=", "reference_only"),
            ("registry_state", "=", "active"),
            ("generation_step", "=", "foundation.bind"),
        ])
        existing = len(rows)
        return dict(
            existing=existing,
            invalid=0 if existing == expected else 1,
            missing=max(expected-existing, 0),
            duplicates=max(existing-expected, 0),
            message=False if existing == expected else "Foundation reference cardinality drift.",
        )

    @api.model
    def _enterprise_refs_metrics(self, dataset, spec):
        try:
            refs = self.env["fleetone.demo.enterprise.profile"]._source_refs()
            existing = len(refs)
            return dict(existing=existing, invalid=0, missing=max(spec["expected"]-existing, 0),
                        duplicates=0, message=False)
        except Exception as exc:
            return dict(existing=0, invalid=1, missing=spec["expected"], duplicates=0,
                        message=str(exc))

    @api.model
    def _source_metrics(self, dataset, spec):
        issues = self.env["fleetone.demo.compatibility.service"].source_contract_issues(dataset)
        return dict(
            existing=0 if issues else 1,
            invalid=len(issues),
            missing=1 if issues else 0,
            duplicates=0,
            message=", ".join(issues) if issues else "Source contract compatible.",
        )

    @api.model
    def _final_validation_metrics(self, dataset, spec):
        """Final validation is retryable; historical failure evidence cannot deadlock it.

        Before execution, any non-PASS prior validation is represented as MISSING/READY
        so the final handler can run again after upstream Journey recovery.  Only the
        post-execution metrics pass (explicit context flag) may project fresh blocking
        validation evidence to BLOCKED.
        """
        passed = dataset.validation_status == "pass" and dataset.state == "ready"
        post_execution = bool(self.env.context.get("_fleetone_demo_final_post_execution"))
        invalid = 0
        if post_execution and not passed:
            invalid = int(dataset.validation_fail_count or dataset.validation_blocking_gap_count or 0)
        return dict(
            existing=1 if passed else 0,
            invalid=invalid,
            missing=0 if passed else 1,
            duplicates=0,
            message=(
                dataset.readiness_summary
                if passed or post_execution
                else (
                    "Previous final-validation evidence is retained for audit; "
                    "Final Enterprise Dataset Validation is retryable against current Journey reality."
                )
            ),
        )


    @api.model
    def _enterprise_domain_metrics(self, dataset, spec):
        return self.env["fleetone.demo.enterprise.journey.producer"].metrics(dataset, spec)

    @api.model
    def _reporting_gate_metrics(self, dataset, spec):
        return self.env["fleetone.demo.enterprise.journey.producer"].reporting_metrics(dataset, spec)

    @api.model
    def _metrics(self, dataset, spec):
        key = spec["key"]
        if key == "source.compatibility":
            return self._source_metrics(dataset, spec)
        if key == "quick.foundation":
            return self._quick_foundation_metrics(dataset, spec)
        if key == "enterprise.source.references":
            return self._enterprise_refs_metrics(dataset, spec)
        if key == "final.validation":
            return self._final_validation_metrics(dataset, spec)
        if key.startswith("domain."):
            return self._enterprise_domain_metrics(dataset, spec)
        if key.startswith("reporting."):
            return self._reporting_gate_metrics(dataset, spec)
        return self._registry_metrics(dataset, spec)

    @api.model
    def _state_from_metrics(self, dataset, spec, metrics):
        if not self._dependencies_pass(dataset, spec):
            return "waiting", "not_checked"
        if not spec.get("implemented", True):
            return "blocked", "block"
        if metrics["duplicates"] or metrics["invalid"]:
            return "blocked", "block"
        expected = int(spec.get("expected", 0))
        if expected == 0:
            return "ready", "missing"
        if metrics["existing"] == expected and metrics["missing"] == 0:
            return "pass", "adopt"
        if metrics["existing"] == 0:
            return "ready", "missing"
        return "partial", "reconcile"

    @api.model
    def _spec_map(self, dataset):
        return {spec["key"]: spec for spec in self.catalog_for(dataset)}

    @api.model
    def _apply_reconciled_row(self, row, spec, metrics):
        state, classification = self._state_from_metrics(row.dataset_id, spec, metrics)
        message = metrics.get("message")
        if state == "blocked" and not spec.get("implemented", True):
            message = (
                "Bounded producer is not implemented yet. Requirement remains registered and "
                "fail-closed; no scope is silently dropped."
            )
        effective_classification = (
            "reconcile"
            if state == "pass" and row.reconciled_count
            else ("created" if state == "pass" and row.created_count else classification)
        )
        adopted_count = (
            max(metrics["existing"] - row.created_count - row.reconciled_count, 0)
            if state == "pass" else 0
        )
        now = fields.Datetime.now()
        values = {
            "state": state,
            "classification": effective_classification,
            "existing_count": metrics["existing"],
            "adopted_count": adopted_count,
            "invalid_count": metrics["invalid"],
            "missing_count": metrics["missing"],
            "duplicate_count": metrics["duplicates"],
            "last_validation_at": now,
            "last_message": message or (
                "Validated against current database reality." if state == "pass"
                else "Journey requires execution."
            ),
        }
        if state == "blocked":
            block_message = values["last_message"]
            values.update({
                "last_error_model": row.primary_model or False,
                "last_error_business_key": row.business_key_contract or False,
                "last_error_operation": row.reconciliation_callable or "reconcile",
                "last_error_company": row.dataset_id.demo_company_id.display_name or row.dataset_id.control_company_id.display_name,
                "last_error_ou_branch": False,
                "last_error_dependency": row.prerequisite_keys or False,
                "last_exception_class": "ReconciliationBlocked",
                "last_exception_message": block_message,
                "last_error_at": now,
            })
        elif state != "failed":
            values.update({
                "last_error_model": False,
                "last_error_business_key": False,
                "last_error_operation": False,
                "last_error_company": False,
                "last_error_ou_branch": False,
                "last_error_dependency": False,
                "last_exception_class": False,
                "last_exception_message": False,
                "last_error_at": False,
            })
        row.with_context(**internal_context()).write(values)
        return row

    @api.model
    def _refresh_progress_chain(self, dataset, rows=None, after_sequence=0):
        """Reconstruct Journey state in dependency order from current database reality.

        This is intentionally shared by explicit Reconcile and post-execution state
        propagation. A Journey that has just become PASS must immediately unlock
        downstream Journeys in the same request; the operator must not need a second
        Reconcile click merely to turn stale WAITING rows into PASS/READY/PARTIAL/
        BLOCKED according to actual data.
        """
        dataset.ensure_one()
        rows = rows or self.ensure_catalog(dataset)
        spec_map = self._spec_map(dataset)
        for row in rows.sorted(lambda rec: (rec.sequence, rec.id)):
            if row.sequence <= after_sequence:
                continue
            spec = spec_map[row.journey_key]
            metrics = self._metrics(dataset, spec)
            self._apply_reconciled_row(row, spec, metrics)
        rows.invalidate_recordset()
        return rows

    @api.model
    def _repair_stale_failed_controller_state(self, dataset, rows):
        """Repair only stale Dataset FAILED residue after bounded Journey recovery.

        Current Journey + validation evidence is authoritative. A historical
        JOURNEY/<key> failure may be cleared only when that Journey is now PASS,
        no active Journey remains BLOCKED/FAILED, and no blocking final-validation
        evidence remains. Real validation failures are never masked.
        """
        dataset.ensure_one()
        dataset.invalidate_recordset([
            "state", "failure_step", "failure_message", "validation_status",
            "validation_fail_count", "validation_blocking_gap_count",
            "readiness_status", "readiness_summary",
        ])
        if dataset.state != "failed":
            return False

        active_failures = rows.filtered(lambda row: row.state in ("blocked", "failed"))
        if active_failures:
            return False

        failure_step = (dataset.failure_step or "").strip()
        if failure_step.startswith("VALIDATE/"):
            return False
        if int(dataset.validation_fail_count or 0) or int(dataset.validation_blocking_gap_count or 0):
            return False
        if failure_step.startswith("JOURNEY/"):
            failed_key = failure_step.split("/", 1)[1]
            recovered = rows.filtered(lambda row: row.journey_key == failed_key)[:1]
            if recovered and recovered.state != "pass":
                return False
        elif failure_step:
            return False

        has_payload = bool(dataset.demo_company_id or dataset.foundation_id)
        if not has_payload:
            has_payload = bool(self.env["fleetone.demo.record"].search_count([
                ("dataset_id", "=", dataset.id),
                ("registry_state", "=", "active"),
            ]))
        if not has_payload:
            return False

        values = {
            "state": "generated",
            "failure_step": False,
            "failure_message": False,
        }
        # A stale scalar `failed` with zero blocking validation evidence is not PASS.
        # Return it to Not Validated so final acceptance must be run explicitly.
        if dataset.validation_status == "failed":
            values.update({
                "validation_status": "not_validated",
                "readiness_status": "not_run",
                "readiness_summary": (
                    "Journey graph recovered from a historical failure; run Validate Dataset for final acceptance."
                ),
            })

        operation_ctx = dict(
            internal_context(),
            _fleetone_demo_operation_internal=True,
        )
        dataset.with_context(**operation_ctx).write(values)
        dataset.invalidate_recordset([
            "state", "failure_step", "failure_message", "validation_status",
            "readiness_status", "readiness_summary",
        ])
        return True

    @api.model
    def reconcile(self, dataset):
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        try:
            scoped_service, scoped_dataset = self._dataset_scope_pair(dataset)
        except (AccessError, ValidationError) as exc:
            return self._scope_block(dataset, exc)
        if scoped_service.env.context.get("_fleetone_demo_journey_scope_dataset_id") == dataset.id and self.env.context.get("_fleetone_demo_journey_scope_dataset_id") != dataset.id:
            return scoped_service.reconcile(scoped_dataset)

        rows = self.ensure_catalog(dataset)
        # Compatibility is always refreshed first; it is source/control evidence only.
        self.env["fleetone.demo.compatibility.service"].run_preflight(dataset)
        rows = self._refresh_progress_chain(dataset, rows=rows)
        self._repair_stale_failed_controller_state(dataset, rows)
        passed = len(rows.filtered(lambda row: row.state == "pass"))
        first = rows.filtered(lambda row: row.state != "pass")[:1]
        next_text = (" Next: %s [%s]." % (first.journey_name, first.state.upper())) if first else " Dataset journey graph complete."
        detail = (" Diagnostic: %s" % first.last_message) if first and first.state in ("blocked", "failed", "partial") and first.last_message else ""
        message = _(
            "Existing dataset reconciled. %(passed)s/%(total)s journeys validated PASS.%(next)s%(detail)s",
            passed=passed, total=len(rows), next=next_text, detail=detail,
        )
        return self._notification(
            _("FleetOne Demo Journey Reconciliation"),
            message,
            "success" if passed == len(rows) else "warning",
            sticky=bool(first and first.state in ("blocked", "failed")),
        )

    @api.model
    def validate_source_contract(self, dataset):
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        self.ensure_catalog(dataset)
        action = self.env["fleetone.demo.compatibility.service"].run_preflight(dataset)
        row = self.env["fleetone.demo.journey"].search([
            ("dataset_id", "=", dataset.id),
            ("journey_key", "=", "source.compatibility"),
            ("active_catalog", "=", True),
        ], limit=1)
        if row:
            spec = self._spec_map(dataset)["source.compatibility"]
            self._apply_reconciled_row(row, spec, self._source_metrics(dataset, spec))
        return action

    @api.model
    def _quick_context(self, dataset):
        """Return one shared bounded transaction context for Quick or Enterprise.

        Quick owns Foundation/Master creation through explicit Journeys 20/30.
        Enterprise bounded domains may reuse the proven Quick transaction payloads,
        but must enter through the controlled Dataset-aware Foundation bootstrap and
        must resolve/adopt the complete support-master set without duplicating it.
        """
        clock = self.env["fleetone.demo.clock"].for_dataset(dataset)
        foundation_service = self.env["fleetone.demo.foundation.service"]
        foundation = foundation_service.bootstrap_for_dataset(dataset, clock)
        scope = self.env["fleetone.demo.company.scope"].activate_for_generation(foundation.company_id)
        scoped_dataset = dataset.with_env(scope.env)
        scoped_clock = clock.with_env(scope.env)
        foundation = foundation.with_env(scope.env)
        master_service = scope.env["fleetone.demo.quick.master.generator"]
        if scoped_dataset.profile == "quick":
            master = master_service.resolve_quick_master_supplement(
                scoped_dataset, scoped_clock, foundation
            )
        else:
            master = master_service.ensure_enterprise_support_master_supplement(
                scoped_dataset, scoped_clock, foundation
            )
        prerequisites = scope.env["fleetone.demo.quick.composite"]._build_prerequisites(
            scoped_dataset, scoped_clock, master
        )
        return scope.env, scoped_dataset, scoped_clock, foundation, master, prerequisites

    @api.model
    def _execute_handler(self, dataset, spec):
        handler = spec.get("handler") or ""
        if handler == "source_compatibility":
            self.env["fleetone.demo.compatibility.service"].assert_compatible(dataset)
            return {"created": 0}
        if handler == "quick_foundation":
            clock = self.env["fleetone.demo.clock"].for_dataset(dataset)
            foundation = self.env["fleetone.demo.foundation.service"].bootstrap_for_quick(dataset, clock)
            self.env["fleetone.demo.foundation.service"].assert_dataset_binding(
                dataset.with_env(foundation.env)
            )
            return {"created": 0}
        if handler == "quick_master":
            clock = self.env["fleetone.demo.clock"].for_dataset(dataset)
            foundation = self.env["fleetone.demo.foundation.service"].bootstrap_for_quick(dataset, clock)
            scope = self.env["fleetone.demo.company.scope"].activate_for_generation(foundation.company_id)
            scoped_dataset = dataset.with_env(scope.env)
            scoped_clock = clock.with_env(scope.env)
            foundation = foundation.with_env(scope.env)
            service = scope.env["fleetone.demo.quick.master.generator"]
            active = scope.env["fleetone.demo.record"].search_count([
                ("dataset_id", "=", dataset.id),
                ("generation_step", "=", "quick.master.supplement"),
                ("registry_state", "=", "active"),
            ])
            if active:
                if active != spec["expected"]:
                    raise ValidationError(_("Quick master supplement is PARTIAL and cannot be auto-completed safely."))
                service.resolve_quick_master_supplement(scoped_dataset, scoped_clock, foundation)
                return {"created": 0}
            service.generate_quick_master_supplement(scoped_dataset, scoped_clock, foundation)
            return {"created": spec["expected"]}
        if handler.startswith("quick_group:"):
            group = handler.split(":", 1)[1]
            env, scoped_dataset, clock, foundation, master, prerequisites = self._quick_context(dataset)
            created = env["fleetone.demo.quick.transaction.generator"].generate_quick_group(
                scoped_dataset, clock, group, prerequisites
            )
            return {"created": int(created or 0)}
        if handler == "enterprise_refs":
            self.env["fleetone.demo.enterprise.profile"]._source_refs()
            return {"created": 0}
        if handler.startswith("enterprise_stage:"):
            stage = handler.split(":", 1)[1]
            clock = self.env["fleetone.demo.clock"].for_dataset(dataset)
            result = self.env["fleetone.demo.enterprise.profile"].generate_enterprise_stage(
                dataset, clock, stage
            )
            return {
                "created": int(result.get("created", 0)),
                "reconciled": int(result.get("reconciled", 0)),
            }
        if handler.startswith("enterprise_domain:"):
            domain = handler.split(":", 1)[1]
            return self.env["fleetone.demo.enterprise.journey.producer"].execute_domain(dataset, spec, domain)
        if handler.startswith("reporting_gate:"):
            gate = handler.split(":", 1)[1]
            return self.env["fleetone.demo.enterprise.journey.producer"].execute_reporting_gate(dataset, spec, gate)
        if handler == "final_validation":
            return self.env["fleetone.demo.validation.service"].validate_dataset(dataset)
        raise ValidationError(_("Unknown bounded Journey handler: %s") % handler)

    @api.model
    def _clear_error(self, row):
        row.with_context(**internal_context()).write({
            "last_error_model": False,
            "last_error_business_key": False,
            "last_error_operation": False,
            "last_error_company": False,
            "last_error_ou_branch": False,
            "last_error_dependency": False,
            "last_exception_class": False,
            "last_exception_message": False,
            "last_error_traceback": False,
            "last_error_at": False,
        })

    @api.model
    def _record_failure(self, row, exc):
        dataset = row.dataset_id
        row.with_context(**internal_context()).write({
            "state": "failed",
            "classification": "block",
            "last_execution_at": fields.Datetime.now(),
            "last_validation_at": fields.Datetime.now(),
            "last_message": str(exc),
            "last_error_model": row.primary_model or False,
            "last_error_business_key": row.business_key_contract or False,
            "last_error_operation": row.generation_callable or "execute_journey",
            "last_error_company": dataset.demo_company_id.display_name or dataset.control_company_id.display_name,
            "last_error_ou_branch": False,
            "last_error_dependency": row.prerequisite_keys or False,
            "last_exception_class": exc.__class__.__name__,
            "last_exception_message": str(exc),
            "last_error_traceback": traceback.format_exc(),
            "last_error_at": fields.Datetime.now(),
        })

    @api.model
    def execute_selected(self, journey):
        journey.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        return self.execute_key(journey.dataset_id, journey.journey_key)

    @api.model
    def execute_key(self, dataset, journey_key):
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        if journey_key != "source.compatibility":
            try:
                scoped_service, scoped_dataset = self._dataset_scope_pair(dataset)
            except (AccessError, ValidationError) as exc:
                return self._scope_block(dataset, exc, journey_key=journey_key)
            if scoped_service.env.context.get("_fleetone_demo_journey_scope_dataset_id") == dataset.id and self.env.context.get("_fleetone_demo_journey_scope_dataset_id") != dataset.id:
                return scoped_service.execute_key(scoped_dataset, journey_key)

        rows = self.ensure_catalog(dataset)
        spec_map = self._spec_map(dataset)
        spec = spec_map.get(journey_key)
        if not spec:
            return self._notification(_("FleetOne Demo Journey"), _("Journey is not in the active catalog."), "danger", True)
        row = rows.filtered(lambda rec: rec.journey_key == journey_key)[:1]
        if not row:
            return self._notification(_("FleetOne Demo Journey"), _("Journey evidence row is missing."), "danger", True)

        # Refresh current reality before deciding whether execution is needed.
        self._apply_reconciled_row(row, spec, self._metrics(dataset, spec))
        if row.state == "pass":
            return self._notification(
                _("FleetOne Demo Journey"),
                _("%s already PASS; no duplicate was created.") % row.journey_name,
                "success",
            )
        if row.state == "waiting":
            return self._notification(
                _("FleetOne Demo Journey"),
                _("%s is WAITING for prerequisite journeys.") % row.journey_name,
                "warning",
                True,
            )
        if row.state == "blocked":
            return self._notification(
                _("FleetOne Demo Journey"),
                row.last_message or _("%s is BLOCKED.") % row.journey_name,
                "danger",
                True,
            )
        if row.state == "partial":
            row.with_context(**internal_context()).write({
                "state": "blocked",
                "classification": "reconcile",
                "last_message": _(
                    "PARTIAL payload detected. Automatic completion is refused because ownership/business identity must be reconciled first."
                ),
            })
            return self._notification(
                _("FleetOne Demo Journey"),
                _("%s is PARTIAL and was fail-closed to BLOCKED for explicit reconciliation.") % row.journey_name,
                "danger",
                True,
            )

        if spec.get("handler") not in ("source_compatibility", "enterprise_refs", "final_validation"):
            self.env["fleetone.demo.safety"].require_generation_authority()

        row.with_context(**internal_context()).write({
            "state": "running",
            "classification": "missing",
            "last_execution_at": fields.Datetime.now(),
            "last_message": _("Journey execution started."),
            "created_count": 0,
            "reconciled_count": 0,
        })
        self._clear_error(row)

        try:
            if spec.get("handler") == "final_validation":
                result = self._execute_handler(dataset, spec)
            else:
                def payload(runtime_env, journal):
                    return runtime_env["fleetone.demo.journey.engine"]._execute_handler(
                        dataset.with_env(runtime_env), spec
                    )
                # A successful bounded Journey is generation progress, not a
                # preservation request for a stale controller lifecycle.  In
                # particular, a retry after an earlier Journey failure must
                # leave Dataset.state=generated so the header cannot remain
                # FAILED while the Journey graph has already advanced.
                result = self.env["fleetone.demo.operation.runtime"].run_atomic_payload(
                    dataset,
                    "journey:%s" % journey_key,
                    payload,
                    "generated",
                )
            created = int((result or {}).get("created", 0)) if isinstance(result, dict) else 0
            reconciled = int((result or {}).get("reconciled", 0)) if isinstance(result, dict) else 0
        except Exception as exc:
            # Preserve the bounded UI failure contract, but emit the full Python
            # traceback to odoo.log so the next runtime defect can be traced to
            # the exact call edge without weakening fail-closed journey behavior.
            _logger.exception(
                "FleetOne Demo journey %s (%s) failed during shared-engine execution",
                journey_key,
                row.journey_name,
            )
            self._record_failure(row, exc)
            return self._notification(
                _("FleetOne Demo Journey FAILED"),
                _("%(journey)s — %(error)s", journey=row.journey_name, error=str(exc)),
                "danger",
                True,
            )

        # Persist this execution's creation count before validation so ADOPTED vs
        # CREATED metrics are computed from the same request, not one Reconcile later.
        row.with_context(**internal_context()).write({
            "created_count": created,
            "reconciled_count": reconciled,
        })
        metrics_service = (
            self.with_context(_fleetone_demo_final_post_execution=True)
            if spec.get("handler") == "final_validation" else self
        )
        metrics = metrics_service._metrics(dataset, spec)
        self._apply_reconciled_row(row, spec, metrics)
        row.with_context(**internal_context()).write({
            "classification": "created" if created and row.state == "pass" else row.classification,
            "last_execution_at": fields.Datetime.now(),
            "last_message": (
                _("Journey PASS. Created %(created)s; Reconciled %(reconciled)s; Existing %(existing)s; Missing %(missing)s; Duplicate %(duplicates)s.",
                  created=created, reconciled=reconciled, existing=metrics["existing"],
                  missing=metrics["missing"], duplicates=metrics["duplicates"])
                if row.state == "pass"
                else (row.last_message or _("Journey did not validate PASS."))
            ),
        })
        if row.state != "pass":
            return self._notification(
                _("FleetOne Demo Journey"),
                _("%s finished but did not validate PASS.") % row.journey_name,
                "warning",
                True,
            )

        # HARD Model-by-Model contract: after a Journey becomes PASS, immediately
        # re-evaluate every downstream Journey in dependency order. Existing valid
        # legacy payloads are ADOPTED/PASS, the first missing Journey becomes READY,
        # and later dependants remain WAITING. This removes stale WAITING UI states.
        rows = self._refresh_progress_chain(
            dataset,
            rows=rows,
            after_sequence=row.sequence,
        )
        first = rows.filtered(lambda rec: rec.state != "pass")[:1]
        if first:
            message = _(
                "%(journey)s validated PASS. Next: %(next)s [%(state)s].",
                journey=row.journey_name,
                next=first.journey_name,
                state=first.state.upper(),
            )
        else:
            message = _(
                "%(journey)s validated PASS. All %(total)s active Journeys are PASS.",
                journey=row.journey_name,
                total=len(rows),
            )
        return self._notification(
            _("FleetOne Demo Journey PASS"),
            message,
            "success",
        )

    @api.model
    def _first_non_pass(self, dataset):
        rows = self.ensure_catalog(dataset)
        return rows.filtered(lambda row: row.state != "pass")[:1]

    @api.model
    def execute_current(self, dataset):
        dataset.ensure_one()
        self.reconcile(dataset)
        current = self._first_non_pass(dataset)
        if not current:
            return self._notification(_("FleetOne Demo"), _("All active journeys already PASS."), "success")
        return self.execute_key(dataset, current.journey_key)

    @api.model
    def execute_next(self, dataset):
        dataset.ensure_one()
        self.reconcile(dataset)
        current = self._first_non_pass(dataset)
        if not current:
            return self._notification(_("FleetOne Demo"), _("All active journeys already PASS."), "success")
        return self.execute_key(dataset, current.journey_key)

    @api.model
    def _batch_journey_snapshot(self, row):
        row.ensure_one()
        return {
            "sequence": row.sequence,
            "journey_key": row.journey_key,
            "journey_name": row.journey_name,
            "primary_model": row.primary_model or False,
            "state": row.state,
            "classification": row.classification,
            "expected": row.expected_count,
            "existing": row.existing_count,
            "adopted": row.adopted_count,
            "created": row.created_count,
            "reconciled": row.reconciled_count,
            "invalid": row.invalid_count,
            "missing": row.missing_count,
            "duplicates": row.duplicate_count,
            "last_message": row.last_message or False,
            "error": {
                "model": row.last_error_model or False,
                "business_key": row.last_error_business_key or False,
                "operation": row.last_error_operation or False,
                "company": row.last_error_company or False,
                "ou_branch": row.last_error_ou_branch or False,
                "dependency": row.last_error_dependency or False,
                "exception_class": row.last_exception_class or False,
                "exception_message": row.last_exception_message or False,
                "timestamp": fields.Datetime.to_string(row.last_error_at) if row.last_error_at else False,
                "traceback": row.last_error_traceback or False,
            },
        }

    @api.model
    def _save_batch_diagnostic(self, dataset, payload, *, limit, executed, passed, result, summary):
        dataset.ensure_one()
        stamp = fields.Datetime.now()
        stamp_text = fields.Datetime.to_string(stamp)
        safe_code = re.sub(r"[^A-Za-z0-9_.-]+", "_", dataset.code or "fleetone-demo")
        filename = "%s_execute_next_%s_%s.json" % (
            safe_code,
            limit,
            stamp_text.replace("-", "").replace(":", "").replace(" ", "T"),
        )
        body = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
        # Diagnostic evidence is created under the same authorized Demo operator
        # context.  The batch orchestrator never elevates access and never bypasses
        # Dataset company/security rules.
        attachment = self.env["ir.attachment"].create({
            "name": filename,
            "type": "binary",
            "datas": base64.b64encode(body),
            "mimetype": "application/json",
            "res_model": "fleetone.demo.dataset",
            "res_id": dataset.id,
            "description": "FleetOne Demo Execute Next %s bounded diagnostic" % limit,
        })
        dataset.with_context(**internal_context()).write({
            "last_batch_run_at": stamp,
            "last_batch_limit": int(limit),
            "last_batch_executed_count": int(executed),
            "last_batch_pass_count": int(passed),
            "last_batch_result": result,
            "last_batch_summary": summary,
            "last_batch_diagnostic_attachment_id": attachment.id,
        })
        return attachment

    @api.model
    def execute_next_batch(self, dataset, limit=10):
        """Execute up to ``limit`` consecutive Journeys through execute_key().

        The batch is deliberately fail-closed: the first READY/PARTIAL/BLOCKED/
        FAILED Journey that does not validate PASS stops the batch.  It never
        skips a broken Journey and never uses a second producer path.
        """
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_control_authority()
        limit = int(limit or 0)
        if limit < 1 or limit > 50:
            raise ValidationError(_("Execute Next batch limit must be between 1 and 50."))

        started_at = fields.Datetime.now()
        items = []
        top_level_error = False
        try:
            self.reconcile(dataset)
            for _index in range(limit):
                current = self._first_non_pass(dataset)
                if not current:
                    break
                row_id = current.id
                journey_key = current.journey_key
                self.execute_key(dataset, journey_key)
                row = self.env["fleetone.demo.journey"].browse(row_id)
                row.invalidate_recordset()
                items.append(self._batch_journey_snapshot(row))
                if row.state != "pass":
                    break
        except Exception as exc:
            _logger.exception("FleetOne Demo Execute Next %s batch failed outside bounded execute_key", limit)
            top_level_error = {
                "exception_class": exc.__class__.__name__,
                "exception_message": str(exc),
                "traceback": traceback.format_exc(),
            }

        rows = self.ensure_catalog(dataset)
        rows.invalidate_recordset()
        first = rows.filtered(lambda rec: rec.state != "pass")[:1]
        executed = len(items)
        passed = len([item for item in items if item["state"] == "pass"])
        if top_level_error:
            result = "stopped"
            summary = _("Batch stopped by %(error)s: %(message)s", error=top_level_error["exception_class"], message=top_level_error["exception_message"])
        elif not first:
            result = "complete"
            summary = _("Execute Next %(limit)s completed %(executed)s Journey(s); all active Journeys are PASS.", limit=limit, executed=executed)
        elif items and items[-1]["state"] != "pass":
            result = "stopped"
            reason = (items[-1].get("last_message") or "").strip()
            if len(reason) > 1200:
                reason = reason[:1197] + "..."
            summary = _(
                "Execute Next %(limit)s stopped fail-closed at %(journey)s [%(state)s] after %(passed)s PASS Journey(s).%(reason)s",
                limit=limit, journey=items[-1]["journey_name"],
                state=items[-1]["state"].upper(), passed=passed,
                reason=(" Reason: %s" % reason) if reason else "",
            )
        else:
            result = "pass"
            summary = _("Execute Next %(limit)s completed %(executed)s PASS Journey(s). Next: %(next)s [%(state)s].", limit=limit, executed=executed, next=first.journey_name, state=first.state.upper())

        payload = {
            "format": "fleetone.demo.execute_next_batch.v1",
            "dataset": {
                "id": dataset.id,
                "code": dataset.code,
                "name": dataset.name,
                "profile": dataset.profile,
                "control_company": dataset.control_company_id.display_name if dataset.control_company_id else False,
                "demo_company": dataset.demo_company_id.display_name if dataset.demo_company_id else False,
            },
            "engine": {
                "catalog_version": self.CATALOG_VERSION,
                "limit": limit,
                "started_at": fields.Datetime.to_string(started_at),
                "finished_at": fields.Datetime.to_string(fields.Datetime.now()),
                "executed_count": executed,
                "pass_count": passed,
                "result": result,
                "summary": str(summary),
            },
            "journeys": items,
            "next_non_pass": self._batch_journey_snapshot(first) if first else False,
            "top_level_error": top_level_error,
        }
        attachment = self._save_batch_diagnostic(
            dataset, payload, limit=limit, executed=executed, passed=passed, result=result, summary=summary
        )
        message = _("%(summary)s Diagnostic: %(file)s", summary=summary, file=attachment.name)
        action = self._notification(
            _("FleetOne Demo Execute Next %s") % limit,
            message,
            "success" if result in ("pass", "complete") else "danger",
            result == "stopped",
        )
        # The Journey smart-button counters and controller/validation badges are
        # non-stored computed UI projections.  The batch RPC has already committed
        # the authoritative Journey/controller state, but display_notification alone
        # leaves the open form's client cache untouched.  Chain a form reload so a
        # completed Final Validation is immediately rendered as 51/51 PASS/READY
        # instead of the previous 50/51 + FAILED snapshot.
        action.setdefault("params", {})["next"] = {"type": "ir.actions.client", "tag": "reload"}
        return action

    @api.model
    def generate_full(self, dataset):
        dataset.ensure_one()
        self.env["fleetone.demo.safety"].require_generation_authority()
        self.reconcile(dataset)
        rows = self.ensure_catalog(dataset)
        for row in rows.sorted(lambda rec: (rec.sequence, rec.id)):
            row.invalidate_recordset()
            if row.state == "pass":
                continue
            action = self.execute_key(dataset, row.journey_key)
            row.invalidate_recordset()
            if row.state != "pass":
                return action
        return self._notification(
            _("FleetOne Demo Generate Full"),
            _("All %s active journeys validated PASS through the shared execution engine.") % len(rows),
            "success",
        )
