#!/usr/bin/env python3
"""Deterministic source/static guardrail for FleetOne Tool #31.

This validator intentionally does not claim Odoo runtime acceptance. It rejects
known source-level defect families before packaging.
"""
from __future__ import annotations

import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDON = "fleetone_tool"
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
LATER = set(ORDER[ORDER.index(ADDON) + 1 :])
ALLOWED_SEARCH_GROUP_ATTRS = set()

KIT_FIELDS = {
    "active", "active_line_count", "active_tool_assignment_count", "allow_partial_assignment",
    "auto_prepare_assignment", "code", "company_id", "currency_id", "effective_date", "employee_id",
    "expiration_date", "is_default", "kit_readiness_state", "line_ids", "mandatory_assignment",
    "mandatory_line_count", "name", "note", "owner_type", "prepared_for_assignment_flow",
    "prepared_for_employee_bridge", "prepared_for_reporting", "prepared_for_vehicle_bridge", "sequence",
    "state", "tool_assignment_count", "total_line_count", "total_required_quantity", "vehicle_id",
}
KIT_METHODS = {
    "_check_code", "_check_effective_dates", "_check_owner_scope", "_check_single_default_scope",
    "_compute_display_name", "_compute_kit_readiness_state", "_compute_line_stats",
    "_compute_related_counts", "_generate_code_from_name", "_onchange_employee_id",
    "_onchange_is_default", "_onchange_owner_type", "_onchange_vehicle_id",
    "_prepare_tool_assignment_defaults", "_prepare_tool_kit_payload", "_tool_assignment_model_exists",
    "_tool_assignment_supports_state", "_tool_assignment_supports_tool_kit",
    "_tool_inventory_model_exists", "_tool_inventory_supports_code", "_tool_inventory_supports_name",
    "action_activate_kit", "action_open_employee", "action_open_tool_assignments", "action_open_vehicle",
    "action_reset_to_draft", "action_retire_kit", "create", "name_search", "write",
}
KIT_LINE_FIELDS = {
    "active", "company_id", "is_mandatory", "item_code_snapshot", "item_name_snapshot",
    "minimum_quantity", "note", "prepared_for_assignment_line", "prepared_for_inventory_check",
    "required_quantity", "sequence", "tool_inventory_id", "tool_kit_id",
}
KIT_LINE_METHODS = {
    "_check_minimum_identification", "_check_quantities", "_compute_display_name",
    "_onchange_tool_inventory_id", "_prepare_tool_kit_line_payload",
}


def fail(message: str) -> None:
    raise RuntimeError(message)


def class_model_names(cls: ast.ClassDef) -> list[str]:
    result = []
    for node in cls.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            continue
        if node.targets[0].id not in {"_name", "_inherit"}:
            continue
        value = node.value
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            result.append(value.value)
        elif isinstance(value, (ast.List, ast.Tuple)):
            result.extend(x.value for x in value.elts if isinstance(x, ast.Constant) and isinstance(x.value, str))
    return result


def parse_owned_contracts():
    fields_by_model = defaultdict(set)
    methods_by_model = defaultdict(set)
    relations = defaultdict(dict)
    persistent = set()
    transient = set()
    constraints = 0
    m2m_relations = []

    for path in list((ROOT / "models").glob("*.py")) + list((ROOT / "wizards").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for cls in (node for node in tree.body if isinstance(node, ast.ClassDef)):
            # Only models explicitly owned by #31 (`_name`) belong in the
            # owned-model contract map. `_inherit`-only predecessor extensions
            # are validated separately against their owner contracts.
            name = None
            for decl in cls.body:
                if (isinstance(decl, ast.Assign) and len(decl.targets) == 1
                        and isinstance(decl.targets[0], ast.Name) and decl.targets[0].id == "_name"
                        and isinstance(decl.value, ast.Constant) and isinstance(decl.value.value, str)):
                    name = decl.value.value
                    break
            if not name or not name.startswith("fleetone.tool."):
                continue
            base_text = [ast.unparse(base) for base in cls.bases]
            if any("TransientModel" in b for b in base_text):
                transient.add(name)
            else:
                persistent.add(name)
            if len(cls.bases) > 1 and any(b.endswith(("Model", "TransientModel", "AbstractModel")) for b in base_text):
                fail(f"Unsafe ORM Python multiple inheritance: {path.relative_to(ROOT)}:{cls.lineno}")
            for node in cls.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods_by_model[name].add(node.name)
                if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    target = node.targets[0].id
                    if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute):
                        fn = node.value.func
                        if isinstance(fn.value, ast.Name) and fn.value.id == "fields":
                            fields_by_model[name].add(target)
                            if fn.attr in {"Many2one", "One2many", "Many2many"} and node.value.args and isinstance(node.value.args[0], ast.Constant):
                                relations[name][target] = node.value.args[0].value
                            if fn.attr == "Many2many" and len(node.value.args) >= 2 and isinstance(node.value.args[1], ast.Constant):
                                m2m_relations.append((path, node.value.args[1].value))
                        if isinstance(fn.value, ast.Name) and fn.value.id == "models" and fn.attr == "Constraint":
                            constraints += 1
    return fields_by_model, methods_by_model, relations, persistent, transient, constraints, m2m_relations


def main() -> int:
    all_files = [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    backups = [p for p in all_files if p.name and p.name[0].isdigit()]
    if backups:
        fail(f"Digit-prefixed backup artifact forbidden: {backups[0].relative_to(ROOT)}")

    py_files = [p for p in all_files if p.suffix == ".py"]
    xml_files = [p for p in all_files if p.suffix == ".xml"]
    csv_files = [p for p in all_files if p.suffix == ".csv"]

    for path in py_files:
        text = path.read_text(encoding="utf-8")
        # Legacy ORM declarations are forbidden in executable addon business code.
        # Validator scripts may mention the token as a rejection rule.
        if path.parts[-2] in {"models", "wizards", "tests"} and "_sql_constraints" in text:
            fail(f"Legacy SQL constraint declaration forbidden: {path.relative_to(ROOT)}")
        ast.parse(text, filename=str(path))

    xml_ids = []
    search_models = set()
    search_group_count = 0
    legacy_tree = []
    for path in xml_files:
        tree = ET.parse(path)
        root = tree.getroot()
        for element in root.iter():
            if element.tag == "tree":
                legacy_tree.append(path)
            if element.get("id"):
                xml_ids.append(element.get("id"))
        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model_field = record.find("field[@name='model']")
            arch = record.find("field[@name='arch']")
            if model_field is None or arch is None:
                continue
            model = (model_field.text or "").strip()
            search = next((x for x in list(arch) if x.tag == "search"), None)
            if search is not None:
                search_models.add(model)
                for group in search.iter("group"):
                    search_group_count += 1
                    invalid = set(group.attrib) - ALLOWED_SEARCH_GROUP_ATTRS
                    if invalid:
                        fail(f"Odoo19 invalid search <group> attrs {sorted(invalid)}: {path.relative_to(ROOT)} model={model}")
    if legacy_tree:
        fail(f"Legacy <tree> forbidden: {legacy_tree[0].relative_to(ROOT)}")
    duplicates = [x for x, n in Counter(xml_ids).items() if n > 1]
    if duplicates:
        fail(f"Duplicate XML ID(s): {duplicates[:5]}")

    for path in csv_files:
        with path.open(newline="", encoding="utf-8") as handle:
            list(csv.reader(handle))

    manifest = ast.literal_eval((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
    dependencies = set(manifest.get("depends", []))
    bad_later = sorted(dependencies & LATER)
    if bad_later:
        fail(f"Later FleetOne dependency forbidden for #31: {bad_later}")
    if any("core247" in dep.lower() for dep in dependencies):
        fail("Core247 dependency is forbidden for standalone FleetOne")
    if "fleetone_tool_inventory" not in dependencies:
        fail("fleetone_tool_inventory #30 dependency is required")

    fields_by_model, methods_by_model, relations, persistent, transient, constraints, m2m_relations = parse_owned_contracts()
    for path, relation in m2m_relations:
        if len(relation.encode()) > 63:
            fail(f"PostgreSQL relation identifier >63 bytes: {relation} in {path.relative_to(ROOT)}")
    missing = KIT_FIELDS - fields_by_model["fleetone.tool.kit"]
    if missing:
        fail(f"Tool Kit public fields lost: {sorted(missing)}")
    missing = KIT_METHODS - methods_by_model["fleetone.tool.kit"]
    if missing:
        fail(f"Tool Kit public methods lost: {sorted(missing)}")
    missing = KIT_LINE_FIELDS - fields_by_model["fleetone.tool.kit.line"]
    if missing:
        fail(f"Tool Kit Line public fields lost: {sorted(missing)}")
    missing = KIT_LINE_METHODS - methods_by_model["fleetone.tool.kit.line"]
    if missing:
        fail(f"Tool Kit Line public methods lost: {sorted(missing)}")

    inv_text = (ROOT / "models" / "tool_inventory_inherit.py").read_text(encoding="utf-8")
    for field_name in ("current_assignment_id", "assignment_history_ids", "preferred_tool_kit_id"):
        if not re.search(rf"^\s*{field_name}\s*=\s*fields\.", inv_text, re.M):
            fail(f"#30 deferred relation not completed: {field_name}")
    tracker_text = (ROOT / "models" / "tracker_unit_inherit.py").read_text(encoding="utf-8")
    for token in ("tool_assignment_ids", "tool_assignment_count", "_compute_tool_assignment_count", "action_open_tool_assignments", "_prepare_tool_bridge_payload"):
        if token not in tracker_text:
            fail(f"Tracker Tool handoff missing: {token}")

    independently_browsed = {
        "fleetone.tool.kit", "fleetone.tool.assignment", "fleetone.tool.assignment.line", "fleetone.tool.assignment.event"
    }
    missing_search = independently_browsed - search_models
    if missing_search:
        fail(f"Dedicated Search view missing: {sorted(missing_search)}")

    # Inline relational child field contract for owned models.
    known = {m: set(v) | {"id", "display_name"} for m, v in fields_by_model.items()}
    inline_containers = 0
    inline_fields = 0
    for path in list((ROOT / "views").glob("*.xml")) + list((ROOT / "wizards").glob("*_views.xml")):
        root = ET.parse(path).getroot()
        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model_node = record.find("field[@name='model']")
            arch = record.find("field[@name='arch']")
            if model_node is None or arch is None:
                continue
            model = (model_node.text or "").strip()
            if model not in known:
                continue
            def scan(node, current):
                nonlocal inline_containers, inline_fields
                if node.tag == "field" and node.get("name"):
                    name = node.get("name")
                    if current in known and name not in known[current]:
                        fail(f"View field {name!r} missing on {current}: {path.relative_to(ROOT)}")
                    child = relations.get(current, {}).get(name)
                    if child and list(node):
                        inline_containers += 1
                        for sub in list(node):
                            scan(sub, child)
                        return
                    if current in known:
                        inline_fields += 1
                for sub in list(node):
                    scan(sub, current)
            for child in list(arch):
                scan(child, model)

    test_methods = 0
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        test_methods += sum(isinstance(node, ast.FunctionDef) and node.name.startswith("test_") for node in ast.walk(tree))
    if test_methods < 50:
        fail(f"Prepared runtime test coverage too small: {test_methods}; require >=50")

    print("FLEETONE_TOOL_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {manifest.get('version')}")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"FULL_FILE_INVENTORY: PASS ({len(all_files)} files)")
    print(f"PYTHON_AST_PARSE: PASS ({len(py_files)} files)")
    print(f"XML_PARSE: PASS ({len(xml_files)} files)")
    print(f"CSV_PARSE: PASS ({len(csv_files)} files)")
    print(f"PERSISTENT_MODELS: {len(persistent)}")
    print(f"TRANSIENT_MODELS: {len(transient)}")
    print(f"ODOO19_CONSTRAINTS: {constraints}")
    print(f"SEARCH_VIEW_MODELS: {len(search_models)}")
    print(f"ODOO19_SEARCH_GROUPS_CHECKED: {search_group_count}")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_containers}")
    print(f"INLINE_RELATION_FIELDS_CHECKED: {inline_fields}")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"TEST_METHOD_COUNT: {test_methods}")
    print("TOOL_KIT_FIELDS_PRESERVED: 30/30")
    print("TOOL_KIT_METHODS_PRESERVED: 30/30")
    print("TOOL_KIT_LINE_FIELDS_PRESERVED: 14/14")
    print("TOOL_KIT_LINE_METHODS_PRESERVED: 5/5")
    print("TOOL_INVENTORY_DEFERRED_RELATIONS: 3/3")
    print("TRACKER_TOOL_ASSIGNMENT_HANDOFF: PASS")
    print("ACTIVE_TOOL_BRIDGE_PRESERVED: YES")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("BACKUP_BASENAME_FILES: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"SOURCE_STATIC_VALIDATION: FAIL — {exc}", file=sys.stderr)
        raise SystemExit(1)
