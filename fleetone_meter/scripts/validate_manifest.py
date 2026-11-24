#!/usr/bin/env python3
"""Deterministic source/static validation for FleetOne Meter.

This validator deliberately does not import Odoo. It verifies package integrity,
preservation contracts, Odoo 19 source patterns, UI/security inventory, dependency
direction, and prepared-test coverage. Runtime acceptance remains a separate gate.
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
MANIFEST_PATH = ROOT / "__manifest__.py"
EXPECTED_VERSION = "19.0.2.2.0"
EXPECTED_STANDARD_DEPS = {"base", "web", "mail", "contacts", "fleet", "uom"}
EXPECTED_FLEETONE_DEPS = {
    "fleetone_base",
    "fleetone_security",
    "fleetone_vendor",
    "fleetone_cost",
    "fleetone_vehicle",
    "fleetone_component",
    "fleetone_driver",
    "fleetone_license_cert",
    "fleetone_license",
    "fleetone_documents",
    "fleetone_tracker",
}
FORBIDDEN_LATER_DEPS = {
    "fleetone_inventory", "fleetone_fluid", "fleetone_fuel", "fleetone_transfer",
    "fleetone_supplies", "fleetone_purchase", "fleetone_tire", "fleetone_pm",
    "fleetone_tickler", "fleetone_repair", "fleetone_workshop",
    "fleetone_maintenance_history", "fleetone_recall", "fleetone_assignment",
    "fleetone_trip", "fleetone_payroll_time", "fleetone_violation",
    "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts",
    "fleetone_reporting", "fleetone_dashboard", "fleetone_integration",
    "fleetone_mobile", "fleetone_ai_predictive",
}

PERSISTENT_MODELS = {
    "fleetone.vehicle.meter",
    "fleetone.vehicle.meter.line",
    "fleetone.meter.replacement",
    "fleetone.meter.rule",
}
TRANSIENT_MODELS = {
    "fleetone.wiz.create.new.meter",
    "fleetone.meter.recalculate.wizard",
    "fleetone.meter.close.gap.wizard",
}

HANDOFF_FIELDS = {
    "fleetone.vehicle.meter": {
        "active", "company_id", "current_date", "current_value",
        "device_install_date", "device_remove_date", "device_serial", "is_primary",
        "last_line_id", "line_ids", "meter_type", "name", "note", "sequence",
        "sync_to_fleet_odometer", "uom", "vehicle_id",
    },
    "fleetone.vehicle.meter.line": {
        "company_id", "date", "delta", "fleet_odometer_id", "meter_id", "note",
        "reference", "source", "state", "value", "vehicle_id",
    },
    "fleetone.wiz.create.new.meter": {
        "carry_pm_schedules", "close_old_date", "close_old_value", "copy_recent_readings",
        "meter_id", "meter_type", "new_device_serial", "new_is_primary", "new_meter_name",
        "new_sync_to_fleet_odometer", "note", "start_new_date", "start_new_value",
        "uom", "vehicle_id",
    },
}
HANDOFF_METHODS = {
    "fleetone.vehicle.meter": {
        "_check_device_dates", "_check_primary_meter", "_compute_company_id",
        "_compute_current_value", "_get_last_posted_line", "_prepare_fleet_odometer_vals",
        "action_open_readings", "create",
    },
    "fleetone.vehicle.meter.line": {
        "_check_monotonic_when_posted", "_compute_delta", "_get_previous_posted_line",
        "action_post", "action_set_to_draft", "action_void", "create", "write",
    },
    "fleetone.wiz.create.new.meter": {
        "_validate_cutover", "action_confirm", "default_get",
    },
}
TRACKER_HISTORY_FIELDS = {
    "meter_bridge_enabled", "meter_validation_state", "meter_validation_note",
    "meter_log_reference", "meter_delta_variance",
}
TRACKER_HISTORY_METHODS = {
    "_prepare_meter_bridge_payload", "action_validate_meter_bridge", "_check_meter_bridge_values",
}
TRACKER_UNIT_PAYLOAD_KEYS = {
    "tracker_unit_id", "vehicle_id", "company_id", "status", "tracker_enabled",
    "current_location_id", "current_location_type", "current_start_datetime",
    "current_duration_hours", "current_duration_days",
}
REQUIRED_COMPAT_FILES = {
    "controllers/__init__.py",
    "controllers/controllers.py",
    "models/models.py",
    "views/views.xml",
    "views/templates.xml",
    "demo/demo.xml",
    "docs/folder_file_structure.md",
}
REQUIRED_DOCS = {
    "docs/FLEETONE_METER_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_METER_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_METER_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_METER_MODEL_OWNERSHIP.md",
    "docs/FLEETONE_METER_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_METER_UI_UX_MATRIX.md",
    "docs/FLEETONE_METER_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_METER_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_METER_CROSS_ADDON_MODEL_BACKLOG.md",
    "docs/FLEETONE_METER_BASELINE_RECONCILIATION.md",
    "docs/ARCHITECTURE.md",
    "docs/SECURITY_MATRIX.md",
    "docs/RUNTIME_TESTING.md",
}
REQUIRED_BUTTON_METHODS = {
    "action_record_reading", "action_replace_meter", "action_set_primary",
    "action_retire", "action_reactivate", "action_open_readings",
    "action_open_replacements", "action_open_unit", "action_open_odometer_entries",
    "action_open_documents", "action_post", "action_set_to_draft", "action_void",
    "action_new_document", "action_validate_meter_bridge", "action_create_meter_reading_from_tracker",
}


def fail(message: str) -> None:
    raise SystemExit(f"VALIDATION FAILED: {message}")


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        fail(f"UTF-8 decode failed: {path.relative_to(ROOT)}: {exc}")


def scalar(node: ast.AST):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def assigned_value(cls: ast.ClassDef, key: str):
    for item in cls.body:
        if not isinstance(item, (ast.Assign, ast.AnnAssign)):
            continue
        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
        for target in targets:
            if isinstance(target, ast.Name) and target.id == key:
                return scalar(item.value)
    return None


def call_name(node: ast.AST) -> str:
    parts: list[str] = []
    current = node
    while isinstance(current, ast.Attribute):
        parts.append(current.attr)
        current = current.value
    if isinstance(current, ast.Name):
        parts.append(current.id)
    return ".".join(reversed(parts))


def model_keys(cls: ast.ClassDef) -> list[str]:
    name = assigned_value(cls, "_name")
    inherit = assigned_value(cls, "_inherit")
    if isinstance(name, str) and name:
        return [name]
    if isinstance(inherit, str) and inherit:
        return [inherit]
    if isinstance(inherit, (list, tuple)):
        return [value for value in inherit if isinstance(value, str)]
    return []


def inventory_python():
    model_fields: dict[str, set[str]] = defaultdict(set)
    model_methods: dict[str, set[str]] = defaultdict(set)
    field_meta: dict[tuple[str, str], dict[str, object]] = {}
    model_class_nodes: dict[str, list[ast.ClassDef]] = defaultdict(list)
    constraint_count = 0
    python_count = 0
    legacy_sql = []

    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT)
        if "__pycache__" in rel.parts:
            continue
        text = read_text(path)
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error: {rel}: {exc}")
        python_count += 1

        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and call_name(node.func) == "models.Constraint":
                constraint_count += 1

        for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
            keys = model_keys(cls)
            if not keys:
                continue
            for key in keys:
                model_class_nodes[key].append(cls)
            for item in cls.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for key in keys:
                        model_methods[key].add(item.name)
                    continue
                if not isinstance(item, (ast.Assign, ast.AnnAssign)):
                    continue
                targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                for target in targets:
                    if not isinstance(target, ast.Name):
                        continue
                    if target.id == "_sql_constraints":
                        legacy_sql.append(f"{rel}:{cls.name}")
                    value = item.value
                    if not isinstance(value, ast.Call):
                        continue
                    func = call_name(value.func)
                    if not func.startswith("fields."):
                        continue
                    meta = {
                        "type": func.split(".", 1)[1],
                        "compute": None,
                        "store": False,
                        "search": None,
                    }
                    for kw in value.keywords:
                        if kw.arg in {"compute", "store", "search"}:
                            meta[kw.arg] = scalar(kw.value)
                    for key in keys:
                        model_fields[key].add(target.id)
                        field_meta[(key, target.id)] = meta

    if legacy_sql:
        fail(f"legacy _sql_constraints remains: {legacy_sql}")
    return model_fields, model_methods, field_meta, model_class_nodes, constraint_count, python_count


def parse_manifest() -> dict:
    if not MANIFEST_PATH.is_file():
        fail("__manifest__.py missing")
    try:
        manifest = ast.literal_eval(read_text(MANIFEST_PATH))
    except Exception as exc:
        fail(f"invalid manifest: {exc}")
    if manifest.get("version") != EXPECTED_VERSION:
        fail(f"manifest version must be {EXPECTED_VERSION}, got {manifest.get('version')}")
    if manifest.get("installable") is not True or manifest.get("application") is not True:
        fail("manifest must remain installable application")
    deps = set(manifest.get("depends") or [])
    expected = EXPECTED_STANDARD_DEPS | EXPECTED_FLEETONE_DEPS
    if deps != expected:
        fail(f"manifest dependency set mismatch; missing={sorted(expected-deps)} extra={sorted(deps-expected)}")
    if deps & FORBIDDEN_LATER_DEPS:
        fail(f"reverse dependency on later FleetOne addons: {sorted(deps & FORBIDDEN_LATER_DEPS)}")
    if any(dep.startswith("core247") for dep in deps):
        fail("Core247 manifest dependency is forbidden")
    return manifest


def hygiene_gate() -> int:
    bad = []
    text_suffixes = {".py", ".xml", ".csv", ".md", ".txt", ".rst", ".yml", ".yaml", ".json"}
    file_count = 0
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if path.name[:1].isdigit():
            bad.append(f"digit-prefix basename: {rel}")
        if path.name == "__pycache__":
            bad.append(f"cache directory: {rel}")
        if path.is_file():
            file_count += 1
            if path.suffix.lower() in {".pyc", ".pyo", ".ssh", ".log", ".tmp", ".swp", ".swo"}:
                bad.append(f"production artifact: {rel}")
            if path.suffix.lower() in text_suffixes or path.name in {"LICENSE"}:
                data = path.read_bytes()
                if data.startswith(b"\xef\xbb\xbf"):
                    bad.append(f"UTF-8 BOM: {rel}")
                if b"\r\n" in data or b"\r" in data:
                    bad.append(f"non-LF line endings: {rel}")
                if data.startswith(b"\n"):
                    bad.append(f"leading blank line: {rel}")
                if path.suffix.lower() == ".xml" and b"<?xml" in data[:100] and not data.startswith(b"<?xml"):
                    bad.append(f"XML declaration not at byte zero: {rel}")
    if bad:
        fail("package hygiene failed: " + "; ".join(bad[:20]))
    return file_count


def active_data_gate(manifest: dict):
    xml_ids: dict[str, str] = {}
    xml_roots: list[tuple[Path, ET.Element]] = []
    xml_count = 0
    csv_count = 0

    for key in ("data", "demo"):
        values = manifest.get(key) or []
        if not isinstance(values, list):
            fail(f"manifest {key} must be a list")
        for rel_text in values:
            path = ROOT / rel_text
            if not path.is_file():
                fail(f"manifest references missing file: {rel_text}")
            if path.suffix.lower() == ".xml":
                try:
                    root = ET.parse(path).getroot()
                except ET.ParseError as exc:
                    fail(f"malformed active XML {rel_text}: {exc}")
                xml_count += 1
                xml_roots.append((path, root))
                for elem in root.iter():
                    xid = elem.attrib.get("id")
                    if not xid:
                        continue
                    if xid in xml_ids:
                        fail(f"duplicate XML ID {xid}: {xml_ids[xid]} and {rel_text}")
                    xml_ids[xid] = rel_text
            elif path.suffix.lower() == ".csv":
                csv_count += 1
                with path.open("r", encoding="utf-8", newline="") as handle:
                    rows = list(csv.reader(handle))
                if not rows:
                    fail(f"empty active CSV: {rel_text}")

    # Parse every XML in the deliverable, including wizard view files already active.
    for path in sorted(ROOT.rglob("*.xml")):
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            fail(f"malformed XML {path.relative_to(ROOT)}: {exc}")
        # Odoo 19: search-view group containers take no legacy attributes.
        for search in root.iter("search"):
            for group in search.iter("group"):
                if group.attrib:
                    fail(
                        f"Odoo 19 search-view <group> has attributes in {path.relative_to(ROOT)}: {group.attrib}"
                    )
            # Generic computed-field searchability guard for locally declared model fields
            # is applied later once field metadata is available.
        if root.find(".//tree") is not None:
            fail(f"legacy <tree> view tag remains in {path.relative_to(ROOT)}; Odoo 19 list views must use <list>")

    return xml_ids, xml_roots, xml_count, csv_count


def view_inventory(xml_roots):
    views: dict[str, set[str]] = defaultdict(set)
    button_methods: set[str] = set()
    statusbar_models: set[str] = set()
    one2many_row_buttons = 0
    for path, root in xml_roots:
        for rec in root.iter("record"):
            if rec.attrib.get("model") != "ir.ui.view":
                continue
            fields_by_name = {field.attrib.get("name"): field for field in rec.findall("field")}
            model_field = fields_by_name.get("model")
            arch = fields_by_name.get("arch")
            model = (model_field.text or "").strip() if model_field is not None and model_field.text else ""
            if not model or arch is None:
                continue
            children = list(arch)
            view_type = children[0].tag if children else "inherit"
            if view_type in {"form", "list", "search", "kanban", "calendar", "graph", "pivot"}:
                views[model].add(view_type)
            for button in arch.iter("button"):
                name = button.attrib.get("name")
                if name and button.attrib.get("type") == "object":
                    button_methods.add(name)
            for field in arch.iter("field"):
                if field.attrib.get("widget") == "statusbar":
                    statusbar_models.add(model)
                # Row buttons are nested under a field with a list child; just count explicit
                # object buttons inside any list rendered under a field.
                for child in list(field):
                    if child.tag == "list":
                        one2many_row_buttons += sum(
                            1 for button in child.iter("button")
                            if button.attrib.get("type") == "object"
                        )
    return views, button_methods, statusbar_models, one2many_row_buttons


def searchability_gate(field_meta):
    # Parse dedicated local model + domain references conservatively.
    bad = []
    for path in sorted(ROOT.rglob("*.xml")):
        root = ET.parse(path).getroot()
        for rec in root.iter("record"):
            if rec.attrib.get("model") != "ir.ui.view":
                continue
            fs = {f.attrib.get("name"): f for f in rec.findall("field")}
            model_f = fs.get("model")
            arch = fs.get("arch")
            model = (model_f.text or "").strip() if model_f is not None and model_f.text else ""
            if not model or arch is None:
                continue
            for filter_node in arch.iter("filter"):
                domain = filter_node.attrib.get("domain", "")
                if not domain:
                    continue
                names = set(re.findall(r"['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]\s*,", domain))
                for name in names:
                    meta = field_meta.get((model, name))
                    if not meta or not meta.get("compute"):
                        continue
                    if meta.get("store") is True or meta.get("search"):
                        continue
                    bad.append(f"{model}.{name} in {path.relative_to(ROOT)}")
    if bad:
        fail(f"unsearchable non-stored computed fields used in XML filter domains: {bad}")


def preservation_gate(model_fields, model_methods, model_class_nodes):
    for model, required in HANDOFF_FIELDS.items():
        missing = required - model_fields.get(model, set())
        if missing:
            fail(f"Vehicle handoff fields missing on {model}: {sorted(missing)}")
    for model, required in HANDOFF_METHODS.items():
        missing = required - model_methods.get(model, set())
        if missing:
            fail(f"Vehicle handoff methods missing on {model}: {sorted(missing)}")

    missing = TRACKER_HISTORY_FIELDS - model_fields.get("fleetone.tracker.history", set())
    if missing:
        fail(f"active Tracker History meter fields missing: {sorted(missing)}")
    missing = TRACKER_HISTORY_METHODS - model_methods.get("fleetone.tracker.history", set())
    if missing:
        fail(f"active Tracker History meter methods missing: {sorted(missing)}")
    if "_prepare_meter_bridge_payload" not in model_methods.get("fleetone.tracker.unit", set()):
        fail("Tracker Unit _prepare_meter_bridge_payload missing")

    # Inspect the method's dict-literal keys so the original active payload contract cannot shrink.
    payload_keys: set[str] = set()
    for cls in model_class_nodes.get("fleetone.tracker.unit", []):
        for item in cls.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "_prepare_meter_bridge_payload":
                for node in ast.walk(item):
                    if isinstance(node, ast.Dict):
                        for key_node in node.keys:
                            key = scalar(key_node) if key_node is not None else None
                            if isinstance(key, str):
                                payload_keys.add(key)
    missing_payload = TRACKER_UNIT_PAYLOAD_KEYS - payload_keys
    if missing_payload:
        fail(f"active Tracker Unit meter bridge payload keys missing: {sorted(missing_payload)}")

    for rel in REQUIRED_COMPAT_FILES | REQUIRED_DOCS:
        if not (ROOT / rel).is_file():
            fail(f"preserved/required file missing: {rel}")

    # Canonical Unit ownership gate.
    all_text = "\n".join(read_text(p) for p in sorted((ROOT / "models").glob("*.py")))
    if re.search(r"_name\s*=\s*['\"]fleetone\.vehicle\.master['\"]", all_text):
        fail("parallel fleetone.vehicle.master is forbidden")


def executable_dependency_gate(manifest: dict):
    # XML references must not point into later addon namespaces or Core247.
    forbidden_prefixes = FORBIDDEN_LATER_DEPS | {"core247", "core247_base", "core247_operating_unit"}
    bad_refs = []
    for path in sorted(ROOT.rglob("*.xml")):
        text = read_text(path)
        for ref in re.findall(r"(?:ref|inherit_id)\s*=\s*['\"]([^'\"]+)['\"]", text):
            prefix = ref.split(".", 1)[0]
            if prefix in forbidden_prefixes or prefix.startswith("core247"):
                bad_refs.append(f"{path.relative_to(ROOT)}:{ref}")
    if bad_refs:
        fail(f"forbidden executable XML references: {bad_refs}")

    # Python imports may not import a later addon or Core247 package.
    bad_imports = []
    for path in sorted(ROOT.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        tree = ast.parse(read_text(path), filename=str(path))
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            for name in names:
                first = name.split(".", 1)[0]
                if first in FORBIDDEN_LATER_DEPS or first.startswith("core247"):
                    bad_imports.append(f"{path.relative_to(ROOT)}:{name}")
    if bad_imports:
        fail(f"forbidden executable Python imports: {bad_imports}")


def security_gate():
    security_text = read_text(ROOT / "security" / "meter_security.xml")
    for xid in (
        "group_fleetone_meter_viewer", "group_fleetone_meter_user",
        "group_fleetone_meter_manager", "group_fleetone_meter_auditor",
        "group_fleetone_meter_admin",
    ):
        if f'id="{xid}"' not in security_text:
            fail(f"required Meter security group missing: {xid}")

    acl_path = ROOT / "security" / "ir.model.access.csv"
    with acl_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 20:
        fail(f"ACL row count must be 20, found {len(rows)}")
    ids = {row.get("id", "") for row in rows}
    if "access_fleetone_meter_fleetone_meter" not in ids:
        fail("legacy Meter ACL XML-ID alias not preserved")

    rules_root = ET.parse(ROOT / "security" / "record_rules.xml").getroot()
    rule_models = set()
    for rec in rules_root.iter("record"):
        if rec.attrib.get("model") != "ir.rule":
            continue
        for field in rec.findall("field"):
            if field.attrib.get("name") == "model_id":
                rule_models.add(field.attrib.get("ref", ""))
    expected = {
        "model_fleetone_vehicle_meter", "model_fleetone_vehicle_meter_line",
        "model_fleetone_meter_replacement", "model_fleetone_meter_rule",
    }
    if rule_models != expected:
        fail(f"company record rule model set mismatch: {sorted(rule_models)}")

    # Code-level immutability gates must be present, not just view groups.
    reading_text = read_text(ROOT / "models" / "meter_reading.py")
    replacement_text = read_text(ROOT / "models" / "meter_replacement.py")
    if "Posted/Void Meter evidence is immutable" not in reading_text:
        fail("backend Posted/Void immutability guard missing")
    if "Replacement evidence is immutable" not in replacement_text:
        fail("backend replacement immutability guard missing")


def ui_gate(views, button_methods, statusbar_models, one2many_row_buttons):
    for model in PERSISTENT_MODELS:
        missing = {"form", "list", "search"} - views.get(model, set())
        if missing:
            fail(f"persistent model {model} missing dedicated views: {sorted(missing)}")
    for model in {"fleetone.vehicle.meter", "fleetone.vehicle.meter.line", "fleetone.meter.replacement"}:
        if model not in statusbar_models:
            fail(f"workflow/evidence model missing statusbar: {model}")
    missing_buttons = REQUIRED_BUTTON_METHODS - button_methods
    if missing_buttons:
        fail(f"required enterprise action buttons missing from XML: {sorted(missing_buttons)}")
    if one2many_row_buttons < 3:
        fail(f"expected at least 3 One2many row object buttons, found {one2many_row_buttons}")

    # Tracker History predecessor has no button_box. Meter must create one rather than XPath a missing node.
    tracker_view = read_text(ROOT / "views" / "tracker_history_views.xml")
    if "//div[@name='button_box']" in tracker_view or '//div[@name="button_box"]' in tracker_view:
        fail("Tracker History Meter view incorrectly assumes predecessor button_box exists")
    if 'name="button_box"' not in tracker_view:
        fail("Tracker History Meter view must insert its own smart-button box")


def docs_guardrail_gate():
    path = ROOT / "docs" / "FLEETONE_METER_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md"
    text = read_text(path)
    required_labels = [
        "PROJECT IDENTITY PREFLIGHT — HARD GATE 0",
        "HARD GATE 1 — CODEX BUKAN ARCHITECT",
        "HARD GATE 2 — EXISTING FUNCTION PRESERVATION",
        "HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS",
        "HARD GATE 4 — FULL STRUCTURAL INVENTORY",
        "HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE",
        "HARD GATE 6 — PROFESSIONAL FORM DESIGN",
        "HARD GATE 7 — UI/UX MATRIX PER MODEL",
        "HARD GATE 8 — SEARCH VIEW WAJIB",
        "HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY",
        "HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI",
        "HARD GATE 12 — CODE STYLE HUMAN FRIENDLY",
        "HARD GATE 13 — COMMENTS YANG BERGUNA",
        "HARD GATE 14 — CODEX RETRY LIMIT",
        "HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX",
    ]
    for label in required_labels:
        if label not in text:
            fail(f"Guardrail label missing: {label}")
    if re.search(r"HARD GATE 11\b", text):
        fail("HARD GATE 11 must remain intentionally absent")
    if "CODEX_EXECUTED: NO" not in text:
        fail("Guardrail must record CODEX_EXECUTED: NO")


def test_gate() -> tuple[int, int]:
    test_methods = []
    test_files = 0
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        test_files += 1
        tree = ast.parse(read_text(path), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                test_methods.append(f"{path.name}:{node.name}")
    if len(test_methods) < 48:
        fail(f"prepared test method count must preserve at least 48 baseline tests, found {len(test_methods)}")
    if len(set(test_methods)) != len(test_methods):
        fail("duplicate test method identities detected")
    return test_files, len(test_methods)


def main() -> int:
    manifest = parse_manifest()
    file_count = hygiene_gate()
    xml_ids, xml_roots, active_xml_count, active_csv_count = active_data_gate(manifest)
    model_fields, model_methods, field_meta, model_class_nodes, constraint_count, python_count = inventory_python()
    preservation_gate(model_fields, model_methods, model_class_nodes)
    executable_dependency_gate(manifest)
    searchability_gate(field_meta)
    security_gate()
    views, button_methods, statusbar_models, o2m_buttons = view_inventory(xml_roots)
    ui_gate(views, button_methods, statusbar_models, o2m_buttons)
    docs_guardrail_gate()
    test_files, test_method_count = test_gate()

    missing_persistent = PERSISTENT_MODELS - set(model_class_nodes)
    if missing_persistent:
        fail(f"persistent Meter models missing: {sorted(missing_persistent)}")
    missing_transient = TRANSIENT_MODELS - set(model_class_nodes)
    if missing_transient:
        fail(f"transient Meter models missing: {sorted(missing_transient)}")
    if constraint_count < 9:
        fail(f"expected at least 9 Odoo 19 models.Constraint declarations, found {constraint_count}")

    print("PROJECT_IDENTITY_PREFLIGHT: PASS")
    print("ADDON: fleetone_meter")
    print(f"VERSION: {EXPECTED_VERSION}")
    print("DEVELOPMENT_ORDER: 12")
    print("BACKUP_BASENAME_GATE: PASS")
    print("MANIFEST_DEPENDENCY_GATE: PASS")
    print("DEPENDENCY_DIRECTION_1_TO_11_ONLY: PASS")
    print("CORE247_DEPENDENCY: FORBIDDEN")
    print("CORE247_INTEGRATION: NOT_APPLICABLE")
    print("PYTHON_AST_GATE: PASS")
    print("XML_CSV_GATE: PASS")
    print("ODOO19_SEARCH_VIEW_GATE: PASS")
    print("COMPUTED_SEARCHABILITY_GATE: PASS")
    print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
    print(f"MODELS_CONSTRAINT_COUNT: {constraint_count}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("VEHICLE_METER_HANDOFF_RECONCILIATION: PASS")
    print("TRACKER_METER_HANDOFF_RECONCILIATION: PASS")
    print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
    print("MODEL_OWNERSHIP_GATE: PASS")
    print("CANONICAL_UNIT_MASTER: fleet.vehicle")
    print(f"PERSISTENT_METER_MODELS: {len(PERSISTENT_MODELS)}")
    print(f"TRANSIENT_METER_MODELS: {len(TRANSIENT_MODELS)}")
    print("SECURITY_BACKEND_GATE: PASS")
    print("UI_UX_GATE: PASS")
    print("FORM_LIST_SEARCH_GATE: PASS")
    print(f"ONE2MANY_ROW_BUTTON_COUNT: {o2m_buttons}")
    print("DOCUMENTATION_GUARDRAIL_GATE: PASS")
    print("HARD_GATE_11: INTENTIONALLY_ABSENT")
    print(f"XML_ID_COUNT: {len(xml_ids)}")
    print("ACL_ID_COUNT: 20")
    print(f"ACTIVE_MANIFEST_XML_COUNT: {active_xml_count}")
    print(f"ACTIVE_MANIFEST_CSV_COUNT: {active_csv_count}")
    print(f"PYTHON_FILE_COUNT: {python_count}")
    print(f"TEST_FILE_COUNT: {test_files}")
    print(f"TEST_METHOD_COUNT: {test_method_count}")
    print(f"PACKAGE_FILE_COUNT: {file_count}")
    print("CODEX_EXECUTED: NO")
    print("RUNTIME_EXECUTED: NO")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("ODOO_TESTS_EXECUTED: NO")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

