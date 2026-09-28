
#!/usr/bin/env python3
from __future__ import annotations

import ast
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
VERSION = "19.0.2.0.3"
ORDER = [
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver", "fleetone_license_cert",
    "fleetone_license", "fleetone_documents", "fleetone_tracker", "fleetone_meter",
    "fleetone_inventory", "fleetone_fluid", "fleetone_fuel", "fleetone_transfer",
    "fleetone_supplies", "fleetone_purchase", "fleetone_tire", "fleetone_pm",
    "fleetone_tickler", "fleetone_repair", "fleetone_workshop", "fleetone_maintenance_history",
    "fleetone_recall", "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
]

OWNED = {
    "fleetone.reporting.report", "fleetone.reporting.run", "fleetone.reporting.line",
    "fleetone.reporting.saved.filter", "fleetone.reporting.schedule", "fleetone.reporting.kpi",
    "fleetone.reporting.kpi.snapshot", "fleetone.tracker.rate.report.bridge",
}
TRANSIENT = {
    "fleetone.reporting.run.wizard", "fleetone.reporting.kpi.refresh.wizard",
    "fleetone.reporting.schedule.wizard",
}
REPORT_TYPES = {
    "cost_analytics", "unit_overview", "component", "driver_overview", "vehicle_license",
    "driver_credential", "documents", "tracker_revenue", "meter_history", "inventory",
    "fluid", "fuel", "transfer", "supplies", "purchase", "tire", "pm_due", "tickler",
    "repair", "workshop", "maintenance", "recall", "assignment", "trip",
    "payroll_productivity", "violation", "tool", "vendor", "contract", "insurance_policy",
    "insurance_claim", "compliance", "alerts",
}
KPI_SOURCES = {
    "unit_total", "driver_operational", "maintenance_cost", "open_repair", "pm_overdue",
    "fuel_anomaly", "inventory_value", "tire_attention", "tracker_expected_revenue",
    "active_trip", "open_violation", "contract_expiring", "insurance_expiring",
    "compliance_issue", "open_alert",
}
HISTORY_FIELDS = {"reporting_bridge_enabled", "reporting_bucket_date", "reporting_ready"}
HISTORY_METHODS = {
    "_compute_reporting_bucket_date", "_compute_reporting_ready",
    "_prepare_reporting_bridge_payload", "action_push_to_reporting_bridge",
}
HISTORY_ADDITION_KEYS = {
    "reporting_bucket_date", "reporting_ready", "source_location_id", "source_location_code",
    "source_location_name", "location_type", "tracker_unit_code",
}
UNIT_KEYS = {
    "tracker_unit_id", "vehicle_id", "company_id", "status", "current_location_type",
    "history_count", "tool_assignment_count", "current_duration_hours", "current_earned_amount",
}
BRIDGE_FIELDS = {
    "company_id", "currency_id", "report_date", "tracker_rate_id", "tracker_rate_code",
    "tracker_rate_name", "location_id", "location_type", "history_count", "total_duration_hours",
    "total_effective_duration_hours", "total_billable_units", "total_should_have_earned",
    "prepared_for_actual_revenue_bridge",
}
BRIDGE_METHODS = {"_prepare_bridge_vals_from_history", "build_from_tracker_history"}
BRIDGE_KEYS = {
    "company_id", "report_date", "tracker_rate_id", "tracker_rate_code", "tracker_rate_name",
    "location_id", "location_type", "history_count", "total_duration_hours",
    "total_effective_duration_hours", "total_billable_units", "total_should_have_earned",
}
REQUIRED_ROOT = {
    ".codex", "README.md", "SECURITY.md", "CHANGELOG.md", "CODEX_REPORT.md", "LICENSE",
    "__init__.py", "__manifest__.py",
}
REQUIRED_DOCS = {
    "FLEETONE_REPORTING_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "FLEETONE_REPORTING_FULL_STRUCTURAL_INVENTORY.md",
    "FLEETONE_REPORTING_FEATURE_PRESERVATION_MATRIX.md",
    "FLEETONE_REPORTING_UI_UX_MATRIX.md",
    "FLEETONE_REPORTING_FLEETWISE_PARITY_MATRIX.md",
    "FLEETONE_REPORTING_SECURITY_MATRIX.md",
    "FLEETONE_REPORTING_SOURCE_RECONCILIATION.md",
    "FLEETONE_REPORTING_DOWNSTREAM_CONTRACTS.md",
    "FLEETONE_REPORTING_RUNTIME_TESTING.md",
    "FLEETONE_REPORTING_ENTERPRISE_COMPLETENESS_MATRIX.md",
}
EVIDENCE_NAMES = {
    "SOURCE_STATIC_VALIDATION.txt", "PREDECESSOR_STATIC_VALIDATION.txt",
    "NEGATIVE_GUARDRAIL_VALIDATION.txt",
}


class Fail(Exception):
    pass


def fail(message: str):
    raise Fail(message)


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def call_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = call_name(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def class_assignments(cls):
    result = {}
    for node in cls.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    result[target.id] = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            result[node.target.id] = node.value
    return result


def method_source(path: Path, method_name: str) -> str:
    text = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == method_name:
            return ast.get_source_segment(text, node) or ""
    return ""


def dict_string_keys(source: str) -> set[str]:
    return set(re.findall(r'["\']([A-Za-z_][A-Za-z0-9_]*)["\']\s*:', source))


def manifest_dict():
    tree = ast.parse((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            return ast.literal_eval(node.value)
    fail("Manifest dictionary not found")


def assignment_literal(path: Path, assignment_name: str):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == assignment_name for t in node.targets):
                return literal(node.value)
    return None


def main():
    for name in REQUIRED_ROOT:
        if not (ROOT / name).exists():
            fail(f"Required root file missing: {name}")
    for name in REQUIRED_DOCS:
        if not (ROOT / "docs" / name).exists():
            fail(f"Required guardrail document missing: {name}")

    backups = [
        p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
        if p.is_file() and p.name[:1].isdigit()
    ]
    if backups:
        fail(f"Digit-prefixed backup artifact is forbidden: {backups[0]}")

    man = manifest_dict()
    if man.get("version") != VERSION:
        fail(f"Version mismatch: {man.get('version')}")
    deps = set(man.get("depends", []))
    later = set(ORDER[ORDER.index("fleetone_reporting") + 1:]) & deps
    if later:
        fail(f"Later FleetOne dependency forbidden for addon #36: {sorted(later)}")
    if any("core247" in str(dep).lower() for dep in deps):
        fail("Core247 dependency is forbidden")
    for rel in man.get("data", []):
        if not (ROOT / rel).exists():
            fail(f"Manifest data file missing: {rel}")

    pyfiles = sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts)
    xmlfiles = sorted(ROOT.rglob("*.xml"))
    csvfiles = sorted(ROOT.rglob("*.csv"))

    model_fields = defaultdict(set)
    model_methods = defaultdict(set)
    owned = set()
    transient = set()
    constraints = 0
    m2m_relations = []
    unsafe_bases = []

    for path in pyfiles:
        text = path.read_text(encoding="utf-8-sig")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")
        if "models" in path.parts or "wizards" in path.parts:
            if "_sql_constraints" in text:
                fail(f"Legacy _sql_constraints is forbidden: {path.relative_to(ROOT)}")
            for token in ("safe_eval(", "eval(", "exec(", "__import__("):
                if token in text:
                    fail(f"Arbitrary/dynamic execution token forbidden ({token}) in {path.relative_to(ROOT)}")

        for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            assigns = class_assignments(cls)
            model_name = literal(assigns.get("_name"))
            inherit_name = literal(assigns.get("_inherit"))
            bases = [call_name(base) for base in cls.bases]
            orm_bases = [b for b in bases if b in {"models.Model", "models.TransientModel", "models.AbstractModel", "Model", "TransientModel", "AbstractModel"}]
            if orm_bases and len(bases) > 1:
                unsafe_bases.append((path.relative_to(ROOT).as_posix(), cls.name, bases))

            targets = []
            if isinstance(model_name, str):
                targets = [model_name]
                if any("TransientModel" in b for b in bases):
                    transient.add(model_name)
                else:
                    owned.add(model_name)
            elif isinstance(inherit_name, str):
                targets = [inherit_name]

            for node in cls.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for target in targets:
                        model_methods[target].add(node.name)
                if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                    continue
                targets_ast = node.targets if isinstance(node, ast.Assign) else [node.target]
                value = node.value
                for target_ast in targets_ast:
                    if isinstance(target_ast, ast.Name):
                        field_name = target_ast.id
                        if isinstance(value, ast.Call):
                            cname = call_name(value.func)
                            if cname.endswith("Constraint"):
                                constraints += 1
                            if cname.startswith("fields."):
                                for target in targets:
                                    model_fields[target].add(field_name)
                            if cname.endswith("Many2many"):
                                relation = None
                                if len(value.args) >= 2:
                                    relation = literal(value.args[1])
                                for kw in value.keywords:
                                    if kw.arg == "relation":
                                        relation = literal(kw.value)
                                if isinstance(relation, str):
                                    m2m_relations.append((path.relative_to(ROOT).as_posix(), field_name, relation))

    if unsafe_bases:
        rel, cls, bases = unsafe_bases[0]
        fail(f"Unsafe ORM multiple inheritance: {rel} {cls} bases={bases}")
    if owned != OWNED:
        fail(f"Reporting-owned model identity mismatch: missing={sorted(OWNED-owned)} extra={sorted(owned-OWNED)}")
    if transient != TRANSIENT:
        fail(f"Reporting transient identity mismatch: missing={sorted(TRANSIENT-transient)} extra={sorted(transient-TRANSIENT)}")
    for rel, field_name, relation in m2m_relations:
        if len(relation.encode("utf-8")) > 63:
            fail(f"Potential PostgreSQL Many2many identifier >63 bytes: {relation}")

    if not HISTORY_FIELDS <= model_fields["fleetone.tracker.history"]:
        fail(f"Tracker History bridge fields missing: {sorted(HISTORY_FIELDS-model_fields['fleetone.tracker.history'])}")
    if not HISTORY_METHODS <= model_methods["fleetone.tracker.history"]:
        fail(f"Tracker History bridge methods missing: {sorted(HISTORY_METHODS-model_methods['fleetone.tracker.history'])}")
    history_source = method_source(ROOT / "models" / "tracker_history_inherit_reporting.py", "_prepare_reporting_bridge_payload")
    history_keys = dict_string_keys(history_source)
    if not HISTORY_ADDITION_KEYS <= history_keys:
        fail(f"Tracker History reporting payload key loss: {sorted(HISTORY_ADDITION_KEYS-history_keys)}")

    unit_source = method_source(ROOT / "models" / "tracker_unit_inherit.py", "_prepare_reporting_bridge_payload")
    unit_keys = dict_string_keys(unit_source)
    if not UNIT_KEYS <= unit_keys:
        fail(f"Tracker Unit reporting payload key loss: {sorted(UNIT_KEYS-unit_keys)}")

    bridge_fields = model_fields["fleetone.tracker.rate.report.bridge"]
    if not BRIDGE_FIELDS <= bridge_fields:
        fail(f"Tracker Rate bridge fields missing: {sorted(BRIDGE_FIELDS-bridge_fields)}")
    bridge_methods = model_methods["fleetone.tracker.rate.report.bridge"]
    if not BRIDGE_METHODS <= bridge_methods:
        fail(f"Tracker Rate bridge methods missing: {sorted(BRIDGE_METHODS-bridge_methods)}")
    bridge_source = method_source(ROOT / "models" / "tracker_rate_report_bridge.py", "_prepare_bridge_vals_from_history")
    bridge_keys = dict_string_keys(bridge_source)
    if not BRIDGE_KEYS <= bridge_keys:
        fail(f"Tracker Rate bridge payload key loss: {sorted(BRIDGE_KEYS-bridge_keys)}")

    report_selection = assignment_literal(ROOT / "models" / "common.py", "REPORT_TYPE_SELECTION")
    report_codes = {item[0] for item in (report_selection or [])}
    if report_codes != REPORT_TYPES:
        fail(f"Report type selection mismatch: missing={sorted(REPORT_TYPES-report_codes)} extra={sorted(report_codes-REPORT_TYPES)}")
    adapter_map = assignment_literal(ROOT / "models" / "report_run.py", "_ADAPTER_METHODS")
    if not isinstance(adapter_map, dict):
        fail("Reporting adapter map is missing or dynamic")
    if set(adapter_map) != REPORT_TYPES:
        fail(f"Reporting adapter coverage mismatch: missing={sorted(REPORT_TYPES-set(adapter_map))} extra={sorted(set(adapter_map)-REPORT_TYPES)}")
    run_methods = model_methods["fleetone.reporting.run"]
    missing_adapter_methods = sorted(set(adapter_map.values()) - run_methods)
    if missing_adapter_methods:
        fail(f"Reporting adapter methods missing: {missing_adapter_methods}")

    kpi_selection = assignment_literal(ROOT / "models" / "kpi.py", "KPI_SOURCE_SELECTION")
    kpi_codes = {item[0] for item in (kpi_selection or [])}
    if kpi_codes != KPI_SOURCES:
        fail(f"KPI source selection mismatch: missing={sorted(KPI_SOURCES-kpi_codes)} extra={sorted(kpi_codes-KPI_SOURCES)}")

    acl_text = (ROOT / "security" / "ir.model.access.csv").read_text(encoding="utf-8")
    if "access_fleetone_reporting_fleetone_reporting," not in acl_text:
        fail("Historical Reporting ACL XML ID is missing")

    line_text = (ROOT / "models" / "report_line.py").read_text(encoding="utf-8")
    open_source = method_source(ROOT / "models" / "report_line.py", "action_open_source")
    if ".sudo(" in open_source or ".sudo()" in open_source:
        fail("Source drill-down must not sudo")
    if "if not is_internal(self.env)" not in line_text or "immutable evidence" not in line_text:
        fail("Reporting Line immutability guard is missing")
    snapshot_text = (ROOT / "models" / "kpi_snapshot.py").read_text(encoding="utf-8")
    if "KPI snapshots are immutable evidence" not in snapshot_text:
        fail("KPI Snapshot immutability guard is missing")
    if "UNIQUE(kpi_id, company_id, snapshot_date)" not in snapshot_text:
        fail("KPI Snapshot idempotency constraint is missing")
    tracker_history_text = (ROOT / "models" / "tracker_history_inherit_reporting.py").read_text(encoding="utf-8")
    if "Only a FleetOne Reporting Manager may disable the Tracker reporting bridge." not in tracker_history_text:
        fail("Tracker reporting bridge create opt-out backend guard is missing")
    if "FleetOne Reporting Analyst access is required to refresh Tracker reporting evidence." not in tracker_history_text:
        fail("Tracker reporting bridge refresh authorization is missing")
    tracker_bridge_text = (ROOT / "models" / "tracker_rate_report_bridge.py").read_text(encoding="utf-8")
    if "FleetOne Reporting Analyst access is required to rebuild Tracker reporting evidence." not in tracker_bridge_text:
        fail("Tracker reporting bridge rebuild authorization is missing")
    if "Idempotently rebuild" not in tracker_bridge_text or "history_model.search(self._bucket_domain(vals))" not in tracker_bridge_text:
        fail("Tracker reporting bridge idempotent rebuild guard is missing")
    catalog_text = (ROOT / "models" / "report_catalog.py").read_text(encoding="utf-8")
    if "Report lifecycle can only be changed through the governed lifecycle actions." not in catalog_text:
        fail("Report Catalog lifecycle backend guard is missing")
    schedule_text = (ROOT / "models" / "report_schedule.py").read_text(encoding="utf-8")
    if "Schedule lifecycle/evidence fields can only be changed through governed actions." not in schedule_text:
        fail("Reporting Schedule lifecycle backend guard is missing")
    run_text = (ROOT / "models" / "report_run.py").read_text(encoding="utf-8")
    if "Reporting execution evidence cannot be supplied during ordinary record creation." not in run_text:
        fail("Reporting Run create-evidence backend guard is missing")
    if "_logger.exception" not in run_text:
        fail("Unexpected Reporting execution failure is not fail-closed")

    common_text = (ROOT / "models" / "common.py").read_text(encoding="utf-8-sig")
    adapter_text = "\n".join(
        (ROOT / "models" / name).read_text(encoding="utf-8-sig")
        for name in ("report_adapters_assets.py", "report_adapters_operations.py", "report_adapters_governance.py")
    )
    if "def fleetone_driver_id(record, company=False):" not in common_text:
        fail("Typed FleetOne Driver projection resolver is missing")
    if 'm2o_id_if_model(record, ["driver_id", "fleetone_driver_id"], "fleetone.driver")' not in common_text:
        fail("Direct FleetOne Driver comodel guard is missing")
    if 'm2o_id_if_model(record, ["driver_id", "employee_id"], "hr.employee")' not in common_text:
        fail("HR Employee -> FleetOne Driver bridge is missing")
    if '[("employee_id", "=", employee_id)]' not in common_text:
        fail("FleetOne Driver employee identity bridge is missing")
    if "first_m2o_id(" in run_text or "first_m2o_id(" in adapter_text:
        fail("Normalized Reporting FKs must not use untyped numeric M2O projection")
    if 'getattr(vehicle_field, "comodel_name", None) == "fleet.vehicle"' not in run_text:
        fail("Vehicle filter comodel guard is missing")
    if 'driver_comodel == "fleetone.driver"' not in run_text or 'driver_comodel == "hr.employee"' not in run_text:
        fail("Driver filter comodel bridge is missing")
    if "def _assert_line_relation_targets(self, rows):" not in run_text:
        fail("Reporting relation pre-insert target validation is missing")
    if "def _assert_domain_sql_safe(self, model, domain):" not in run_text:
        fail("Reporting SQL-domain searchability guard is missing")
    if "def _assert_order_sql_safe(self, model, order):" not in run_text:
        fail("Reporting SQL ORDER BY stored-field guard is missing")
    if 'if not field.store and not getattr(field, "search", None):' not in run_text:
        fail("Reporting SQL-domain guard must allow only stored/search-adapted fields")
    if 'if not field.store:' not in method_source(ROOT / "models" / "report_run.py", "_assert_order_sql_safe"):
        fail("Reporting SQL ORDER BY guard must reject live/non-stored fields")
    operations_text = (ROOT / "models" / "report_adapters_operations.py").read_text(encoding="utf-8-sig")
    if 'order="next_due_date, id"' in operations_text:
        fail("PM Due adapter must not SQL-order by live/non-stored next_due_date")
    if 'order="vehicle_id, service_level, repair_code, id"' not in operations_text:
        fail("PM Due adapter stored deterministic order contract is missing")
    if "def _sort_live_date_records(self, records, field_name):" not in run_text:
        fail("Reporting bounded live/delegated date sort helper is missing")
    if 'order="expiry_date, id"' in operations_text:
        fail("Vehicle License adapter must not SQL-order by delegated/live expiry_date")
    if 'order="unit_license_id, id"' not in operations_text:
        fail("Vehicle License adapter stored child order contract is missing")
    if 'self._sort_live_date_records(records, "expiry_date")' not in operations_text:
        fail("Vehicle License adapter must sort delegated expiry_date after bounded search")
    if '"fleetone.vehicle.license",\n            date_field="expiry_date",\n            order="unit_license_id, id",' not in operations_text:
        fail("Vehicle License bounded expiry search contract is missing")
    kpi_text = (ROOT / "models" / "kpi.py").read_text(encoding="utf-8-sig")
    if "def _assert_kpi_domain_sql_safe(self, model, domain):" not in kpi_text:
        fail("KPI SQL-domain searchability guard is missing")
    if "def _count_live(self, model_name, company, predicate, domain=None):" not in kpi_text:
        fail("KPI bounded live-evaluation helper is missing")
    if 'lambda record: record.condition_state in {"warning", "replace", "critical", "unsafe"}' not in kpi_text:
        fail("Tire attention KPI must evaluate live condition_state on bounded records")
    if '_count("fleetone.tire", company, [("condition_state"' in kpi_text:
        fail("Tire attention KPI must not send live condition_state to SQL")
    if '"driver_id": "fleetone.driver"' not in run_text or '"vehicle_id": "fleet.vehicle"' not in run_text:
        fail("Reporting normalized relation target model map is missing")
    if 'target.company_id != self.company_id' not in run_text:
        fail("Reporting normalized relation company-scope guard is missing")
    execute_source = method_source(ROOT / "models" / "report_run.py", "action_execute")
    if "with self.env.cr.savepoint():" not in execute_source:
        fail("Reporting execution must isolate SQL/constraint failures in a savepoint")
    if "record._assert_line_relation_targets(rows)" not in execute_source:
        fail("Reporting execution must prevalidate normalized FK targets before line create")

    view_coverage = defaultdict(set)
    xml_ids = []
    object_buttons = 0
    inline_relations = 0
    for path in xmlfiles:
        try:
            tree = ET.parse(path)
        except ET.ParseError as exc:
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
        root = tree.getroot()
        for search in root.iter("search"):
            for group in search.iter("group"):
                if group.attrib:
                    fail(f"Odoo 19 search-view <group> must be plain: {path.relative_to(ROOT)} attrs={group.attrib}")
        for element in root.iter():
            if element.tag == "tree":
                fail(f"Odoo 19 <tree> tag is forbidden: {path.relative_to(ROOT)}")
            if element.tag == "button" and element.get("type") == "object":
                object_buttons += 1
            if element.tag == "field" and element.get("name") in {"line_ids", "run_ids", "snapshot_ids"}:
                inline_relations += 1
        for rec in root.findall(".//record"):
            rid = rec.get("id")
            if rid:
                xml_ids.append(rid)
            if rec.get("model") != "ir.ui.view":
                continue
            model_field = rec.find("field[@name='model']")
            arch_field = rec.find("field[@name='arch']")
            if model_field is None or arch_field is None:
                continue
            model_name = (model_field.text or "").strip()
            for element in arch_field.iter():
                if element.tag in {"search", "list", "form", "pivot", "graph", "kanban", "calendar"}:
                    view_coverage[model_name].add(element.tag)
    duplicates = sorted({xml_id for xml_id in xml_ids if xml_ids.count(xml_id) > 1})
    if duplicates:
        fail(f"Duplicate XML ID(s): {duplicates[:5]}")
    for model_name in OWNED:
        missing = {"search", "list", "form"} - view_coverage[model_name]
        if missing:
            fail(f"Dedicated view coverage missing for {model_name}: {sorted(missing)}")

    for path in csvfiles:
        try:
            with path.open(encoding="utf-8-sig", newline="") as handle:
                list(csv.reader(handle))
        except Exception as exc:
            fail(f"CSV parse error in {path.relative_to(ROOT)}: {exc}")

    test_count = 0
    for path in ROOT.glob("tests/test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        test_count += sum(
            1 for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
        )
    if test_count < 110:
        fail(f"Prepared Odoo test floor not met: {test_count} < 110")

    source_files = [
        p for p in ROOT.rglob("*") if p.is_file()
        and "__pycache__" not in p.parts and p.suffix not in {".pyc", ".pyo"}
        and p.name not in EVIDENCE_NAMES
    ]
    cache_files = [p for p in ROOT.rglob("*") if p.is_file() and ("__pycache__" in p.parts or p.suffix in {".pyc", ".pyo"})]
    if cache_files:
        fail(f"Python cache artifact remains: {cache_files[0].relative_to(ROOT)}")

    print("FLEETONE_REPORTING_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {VERSION}")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"FULL_SOURCE_FILE_INVENTORY_EXCLUDING_EVIDENCE: PASS ({len(source_files)} files)")
    print(f"PYTHON_AST_PARSE: PASS ({len(pyfiles)} files)")
    print(f"XML_PARSE: PASS ({len(xmlfiles)} files)")
    print(f"CSV_PARSE: PASS ({len(csvfiles)} files)")
    print(f"OWNED_PERSISTENT_MODELS: {len(OWNED)}")
    print(f"OWNED_TRANSIENT_MODELS: {len(TRANSIENT)}")
    print(f"REPORT_ADAPTER_TYPES: {len(REPORT_TYPES)}")
    print(f"KPI_SOURCE_TYPES: {len(KPI_SOURCES)}")
    print(f"SEARCH_VIEW_MODELS: {sum('search' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"LIST_VIEW_MODELS: {sum('list' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"FORM_VIEW_MODELS: {sum('form' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"ODOO19_CONSTRAINTS_CHECKED: {constraints}")
    print(f"MANY2MANY_RELATIONS_CHECKED: {len(m2m_relations)}")
    print(f"OBJECT_BUTTONS_CHECKED: {object_buttons}")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_relations}")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"TEST_METHOD_COUNT: {test_count}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("DIGIT_PREFIXED_BACKUP_FILES: 0")
    print("UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print(f"TRACKER_HISTORY_BRIDGE_FIELDS_PRESERVED: {len(HISTORY_FIELDS)}/{len(HISTORY_FIELDS)}")
    print(f"TRACKER_HISTORY_BRIDGE_METHODS_PRESERVED: {len(HISTORY_METHODS)}/{len(HISTORY_METHODS)}")
    print(f"TRACKER_HISTORY_REPORTING_ADDITION_KEYS_PRESERVED: {len(HISTORY_ADDITION_KEYS)}/{len(HISTORY_ADDITION_KEYS)}")
    print(f"TRACKER_UNIT_PAYLOAD_KEYS_PRESERVED: {len(UNIT_KEYS)}/{len(UNIT_KEYS)}")
    print(f"TRACKER_RATE_BRIDGE_FIELDS_PRESERVED: {len(BRIDGE_FIELDS)}/{len(BRIDGE_FIELDS)}")
    print(f"TRACKER_RATE_BRIDGE_METHODS_PRESERVED: {len(BRIDGE_METHODS)}/{len(BRIDGE_METHODS)}")
    print(f"TRACKER_RATE_BRIDGE_PAYLOAD_KEYS_PRESERVED: {len(BRIDGE_KEYS)}/{len(BRIDGE_KEYS)}")
    print("HISTORICAL_ACL_XMLID_PRESERVED: YES")
    print("ARBITRARY_DYNAMIC_REPORT_EXECUTION: FORBIDDEN/PASS")
    print("SOURCE_DRILLDOWN_PRESERVES_SOURCE_ACL: PASS")
    print("REPORT_RUN_CREATE_EVIDENCE_GUARD: PASS")
    print("NORMALIZED_RELATION_COMODEL_SAFETY: PASS")
    print("HR_EMPLOYEE_TO_FLEETONE_DRIVER_BRIDGE: PASS")
    print("REPORT_RELATION_PREINSERT_TARGET_VALIDATION: PASS")
    print("REPORT_EXECUTION_SAVEPOINT_RECOVERY: PASS")
    print("REPORT_SOURCE_DOMAIN_SEARCHABILITY_GUARD: PASS")
    print("REPORT_SOURCE_ORDER_STORED_FIELD_GUARD: PASS")
    print("PM_DUE_NONSTORED_ORDER_CLOSURE: PASS")
    print("KPI_DOMAIN_SEARCHABILITY_GUARD: PASS")
    print("TIRE_KPI_BOUNDED_LIVE_EVALUATION: PASS")
    print("REPORT_CATALOG_LIFECYCLE_BACKEND_GUARD: PASS")
    print("REPORT_SCHEDULE_LIFECYCLE_BACKEND_GUARD: PASS")
    print("KPI_SNAPSHOT_IDEMPOTENCY_AND_IMMUTABILITY: PASS")
    print("TRACKER_REPORTING_BRIDGE_OPTOUT_BACKEND_GUARD: PASS")
    print("TRACKER_REPORTING_BRIDGE_REBUILD_AUTHORIZATION: PASS")
    print("TRACKER_RATE_BRIDGE_IDEMPOTENT_REBUILD: PASS")
    print("PYTHON_CACHE_CLEANUP: PASS")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("ODOO_TESTS_EXECUTED: NO")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")


if __name__ == "__main__":
    try:
        main()
    except Fail as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)

