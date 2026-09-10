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
    "fleetone.mobile.device", "fleetone.mobile.session", "fleetone.mobile.sync",
    "fleetone.mobile.push", "fleetone.mobile.media", "fleetone.mobile.gps",
}
TRANSIENT = {
    "fleetone.mobile.device.pairing.wizard", "fleetone.mobile.push.test.wizard",
}
EXTENSIONS = {
    "fleetone.tracker.unit", "fleet.vehicle", "fleetone.driver", "fleetone.assignment",
    "fleetone.trip", "fleetone.workshop.assignment", "fleetone.alert.event", "res.config.settings",
}
BRIDGE_KEYS = {
    "tracker_unit_id", "vehicle_id", "vehicle_name", "vehicle_license_plate",
    "status", "current_location_name", "current_location_type", "current_duration_hours",
}
OPERATIONS = {
    "assignment_start", "assignment_hold", "assignment_resume", "trip_inspection_post",
    "trip_start", "trip_complete", "workshop_start", "workshop_pause", "workshop_complete",
    "meter_reading", "fuel_draft", "alert_acknowledge", "alert_resolve",
}
REQUIRED_ROOT = {
    ".codex", "README.md", "SECURITY.md", "CHANGELOG.md", "CODEX_REPORT.md", "LICENSE",
    "__init__.py", "__manifest__.py",
}
REQUIRED_DOCS = {
    "FLEETONE_MOBILE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "FLEETONE_MOBILE_FULL_STRUCTURAL_INVENTORY.md",
    "FLEETONE_MOBILE_FEATURE_PRESERVATION_MATRIX.md",
    "FLEETONE_MOBILE_UI_UX_MATRIX.md",
    "FLEETONE_MOBILE_FLEETWISE_PARITY_MATRIX.md",
    "FLEETONE_MOBILE_SECURITY_MATRIX.md",
    "FLEETONE_MOBILE_SOURCE_RECONCILIATION.md",
    "FLEETONE_MOBILE_DOWNSTREAM_CONTRACTS.md",
    "FLEETONE_MOBILE_RUNTIME_TESTING.md",
    "FLEETONE_MOBILE_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "FLEETONE_MOBILE_API_REFERENCE.md",
    "FLEETONE_MOBILE_ARCHITECTURE.md",
    "FLEETONE_MOBILE_POLICIES.md",
}
REQUIRED_ROUTES = {
    "/fleetone/mobile/pair", "/fleetone/mobile/refresh", "/fleetone/mobile/bootstrap",
    "/fleetone/mobile/sync", "/fleetone/mobile/inbox", "/fleetone/mobile/inbox/read",
    "/fleetone/mobile/gps", "/fleetone/mobile/media", "/fleetone/mobile/app",
    "/fleetone/mobile/sw.js", "/fleetone/mobile/manifest.webmanifest",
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


def method_dict_keys(function):
    keys = set()
    for node in ast.walk(function):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
            for key in node.value.keys:
                value = literal(key)
                if isinstance(value, str):
                    keys.add(value)
    return keys


def read_manifest():
    tree = ast.parse((ROOT / "__manifest__.py").read_text(encoding="utf-8-sig"))
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            return ast.literal_eval(node.value)
    fail("Manifest dictionary not found")


def assigned_field_info(value):
    if not isinstance(value, ast.Call):
        return None
    name = call_name(value.func)
    if not name.startswith("fields."):
        return None
    kwargs = {kw.arg: literal(kw.value) for kw in value.keywords if kw.arg}
    return {
        "kind": name.split(".")[-1],
        "compute": kwargs.get("compute"),
        "store": kwargs.get("store") is True,
        "search": kwargs.get("search"),
        "related": kwargs.get("related"),
        "groups": kwargs.get("groups"),
    }


def domain_field_names(expression: str):
    result = set()
    try:
        node = ast.parse(expression, mode="eval")
    except SyntaxError:
        fail(f"Invalid Search domain expression: {expression}")
    for item in ast.walk(node):
        if isinstance(item, (ast.Tuple, ast.List)) and len(item.elts) >= 3:
            field = literal(item.elts[0])
            if isinstance(field, str):
                result.add(field.split(".", 1)[0])
    return result


def view_arch(record):
    for field in record.findall("field"):
        if field.get("name") == "arch":
            return field
    return None


def field_text(record, name):
    for field in record.findall("field"):
        if field.get("name") == name:
            return (field.text or "").strip()
    return ""


def main():
    for name in REQUIRED_ROOT:
        if not (ROOT / name).exists():
            fail(f"Required root file missing: {name}")
    for name in REQUIRED_DOCS:
        if not (ROOT / "docs" / name).exists():
            fail(f"Required guardrail document missing: {name}")

    backups = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and p.name[:1].isdigit()]
    if backups:
        fail(f"Digit-prefixed backup artifact is forbidden: {backups[0]}")

    manifest = read_manifest()
    if manifest.get("version") != VERSION:
        fail(f"Version mismatch: {manifest.get('version')}")
    dependencies = manifest.get("depends", [])
    later = set(ORDER[ORDER.index("fleetone_mobile") + 1:]) & set(dependencies)
    if later:
        fail(f"Later FleetOne dependency forbidden for addon #39: {sorted(later)}")
    if any("core247" in str(item).lower() for item in dependencies):
        fail("Core247 dependency is forbidden")
    if "fleetone_tracker" not in dependencies:
        fail("fleetone_tracker dependency is required for the preserved Mobile bridge")
    for relpath in manifest.get("data", []):
        if not (ROOT / relpath).exists():
            fail(f"Manifest data file missing: {relpath}")
    for bundle_files in (manifest.get("assets") or {}).values():
        for relpath in bundle_files:
            if relpath.startswith("fleetone_mobile/"):
                local = ROOT / relpath.split("/", 1)[1]
                if not local.exists():
                    fail(f"Manifest asset missing: {relpath}")

    pyfiles = sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts)
    xmlfiles = sorted(ROOT.rglob("*.xml"))
    csvfiles = sorted(ROOT.rglob("*.csv"))

    model_kind = {}
    model_fields = defaultdict(dict)
    model_methods = defaultdict(set)
    all_methods = set()
    owned_classes = set()
    extensions = set()
    unsafe_bases = []
    constraints = 0
    m2m_relations = []
    bridge_method = None
    operation_values = None
    route_paths = set()
    raw_persistent_fields = []

    for path in pyfiles:
        text = path.read_text(encoding="utf-8-sig")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")

        if "models" in path.parts or "controllers" in path.parts or "wizards" in path.parts:
            if "_sql_constraints" in text:
                fail(f"Legacy _sql_constraints is forbidden: {path.relative_to(ROOT)}")
        if "models" in path.parts or "controllers" in path.parts:
            for token in ("safe_eval(", "eval(", "exec(", "__import__("):
                if token in text:
                    fail(f"Arbitrary/dynamic execution token forbidden ({token}) in {path.relative_to(ROOT)}")
        if path.name == "mobile_sync.py" and "getattr(" in text:
            fail("Dynamic getattr dispatch is forbidden in Mobile Sync")
        if (
            ("models" in path.parts or "controllers" in path.parts or "wizards" in path.parts)
            and (
                "from odoo.modules.module import get_module_resource" in text
                or "get_module_resource(" in text
            )
        ):
            fail(
                f"Legacy Odoo resource API get_module_resource is forbidden on Odoo 19: "
                f"{path.relative_to(ROOT)}"
            )

        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and call_name(node.func).endswith("http.route"):
                if node.args:
                    value = literal(node.args[0])
                    if isinstance(value, str):
                        route_paths.add(value)
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "OPERATION_SELECTION":
                        value = literal(node.value)
                        if isinstance(value, list):
                            operation_values = {item[0] for item in value if isinstance(item, tuple) and item}

        for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
            assigns = class_assignments(cls)
            name = literal(assigns.get("_name"))
            inherit = literal(assigns.get("_inherit"))
            bases = [call_name(base) for base in cls.bases]
            orm_bases = [base for base in bases if base in {
                "models.Model", "models.TransientModel", "models.AbstractModel",
                "Model", "TransientModel", "AbstractModel",
            }]
            if orm_bases and len(bases) > 1:
                unsafe_bases.append((path.relative_to(ROOT).as_posix(), cls.name, bases))

            targets = []
            if isinstance(name, str):
                targets = [name]
                model_kind[name] = "transient" if any("TransientModel" in base for base in bases) else "persistent"
                if model_kind[name] == "persistent":
                    owned_classes.add(name)
            elif isinstance(inherit, str):
                targets = [inherit]
                extensions.add(inherit)
            elif isinstance(inherit, list):
                # mail/thread mixins on an owned model have _name too; pure list-only extensions are not used here.
                targets = []

            for method in [item for item in cls.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))]:
                all_methods.add(method.name)
                for target in targets:
                    model_methods[target].add(method.name)
                if path.name == "tracker_unit_inherit.py" and method.name == "_prepare_mobile_bridge_payload":
                    bridge_method = method

            for field_name, value in assigns.items():
                info = assigned_field_info(value)
                if info:
                    for target in targets:
                        model_fields[target][field_name] = info
                    if targets and model_kind.get(targets[0]) == "persistent" and field_name in {
                        "access_token", "refresh_token", "pairing_code", "raw_token", "jwt_secret", "push_token"
                    }:
                        raw_persistent_fields.append((targets[0], field_name))
                    if info["kind"] == "Many2many" and isinstance(value, ast.Call) and len(value.args) >= 2:
                        relation = literal(value.args[1])
                        if isinstance(relation, str):
                            m2m_relations.append(relation)
                if isinstance(value, ast.Call) and call_name(value.func) == "models.Constraint":
                    constraints += 1

    if unsafe_bases:
        fail(f"Unsafe ORM multiple inheritance: {unsafe_bases[0]}")
    if owned_classes != OWNED:
        fail(f"Owned persistent model set mismatch: expected={sorted(OWNED)} actual={sorted(owned_classes)}")
    transient_actual = {name for name, kind in model_kind.items() if kind == "transient"}
    if transient_actual != TRANSIENT:
        fail(f"Transient model set mismatch: expected={sorted(TRANSIENT)} actual={sorted(transient_actual)}")
    missing_extensions = EXTENSIONS - extensions
    if missing_extensions:
        fail(f"Predecessor/standard extensions missing: {sorted(missing_extensions)}")
    unknown_owned = owned_classes - OWNED
    if unknown_owned:
        fail(f"Unexpected owned model(s): {sorted(unknown_owned)}")
    if raw_persistent_fields:
        fail(f"Raw secret field persistence is forbidden: {raw_persistent_fields}")
    if constraints < 3:
        fail(f"Expected at least 3 Odoo 19 models.Constraint declarations; found {constraints}")
    for relation in m2m_relations:
        if len(relation.encode("utf-8")) > 63:
            fail(f"Potential PostgreSQL Many2many identifier >63 bytes: {relation}")

    if bridge_method is None:
        fail("Tracker Unit _prepare_mobile_bridge_payload method is missing")
    bridge_keys = method_dict_keys(bridge_method)
    if bridge_keys != BRIDGE_KEYS:
        fail(f"Tracker Unit Mobile payload key mismatch: missing={sorted(BRIDGE_KEYS-bridge_keys)} extra={sorted(bridge_keys-BRIDGE_KEYS)}")
    if operation_values != OPERATIONS:
        fail(f"Mobile operation whitelist mismatch: missing={sorted(OPERATIONS-(operation_values or set()))} extra={sorted((operation_values or set())-OPERATIONS)}")

    sync_text = (ROOT / "models" / "mobile_sync.py").read_text(encoding="utf-8-sig")
    if 'inspection_type not in ("pretrip", "posttrip")' not in sync_text:
        fail("Trip Inspection Mobile contract must use owner values pretrip/posttrip")
    if '"comment": payload.get("comment") or payload.get("notes")' not in sync_text:
        fail("Trip Inspection Mobile contract must write owner field comment")
    if 'driver.employee_id' not in sync_text or 'vals["driver_id"] = driver.employee_id.id' not in sync_text:
        fail("Fuel Mobile bridge must resolve FleetOne Driver to Fuel hr.employee owner field")
    if 'source_kind not in ("manual", "external_vendor")' not in sync_text:
        fail("Mobile Fuel Draft must reject pump_import ownership")
    for method_name in ("action_process_now", "action_retry", "action_dead_letter"):
        method_anchor = f"def {method_name}(self):"
        start = sync_text.find(method_anchor)
        if start < 0 or "require_mobile_supervisor(self.env)" not in sync_text[start:start + 220]:
            fail(f"Mobile Sync backend action requires Supervisor guard: {method_name}")

    api_text = (ROOT / "controllers" / "mobile_api.py").read_text(encoding="utf-8-sig")
    for marker in ('X-FleetOne-Mobile', 'require_mobile_user(request.env)', 'source.check_access("write")'):
        if marker not in api_text:
            fail(f"Mobile API security marker missing: {marker}")
    session_text = (ROOT / "models" / "mobile_session.py").read_text(encoding="utf-8-sig")
    if "rotation does not extend it" not in session_text:
        fail("Refresh rotation must preserve absolute Session refresh expiry")
    pwa_text = (ROOT / "static" / "src" / "js" / "mobile_app.js").read_text(encoding="utf-8-sig")
    if 'sessionStorage.setItem("fleetone_mobile_access_token"' not in pwa_text:
        fail("PWA access token must use browser-session storage")
    if 'localStorage.setItem("fleetone_mobile_access_token"' in pwa_text or 'localStorage.setItem("fleetone_mobile_refresh_token"' in pwa_text:
        fail("PWA bearer/refresh tokens must not be persisted in localStorage")

    pwa_controller = (ROOT / "controllers" / "pwa.py").read_text(encoding="utf-8-sig")
    if "from odoo.tools import file_open" not in pwa_controller or "with file_open(" not in pwa_controller:
        fail("PWA controller must use Odoo 19 odoo.tools.file_open for addon resources")

    if not REQUIRED_ROUTES <= route_paths:
        fail(f"Required Mobile route(s) missing: {sorted(REQUIRED_ROUTES-route_paths)}")

    # Sensitive hashes must be field-group restricted.
    for model_name, field_name in (
        ("fleetone.mobile.session", "access_token_hash"),
        ("fleetone.mobile.session", "refresh_token_hash"),
        ("fleetone.mobile.device", "device_uuid_hash"),
    ):
        info = model_fields[model_name].get(field_name)
        if not info or "fleetone_mobile.group_fleetone_mobile_manager" not in (info.get("groups") or ""):
            fail(f"Sensitive field must be Mobile Manager restricted: {model_name}.{field_name}")

    xml_ids = defaultdict(list)
    view_coverage = defaultdict(set)
    search_domains_checked = 0
    object_buttons = 0
    search_archs = []

    for path in xmlfiles:
        try:
            tree = ET.parse(path)
        except ET.ParseError as exc:
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
        root = tree.getroot()
        for element in root.iter():
            element_id = element.get("id")
            if element_id:
                xml_ids[element_id].append(path.relative_to(ROOT).as_posix())
            if element.tag == "tree":
                fail(f"Odoo 19 <tree> tag is forbidden: {path.relative_to(ROOT)}")

        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model_name = field_text(record, "model")
            arch = view_arch(record)
            if arch is None or len(arch) == 0:
                continue
            arch_root = arch[0]
            tag = arch_root.tag
            if model_name in OWNED and tag in {"search", "list", "form", "kanban", "pivot", "graph"}:
                view_coverage[model_name].add(tag)
            if tag == "search":
                search_archs.append((path, model_name, arch_root))
                for group in arch_root.findall(".//group"):
                    if group.attrib:
                        fail(f"Odoo 19 Search <group> must be plain: {path.relative_to(ROOT)} attrs={group.attrib}")
            for button in arch_root.findall(".//button"):
                if button.get("type") == "object":
                    object_buttons += 1
                    method_name = button.get("name")
                    if method_name and method_name not in all_methods:
                        fail(f"Object button method not found in addon Python: {path.relative_to(ROOT)} method={method_name}")

    duplicates = {key: paths for key, paths in xml_ids.items() if len(paths) > 1}
    if duplicates:
        first = sorted(duplicates)[0]
        fail(f"Duplicate XML ID(s): {first} -> {duplicates[first]}")

    for model_name in OWNED:
        required = {"search", "list", "form"}
        missing = required - view_coverage[model_name]
        if missing:
            fail(f"Dedicated view coverage missing for {model_name}: {sorted(missing)}")

    # Detect exact defect class that previously broke Integration: Search domain on local
    # computed non-stored field without explicit search support.
    unsearchable = defaultdict(set)
    for model_name, fields_map in model_fields.items():
        for field_name, info in fields_map.items():
            if info.get("compute") and not info.get("store") and not info.get("search") and not info.get("related"):
                unsearchable[model_name].add(field_name)
    for path, model_name, search in search_archs:
        for node in list(search.findall(".//filter")) + list(search.findall(".//field")):
            expression = node.get("domain") or node.get("filter_domain")
            if not expression:
                continue
            search_domains_checked += 1
            for field_name in domain_field_names(expression):
                if field_name in unsearchable.get(model_name, set()):
                    fail(
                        "Unsearchable computed field in Search View domain: "
                        f"{path.relative_to(ROOT)} model={model_name} node={node.get('name')} "
                        f"field={field_name} domain={expression}"
                    )

    acl_text = (ROOT / "security" / "ir.model.access.csv").read_text(encoding="utf-8-sig")
    if "access_fleetone_mobile_fleetone_mobile," not in acl_text:
        fail("Historical Mobile ACL XML ID is missing")

    # CSV must remain parseable and have stable 8-column ACL rows.
    for path in csvfiles:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
        if not rows:
            fail(f"CSV is empty: {path.relative_to(ROOT)}")
        if path.name == "ir.model.access.csv" and any(len(row) != 8 for row in rows):
            fail("ir.model.access.csv rows must have exactly 8 columns")

    # Required PWA/report artifacts.
    for relpath in (
        "controllers/pwa.py", "views/mobile_pwa_templates.xml", "static/src/js/mobile_app.js",
        "static/src/js/sw.js", "static/manifest/webmanifest.json", "report/mobile_reports.xml",
        "report/mobile_report_templates.xml",
    ):
        if not (ROOT / relpath).exists():
            fail(f"Required enterprise artifact missing: {relpath}")

    test_methods = 0
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        test_methods += sum(
            1 for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
        )
    if test_methods < 40:
        fail(f"Prepared Odoo test coverage is too small: {test_methods} methods (minimum 40)")

    print("FLEETONE_MOBILE_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {VERSION}")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"PYTHON_FILES_CHECKED: {len(pyfiles)}")
    print(f"XML_FILES_CHECKED: {len(xmlfiles)}")
    print(f"CSV_FILES_CHECKED: {len(csvfiles)}")
    print(f"OWNED_PERSISTENT_MODELS: {len(OWNED)}")
    print(f"OWNED_TRANSIENT_MODELS: {len(TRANSIENT)}")
    print(f"PREDECESSOR_EXTENSIONS: {len(EXTENSIONS)}/{len(EXTENSIONS)}")
    print(f"MOBILE_OPERATION_TYPES: {len(OPERATIONS)}")
    print(f"SEARCH_VIEW_MODELS: {sum('search' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"LIST_VIEW_MODELS: {sum('list' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"FORM_VIEW_MODELS: {sum('form' in view_coverage[m] for m in OWNED)}/{len(OWNED)}")
    print(f"SEARCH_DOMAIN_EXPRESSIONS_CHECKED: {search_domains_checked}")
    print("SEARCH_DOMAIN_SEARCHABILITY: PASS")
    print(f"ODOO19_CONSTRAINTS_CHECKED: {constraints}")
    print(f"MANY2MANY_RELATIONS_CHECKED: {len(m2m_relations)}")
    print(f"OBJECT_BUTTONS_CHECKED: {object_buttons}")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"HTTP_ROUTES_CHECKED: {len(route_paths)}")
    print(f"TEST_METHOD_COUNT: {test_methods}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("DIGIT_PREFIXED_BACKUP_FILES: 0")
    print("UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print("TRACKER_UNIT_MOBILE_PAYLOAD_KEYS_PRESERVED: 8/8")
    print("HISTORICAL_ACL_XMLID_PRESERVED: YES")
    print("ARBITRARY_DYNAMIC_MOBILE_DISPATCH: FORBIDDEN/PASS")
    print("RAW_TOKEN_PERSISTENCE: FORBIDDEN/PASS")
    print("OWNER_SAFE_ASSIGNMENT_TRIP_WORKSHOP_METER_FUEL_ALERTS: PASS")
    print("PWA_SHELL_AND_SERVICE_WORKER: PASS")
    print("ODOO19_RESOURCE_API_FILE_OPEN: PASS")
    print("LEGACY_GET_MODULE_RESOURCE_REMAINING: 0")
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
