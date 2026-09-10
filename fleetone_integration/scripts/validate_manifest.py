#!/usr/bin/env python3
"""Deterministic static acceptance gate for FleetOne Integration #38.

This validator intentionally checks architecture/preservation/UI/security contracts in
addition to syntax.  It does not claim to replace a real Odoo registry/runtime test.
"""
from __future__ import annotations

import ast
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
VERSION = "19.0.2.0.1"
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
    "fleetone.integration.provider",
    "fleetone.integration.channel",
    "fleetone.integration.mapping",
    "fleetone.integration.mapping.line",
    "fleetone.integration.event",
    "fleetone.integration.attempt",
    "fleetone.integration.telemetry.device",
    "fleetone.integration.telemetry.message",
    "fleetone.integration.sync.profile",
    "fleetone.integration.sync.run",
}
TRANSIENT = {
    "fleetone.integration.test.connection.wizard",
    "fleetone.integration.manual.payload.wizard",
    "fleetone.integration.retry.events.wizard",
    "fleetone.integration.push.source.wizard",
}
EXTENSIONS = {
    "fleetone.tracker.unit", "fleetone.tracker.rate", "fleet.vehicle", "fleetone.vendor",
    "purchase.order", "stock.picking", "fleetone.alert.event", "fleetone.reporting.run",
    "fleetone.dashboard.workspace", "res.config.settings",
}
TRACKER_UNIT_KEYS = {
    "tracker_unit_id", "vehicle_id", "vehicle_name", "vehicle_license_plate", "company_id",
    "status", "tracker_enabled", "current_location_code", "current_location_name",
    "last_transfer_datetime",
}
TRACKER_RATE_FIELDS = {
    "external_sync_enabled", "external_source", "external_reference",
    "last_external_sync_at", "integration_note",
}
TRACKER_RATE_ADDITIVE_KEYS = {
    "external_sync_enabled", "external_source", "external_reference",
}
REQUIRED_DOCS = {
    "FLEETONE_INTEGRATION_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "FLEETONE_INTEGRATION_FULL_STRUCTURAL_INVENTORY.md",
    "FLEETONE_INTEGRATION_FEATURE_PRESERVATION_MATRIX.md",
    "FLEETONE_INTEGRATION_UI_UX_MATRIX.md",
    "FLEETONE_INTEGRATION_FLEETWISE_PARITY_MATRIX.md",
    "FLEETONE_INTEGRATION_SECURITY_MATRIX.md",
    "FLEETONE_INTEGRATION_SOURCE_RECONCILIATION.md",
    "FLEETONE_INTEGRATION_DOWNSTREAM_CONTRACTS.md",
    "FLEETONE_INTEGRATION_RUNTIME_TESTING.md",
    "FLEETONE_INTEGRATION_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "FLEETONE_INTEGRATION_API_SPEC.md",
    "FLEETONE_INTEGRATION_MAPPING_GUIDE.md",
}
REQUIRED_ROOT = {
    ".codex", "README.md", "SECURITY.md", "CHANGELOG.md", "CODEX_REPORT.md",
    "LICENSE", "__init__.py", "__manifest__.py",
}
REQUIRED_MODEL_IMPORTS = {
    "common", "integration_provider", "integration_channel", "integration_mapping",
    "integration_event", "integration_attempt", "telemetry_device", "telemetry_message",
    "sync_profile", "sync_run", "tracker_unit_inherit", "tracker_rate_inherit",
    "fleet_vehicle_inherit", "vendor_inherit", "purchase_order_inherit",
    "stock_picking_inherit", "alert_event_inherit", "reporting_run_inherit",
    "dashboard_workspace_inherit", "res_config_settings",
}
FORBIDDEN_OWNER_REDEFINITIONS = {
    "fleet.vehicle", "fleetone.vendor", "fleetone.tracker.unit", "fleetone.tracker.rate",
    "purchase.order", "stock.picking", "fleetone.alert.event", "fleetone.reporting.run",
    "fleetone.dashboard.workspace", "fleetone.fuel.ticket", "fleetone.vehicle.meter",
}


class Fail(Exception):
    pass


def fail(message: str) -> None:
    raise Fail(message)


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def call_name(node):
    if isinstance(node, ast.Attribute):
        base = call_name(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    if isinstance(node, ast.Name):
        return node.id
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


def method_return_dict_keys(fn):
    keys = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
            for key in node.value.keys:
                value = literal(key)
                if isinstance(value, str):
                    keys.add(value)
    return keys


def load_manifest():
    tree = ast.parse((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            return ast.literal_eval(node.value)
    fail("Manifest dictionary not found")


def parse_python_models(pyfiles):
    model_fields = defaultdict(set)
    model_methods = defaultdict(set)
    model_kind = {}
    owned_redefinitions = set()
    constraints = 0
    m2m_relations = []
    unsafe_bases = []
    parsed = {}

    for path in pyfiles:
        text = path.read_text(encoding="utf-8-sig")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")
        parsed[path] = tree

        if "models" in path.parts or "wizards" in path.parts:
            if "_sql_constraints" in text:
                fail(f"Legacy _sql_constraints is forbidden: {path.relative_to(ROOT)}")
            for token in ("safe_eval(", "eval(", "exec(", "__import__("):
                if token in text:
                    fail(f"Arbitrary dynamic execution token forbidden ({token}) in {path.relative_to(ROOT)}")

        for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
            assigns = class_assignments(cls)
            model_name = literal(assigns.get("_name"))
            inherited = literal(assigns.get("_inherit"))
            bases = [call_name(base) for base in cls.bases]
            orm_bases = [base for base in bases if base in {
                "models.Model", "models.TransientModel", "models.AbstractModel",
                "Model", "TransientModel", "AbstractModel",
            }]
            if orm_bases and len(bases) > 1:
                unsafe_bases.append((path.relative_to(ROOT), cls.name, bases))

            targets = []
            if isinstance(model_name, str):
                targets.append(model_name)
                model_kind[model_name] = "transient" if any("TransientModel" in b for b in bases) else "persistent"
                if model_name in FORBIDDEN_OWNER_REDEFINITIONS:
                    owned_redefinitions.add(model_name)
            elif isinstance(inherited, str):
                targets.append(inherited)
                model_kind.setdefault(inherited, "extension")

            for node in cls.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for target in targets:
                        model_methods[target].add(node.name)
                if isinstance(node, (ast.Assign, ast.AnnAssign)):
                    value = node.value
                    target_nodes = node.targets if isinstance(node, ast.Assign) else [node.target]
                    if isinstance(value, ast.Call):
                        called = call_name(value.func)
                        if called.startswith("fields."):
                            for target_node in target_nodes:
                                if isinstance(target_node, ast.Name):
                                    for target in targets:
                                        model_fields[target].add(target_node.id)
                            if called.endswith("Many2many") and len(value.args) >= 2:
                                relation = literal(value.args[1])
                                if isinstance(relation, str):
                                    m2m_relations.append(relation)
                        if called.endswith("models.Constraint") or called == "models.Constraint":
                            constraints += 1

    if unsafe_bases:
        path, cls_name, bases = unsafe_bases[0]
        fail(f"Unsafe ORM multiple inheritance: {path} {cls_name} bases={bases}")
    if owned_redefinitions:
        fail(f"Integration must extend, not redefine, predecessor owner models: {sorted(owned_redefinitions)}")
    for relation in m2m_relations:
        if len(relation.encode("utf-8")) > 63:
            fail(f"Explicit Many2many identifier exceeds PostgreSQL 63-byte limit: {relation}")

    return parsed, model_fields, model_methods, model_kind, constraints, m2m_relations


def collect_unsearchable_computed_fields(parsed):
    """Return computed non-stored fields that have no explicit search method.

    Odoo 19 validates Search View filter domains while loading the registry. A
    computed field without ``store=True`` or ``search=`` is valid for display,
    but it must not be used directly as a Search View domain leaf.
    """
    result = defaultdict(set)
    for tree in parsed.values():
        for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
            assigns = class_assignments(cls)
            model_name = literal(assigns.get("_name"))
            inherited = literal(assigns.get("_inherit"))
            model = model_name if isinstance(model_name, str) else inherited if isinstance(inherited, str) else None
            if not model:
                continue
            for node in cls.body:
                if not isinstance(node, (ast.Assign, ast.AnnAssign)):
                    continue
                value = node.value
                if not isinstance(value, ast.Call) or not call_name(value.func).startswith("fields."):
                    continue
                keywords = {kw.arg: kw.value for kw in value.keywords if kw.arg}
                if "compute" not in keywords:
                    continue
                if literal(keywords.get("store")) is True or "search" in keywords:
                    continue
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    if isinstance(target, ast.Name):
                        result[model].add(target.id)
    return result


def domain_field_names(expression):
    """Extract domain leaf field names without evaluating the expression."""
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        fail(f"Invalid Search View domain expression: {expression!r}: {exc}")
    names = set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Tuple, ast.List)) or not node.elts:
            continue
        first = node.elts[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str) and len(node.elts) >= 3:
            names.add(first.value)
    return names


def collect_view_contracts(xmlfiles, unsearchable_computed):
    view_coverage = defaultdict(set)
    xml_ids = []
    object_buttons = 0
    inline_relations = 0
    inline_fields = 0
    inline_buttons = 0
    search_domain_expressions = 0

    for path in xmlfiles:
        try:
            tree = ET.parse(path)
        except ET.ParseError as exc:
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
        root = tree.getroot()
        for element in root.iter():
            identifier = element.get("id")
            if identifier:
                xml_ids.append(identifier)
            if element.tag == "tree":
                fail(f"Odoo 19 <tree> tag is forbidden: {path.relative_to(ROOT)}")
            if element.tag == "button" and element.get("type") == "object":
                object_buttons += 1

        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model_field = record.find("field[@name='model']")
            arch = record.find("field[@name='arch']")
            if model_field is None or arch is None or not model_field.text:
                continue
            model = model_field.text.strip()
            for child in list(arch):
                if child.tag in {"search", "list", "form", "kanban", "calendar", "pivot", "graph"}:
                    view_coverage[model].add(child.tag)
                    if child.tag == "search":
                        for group in child.findall(".//group"):
                            if group.attrib:
                                fail(
                                    f"Odoo 19 search-view <group> must be plain: {path.relative_to(ROOT)} attrs={group.attrib}"
                                )
                        domain_nodes = [
                            (node, node.get("domain"))
                            for node in child.findall(".//filter")
                            if node.get("domain")
                        ]
                        domain_nodes += [
                            (node, node.get("filter_domain"))
                            for node in child.findall(".//field")
                            if node.get("filter_domain")
                        ]
                        for domain_node, expression in domain_nodes:
                            search_domain_expressions += 1
                            for field_name in domain_field_names(expression):
                                base_field = field_name.split(".", 1)[0]
                                if base_field in unsearchable_computed.get(model, set()):
                                    fail(
                                        "Unsearchable computed field in Search View domain: "
                                        f"{path.relative_to(ROOT)} model={model} "
                                        f"node={domain_node.get('name') or domain_node.tag} "
                                        f"field={base_field} domain={expression}"
                                    )
                    if child.tag == "form":
                        for field in child.findall(".//field"):
                            nested = [c for c in list(field) if c.tag in {"list", "form", "kanban"}]
                            if nested:
                                inline_relations += 1
                                for container in nested:
                                    inline_fields += len(container.findall(".//field"))
                                    inline_buttons += len([
                                        b for b in container.findall(".//button") if b.get("type") == "object"
                                    ])

    duplicates = sorted({identifier for identifier in xml_ids if xml_ids.count(identifier) > 1})
    if duplicates:
        fail(f"Duplicate XML ID(s): {duplicates[:10]}")
    return (
        view_coverage, xml_ids, object_buttons, inline_relations, inline_fields,
        inline_buttons, search_domain_expressions,
    )


def main():
    for name in REQUIRED_ROOT:
        if not (ROOT / name).exists():
            fail(f"Required root file missing: {name}")
    for name in REQUIRED_DOCS:
        if not (ROOT / "docs" / name).exists():
            fail(f"Required guardrail document missing: {name}")

    model_init = (ROOT / "models" / "__init__.py").read_text(encoding="utf-8")
    missing_imports = sorted(name for name in REQUIRED_MODEL_IMPORTS if f"from . import {name}" not in model_init)
    if missing_imports:
        fail(f"Model files are not loaded by models/__init__.py: {missing_imports}")

    backups = [
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*")
        if path.is_file() and path.name[:1].isdigit()
    ]
    if backups:
        fail(f"Digit-prefixed backup artifact is forbidden: {backups[0]}")

    manifest = load_manifest()
    if manifest.get("version") != VERSION:
        fail(f"Version mismatch: {manifest.get('version')}")
    dependencies = manifest.get("depends", [])
    later = set(ORDER[ORDER.index("fleetone_integration") + 1:]) & set(dependencies)
    if later:
        fail(f"Later FleetOne dependency forbidden for addon #38: {sorted(later)}")
    if any("core247" in str(item).lower() for item in dependencies):
        fail("Core247 dependency is forbidden")
    if "fleetone_dashboard" not in dependencies:
        fail("Dashboard #37 predecessor dependency is required")
    for relative in manifest.get("data", []):
        if not (ROOT / relative).exists():
            fail(f"Manifest data file missing: {relative}")

    pyfiles = sorted(path for path in ROOT.rglob("*.py") if "__pycache__" not in path.parts)
    xmlfiles = sorted(ROOT.rglob("*.xml"))
    csvfiles = sorted(ROOT.rglob("*.csv"))

    parsed, model_fields, model_methods, model_kind, constraints, m2m_relations = parse_python_models(pyfiles)
    persistent = {name for name, kind in model_kind.items() if kind == "persistent" and name.startswith("fleetone.integration.")}
    transient = {name for name, kind in model_kind.items() if kind == "transient" and name.startswith("fleetone.integration.")}
    if persistent != OWNED:
        fail(f"Owned persistent model mismatch: missing={sorted(OWNED-persistent)} extra={sorted(persistent-OWNED)}")
    if transient != TRANSIENT:
        fail(f"Transient model mismatch: missing={sorted(TRANSIENT-transient)} extra={sorted(transient-TRANSIENT)}")
    missing_extensions = sorted(EXTENSIONS - set(model_fields) - set(model_methods))
    if missing_extensions:
        fail(f"Required predecessor/standard extensions missing: {missing_extensions}")

    tracker_unit_file = ROOT / "models" / "tracker_unit_inherit.py"
    tracker_rate_file = ROOT / "models" / "tracker_rate_inherit.py"
    unit_tree = parsed[tracker_unit_file]
    rate_tree = parsed[tracker_rate_file]
    if "_prepare_external_integration_payload" not in model_methods["fleetone.tracker.unit"]:
        fail("Tracker Unit _prepare_external_integration_payload() is missing")
    unit_method = next(
        node for cls in unit_tree.body if isinstance(cls, ast.ClassDef)
        for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "_prepare_external_integration_payload"
    )
    unit_keys = method_return_dict_keys(unit_method)
    if not TRACKER_UNIT_KEYS <= unit_keys:
        fail(f"Tracker Unit Integration payload key loss: {sorted(TRACKER_UNIT_KEYS-unit_keys)}")
    if not TRACKER_RATE_FIELDS <= model_fields["fleetone.tracker.rate"]:
        fail(f"Tracker Rate Integration field loss: {sorted(TRACKER_RATE_FIELDS-model_fields['fleetone.tracker.rate'])}")
    if "_prepare_external_rate_payload" not in model_methods["fleetone.tracker.rate"]:
        fail("Tracker Rate _prepare_external_rate_payload() is missing")
    # The original method extends predecessor export payload; its additive keys must remain literal.
    rate_method = next(
        node for cls in rate_tree.body if isinstance(cls, ast.ClassDef)
        for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "_prepare_external_rate_payload"
    )
    rate_text = ast.get_source_segment(tracker_rate_file.read_text(encoding="utf-8"), rate_method) or ""
    for key in TRACKER_RATE_ADDITIVE_KEYS:
        if f'"{key}"' not in rate_text and f"'{key}'" not in rate_text:
            fail(f"Tracker Rate external payload key loss: {key}")
    if "_prepare_rate_export_payload" not in rate_text:
        fail("Tracker Rate external payload must extend the predecessor _prepare_rate_export_payload() contract")

    acl_text = (ROOT / "security" / "ir.model.access.csv").read_text(encoding="utf-8")
    if "access_fleetone_integration_fleetone_integration," not in acl_text:
        fail("Historical Integration ACL XML ID is missing")

    adapter_text = (ROOT / "services" / "adapter_registry.py").read_text(encoding="utf-8")
    adapter_tree = ast.parse(adapter_text)
    # Execute only the constant registry file; it imports no Odoo modules and contains no side effects.
    namespace = {}
    exec(compile(adapter_tree, str(ROOT / "services" / "adapter_registry.py"), "exec"), namespace)
    outbound = namespace["OUTBOUND_ADAPTERS"]
    inbound = namespace["INBOUND_TARGETS"]
    if len(outbound) < 40:
        fail(f"Enterprise outbound adapter catalog unexpectedly small: {len(outbound)}")
    required_outbound = {
        "tracker_unit", "tracker_rate", "vehicle", "vendor", "fuel_ticket", "meter_reading",
        "purchase_order", "stock_picking", "alert_event", "reporting_run", "dashboard_workspace",
    }
    if not required_outbound <= set(outbound):
        fail(f"Required outbound adapter loss: {sorted(required_outbound-set(outbound))}")
    required_inbound = {"generic_webhook", "telemetry_gps", "meter_reading", "fuel_ticket", "purchase_ack", "receipt_ack"}
    if not required_inbound <= set(inbound):
        fail(f"Required inbound adapter loss: {sorted(required_inbound-set(inbound))}")

    event_text = (ROOT / "models" / "integration_event.py").read_text(encoding="utf-8")
    for required in (
        'create_reading_from_source(vehicle,value,reading_date=reading_date,source="api"',
        '"source_kind": "pump_import"', '"tank_id": tank.id', '"fuel_type_id": fuel_type.id',
        "Intentionally no action_validate()/action_post()", "send_json(self.channel_id, self.payload_json)",
    ):
        if required not in event_text:
            fail(f"Owner-safe Integration processor contract missing: {required}")

    outbound_http = (ROOT / "services" / "outbound_http.py").read_text(encoding="utf-8")
    for required in ("class _NoRedirectHandler(HTTPRedirectHandler):", "Allowed Host", "parsed.hostname.lower() != expected_host.lower()"):
        if required not in outbound_http:
            fail(f"Outbound host/redirect hardening missing: {required}")

    channel_text = (ROOT / "models" / "integration_channel.py").read_text(encoding="utf-8")
    for required in (
        "def _authenticate_inbound(self, body, headers):", "rate_limit_per_minute", "def _max_payload_bytes(self):",
        "redact_payload(payload)", "redact_headers(headers, self.api_key_header)",
    ):
        if required not in channel_text:
            fail(f"Inbound security hardening missing: {required}")

    unsearchable_computed = collect_unsearchable_computed_fields(parsed)
    (
        view_coverage, xml_ids, object_buttons, inline_relations, inline_fields,
        inline_buttons, search_domain_expressions,
    ) = collect_view_contracts(xmlfiles, unsearchable_computed)
    for model in OWNED:
        missing = {"search", "list", "form"} - view_coverage.get(model, set())
        if missing:
            fail(f"Dedicated enterprise view coverage missing for {model}: {sorted(missing)}")

    # Parse CSV files completely as a low-cost structural gate.
    for path in csvfiles:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            list(csv.reader(handle))

    test_methods = 0
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        test_methods += sum(1 for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"))
    if test_methods < 70:
        fail(f"Prepared runtime test inventory unexpectedly small: {test_methods}")

    print("FLEETONE_INTEGRATION_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {VERSION}")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"PYTHON_FILES_CHECKED: {len(pyfiles)}")
    print(f"XML_FILES_CHECKED: {len(xmlfiles)}")
    print(f"CSV_FILES_CHECKED: {len(csvfiles)}")
    print(f"OWNED_PERSISTENT_MODELS: {len(OWNED)}")
    print(f"OWNED_TRANSIENT_MODELS: {len(TRANSIENT)}")
    print(f"PREDECESSOR_EXTENSIONS: {len(EXTENSIONS)}/{len(EXTENSIONS)}")
    print(f"OUTBOUND_ADAPTER_TYPES: {len(outbound)}")
    print(f"INBOUND_ADAPTER_TYPES: {len(inbound)}")
    print(f"SEARCH_VIEW_MODELS: {sum('search' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"SEARCH_DOMAIN_EXPRESSIONS_CHECKED: {search_domain_expressions}")
    print("SEARCH_DOMAIN_SEARCHABILITY: PASS")
    print(f"LIST_VIEW_MODELS: {sum('list' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"FORM_VIEW_MODELS: {sum('form' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"ODOO19_CONSTRAINTS_CHECKED: {constraints}")
    print(f"MANY2MANY_RELATIONS_CHECKED: {len(m2m_relations)}")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_relations}")
    print(f"INLINE_RELATION_FIELDS_CHECKED: {inline_fields}")
    print(f"INLINE_RELATION_BUTTONS_CHECKED: {inline_buttons}")
    print(f"OBJECT_BUTTONS_CHECKED: {object_buttons}")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"TEST_METHOD_COUNT: {test_methods}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("DIGIT_PREFIXED_BACKUP_FILES: 0")
    print("UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print(f"TRACKER_UNIT_EXTERNAL_PAYLOAD_KEYS_PRESERVED: {len(TRACKER_UNIT_KEYS)}/{len(TRACKER_UNIT_KEYS)}")
    print(f"TRACKER_RATE_EXTERNAL_FIELDS_PRESERVED: {len(TRACKER_RATE_FIELDS)}/{len(TRACKER_RATE_FIELDS)}")
    print(f"TRACKER_RATE_EXTERNAL_ADDITIVE_KEYS_PRESERVED: {len(TRACKER_RATE_ADDITIVE_KEYS)}/{len(TRACKER_RATE_ADDITIVE_KEYS)}")
    print("HISTORICAL_ACL_XMLID_PRESERVED: YES")
    print("ARBITRARY_DYNAMIC_EXECUTION: FORBIDDEN/PASS")
    print("OWNER_SAFE_METER_API: PASS")
    print("OWNER_SAFE_FUEL_PUMP_DRAFT: PASS")
    print("OUTBOUND_HOST_REDIRECT_GUARD: PASS")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("ODOO_TESTS_EXECUTED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")


if __name__ == "__main__":
    try:
        main()
    except Fail as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
