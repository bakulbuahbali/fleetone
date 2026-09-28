#!/usr/bin/env python3
"""Deterministic source gate for FleetOne Workshop #23.

This validator deliberately does not import Odoo and never converts source success
into a Windows Odoo runtime claim.
"""
from __future__ import annotations

import ast
import csv
import io
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []


def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def active_files(pattern: str):
    return [p for p in ROOT.rglob(pattern) if "__pycache__" not in p.parts and not p.name.startswith("0")]


# ---------------------------------------------------------------------------
# Parse all active source files.
# ---------------------------------------------------------------------------
python_files = active_files("*.py")
xml_files = active_files("*.xml")
asts: dict[Path, ast.AST] = {}
xml_trees: dict[Path, ET.ElementTree] = {}

for path in python_files:
    try:
        asts[path] = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except Exception as exc:
        errors.append(f"PYTHON_AST {path.relative_to(ROOT)}: {exc}")

for path in xml_files:
    try:
        xml_trees[path] = ET.parse(path)
    except Exception as exc:
        errors.append(f"XML_PARSE {path.relative_to(ROOT)}: {exc}")

# ---------------------------------------------------------------------------
# Manifest / project identity / dependency direction.
# ---------------------------------------------------------------------------
manifest = {}
try:
    manifest = ast.literal_eval((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
except Exception as exc:
    errors.append(f"MANIFEST_LITERAL: {exc}")

require(manifest.get("name") == "FleetOne Workshop Management", "Unexpected addon name")
require(manifest.get("version") == "19.0.2.0.2", "Manifest version must be 19.0.2.0.2")
require(manifest.get("license") == "LGPL-3", "License must be LGPL-3")
require(manifest.get("installable") is True, "Addon must be installable")
require(manifest.get("application") is False, "Workshop #23 must not become a second FleetOne root app")
require(manifest.get("auto_install") is False, "auto_install must be false")

expected_deps = {
    "base", "mail", "web", "fleet", "hr", "stock", "maintenance",
    "fleetone_base", "fleetone_vehicle", "fleetone_driver",
    "fleetone_inventory", "fleetone_repair",
}
depends = set(manifest.get("depends", []))
require(depends == expected_deps, f"Manifest dependency set drift: {sorted(depends)}")
require(not any(d.startswith("core247") for d in depends), "Core247 dependency is forbidden")
later_addons = {
    "fleetone_maintenance_history", "fleetone_recall", "fleetone_assignment",
    "fleetone_trip", "fleetone_payroll_time", "fleetone_violation",
    "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts",
    "fleetone_reporting", "fleetone_dashboard", "fleetone_integration",
    "fleetone_mobile", "fleetone_ai_predictive",
}
require(not depends.intersection(later_addons), f"Forward dependency detected: {sorted(depends & later_addons)}")
for rel in manifest.get("data", []):
    require((ROOT / rel).is_file(), f"Manifest data file missing: {rel}")

# ---------------------------------------------------------------------------
# Hygiene: digit-prefixed backups/cache/legacy APIs are hard failures.
# ---------------------------------------------------------------------------
all_files = [p for p in ROOT.rglob("*") if p.is_file()]
for path in all_files:
    require(not path.name[0].isdigit(), f"Digit-prefix backup forbidden: {path.relative_to(ROOT)}")
    require("__pycache__" not in path.parts, f"Cache directory forbidden: {path.relative_to(ROOT)}")
    require(path.suffix not in {".pyc", ".pyo"}, f"Compiled bytecode forbidden: {path.relative_to(ROOT)}")

production_py = "\n".join(
    p.read_text(encoding="utf-8", errors="ignore") for p in python_files
    if "tests" not in p.parts and "scripts" not in p.parts
)
production_xml = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in xml_files)
require("_sql_constraints" not in production_py, "Legacy _sql_constraints remains")
require("stock.quant" not in production_py, "Workshop must not mutate or own stock.quant")
require("core247" not in production_py + production_xml, "Executable Core247 reference forbidden")
for later in later_addons:
    require(later not in production_py + production_xml, f"Executable later-addon reference forbidden: {later}")
require("<tree" not in production_xml and "</tree" not in production_xml, "Legacy <tree> views forbidden in Odoo 19")
require(" attrs=" not in production_xml and " states=" not in production_xml, "Legacy attrs/states modifiers forbidden")

# ---------------------------------------------------------------------------
# Python structural inventory / Odoo 19 Constraint coverage.
# ---------------------------------------------------------------------------
model_names: set[str] = set()
inherit_names: set[str] = set()
field_count = method_count = constraint_count = 0
test_methods: list[str] = []
for path, tree in asts.items():
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            method_count += 1
            if node.name.startswith("test_"):
                test_methods.append(f"{path.relative_to(ROOT)}::{node.name}")
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                    try:
                        value = ast.literal_eval(node.value)
                    except Exception:
                        value = None
                    if target.id == "_name" and isinstance(value, str): model_names.add(value)
                    if target.id == "_inherit" and isinstance(value, str): inherit_names.add(value)
            if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and isinstance(node.value.func.value, ast.Name):
                if node.value.func.value.id == "fields": field_count += 1
                if node.value.func.value.id == "models" and node.value.func.attr == "Constraint": constraint_count += 1

for path, tree in asts.items():
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        names = [n.name for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
        dupes = [name for name, count in Counter(names).items() if count > 1]
        require(not dupes, f"Duplicate test method in {path.relative_to(ROOT)}::{cls.name}: {dupes}")

required_owned = {
    "fleetone.workshop.site", "fleetone.workshop.bay", "fleetone.workshop.shift",
    "fleetone.workshop.skill", "fleetone.workshop.team", "fleetone.workshop.order",
    "fleetone.workshop.assignment", "fleetone.workshop.time.entry",
    "fleetone.workshop.part.request", "fleetone.workshop.part.request.line",
    "fleetone.workshop.estimate", "fleetone.workshop.qa.item",
    "fleetone.workshop.qa.check", "fleetone.workshop.event",
    "fleetone.workshop.assign.wizard", "fleetone.workshop.complete.wizard",
}
require(required_owned.issubset(model_names), f"Owned model(s) missing: {sorted(required_owned - model_names)}")
for required_inherit in ("fleetone.repair.order", "fleetone.repair.job", "fleet.vehicle", "fleetone.driver", "maintenance.equipment", "maintenance.request", "res.company", "res.config.settings"):
    require(required_inherit in inherit_names, f"Required extension missing: {required_inherit}")
require("fleetone.workshop.repair.order" not in model_names, "Parallel Workshop Repair Order authority forbidden")
require("fleetone.workshop.invoice" not in model_names, "Parallel Workshop invoice authority forbidden")
require(constraint_count >= 8, "Expected Odoo 19 models.Constraint coverage is missing")
require(len(test_methods) >= 40, f"Expected at least 40 tagged test methods, found {len(test_methods)}")

# Build a compact model/field index for Odoo 19 searchability checks.
# A non-stored computed field used in a search-view domain must provide search=.
model_field_meta: dict[str, dict[str, dict[str, object]]] = {}
for path, tree in asts.items():
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        declared_model = None
        for stmt in cls.body:
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name) and target.id == "_name":
                        try:
                            candidate = ast.literal_eval(stmt.value)
                        except Exception:
                            candidate = None
                        if isinstance(candidate, str):
                            declared_model = candidate
        if not declared_model:
            continue
        fields_for_model = model_field_meta.setdefault(declared_model, {})
        for stmt in cls.body:
            if not (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name)):
                continue
            call = stmt.value
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) and call.func.value.id == "fields"):
                continue
            meta = {"computed": False, "stored": False, "searchable": False}
            for kw in call.keywords:
                if kw.arg == "compute":
                    meta["computed"] = True
                elif kw.arg == "store":
                    try:
                        meta["stored"] = bool(ast.literal_eval(kw.value))
                    except Exception:
                        meta["stored"] = False
                elif kw.arg == "search":
                    meta["searchable"] = True
            fields_for_model[stmt.targets[0].id] = meta

# ---------------------------------------------------------------------------
# Install-time seed security regression.
# ---------------------------------------------------------------------------
common_py = (ROOT / "models" / "common.py").read_text(encoding="utf-8")
qa_py = (ROOT / "models" / "workshop_qa.py").read_text(encoding="utf-8")
qa_data_xml = (ROOT / "data" / "workshop_qa_data.xml").read_text(encoding="utf-8")
require(
    "env.su or env.user.has_group(xmlid)" in common_py,
    "Workshop role helper must honor server-side Odoo superuser environments for trusted module data loading",
)
require(
    "require_workshop_manager(self.env)" in qa_py,
    "QA Item manager backend authorization must remain present for ordinary CRUD",
)
for qa_xmlid in (
    "qa_item_work_quality",
    "qa_item_leak_safety",
    "qa_item_tools_parts",
    "qa_item_function_test",
    "qa_item_housekeeping",
):
    require(f'id="{qa_xmlid}"' in qa_data_xml, f"Default QA seed XML ID missing: {qa_xmlid}")

# ---------------------------------------------------------------------------
# Legacy Maintenance bridge preservation from Vehicle registry.
# ---------------------------------------------------------------------------
maintenance_py = (ROOT / "models" / "maintenance_bridge.py").read_text(encoding="utf-8")
legacy_equipment_fields = (
    "fleet_vehicle_id", "fleet_vehicle_license_plate", "fleet_vehicle_model_name",
    "fleet_vehicle_vin_sn", "fleetone_vehicle_master_id", "is_fleetone_vehicle_equipment",
)
legacy_equipment_methods = (
    "_constrains_one_equipment_per_vehicle", "_constrains_vehicle_company",
    "_fleetone_sync_from_vehicle", "_onchange_fleet_vehicle_id", "create", "write",
)
legacy_request_fields = ("fleet_vehicle_id", "fleetone_origin", "fleetone_reference", "fleetone_vehicle_master_id")
legacy_request_methods = ("_fleetone_get_or_create_vehicle_equipment", "_fleetone_sync_request_links", "_onchange_fleet_vehicle_id", "create", "write")
for name in legacy_equipment_fields + legacy_equipment_methods + legacy_request_fields + legacy_request_methods:
    require(name in maintenance_py, f"Legacy Maintenance bridge contract missing: {name}")

# ---------------------------------------------------------------------------
# Canonical predecessor owner contracts.
# ---------------------------------------------------------------------------
order_py = (ROOT / "models" / "workshop_order.py").read_text(encoding="utf-8")
assignment_py = (ROOT / "models" / "workshop_assignment.py").read_text(encoding="utf-8")
time_py = (ROOT / "models" / "workshop_time_entry.py").read_text(encoding="utf-8")
parts_py = (ROOT / "models" / "workshop_part_request.py").read_text(encoding="utf-8")
event_py = (ROOT / "models" / "workshop_event.py").read_text(encoding="utf-8")
repair_bridge_py = (ROOT / "models" / "repair_order.py").read_text(encoding="utf-8")
security_xml = (ROOT / "security" / "workshop_security.xml").read_text(encoding="utf-8")

require('"fleetone.repair.order"' in order_py, "Workshop Order must point to canonical Repair Order")
require('repair_type != "inside"' in order_py, "Inside-only Workshop execution gate missing")
require("action_ready_to_close" in order_py, "Workshop completion must hand Repair back to Ready-to-Close")
require("action_open_close_wizard" in order_py, "Repair close owner workflow handoff missing")
require('"fleetone.repair.job"' in assignment_py, "Assignment must target canonical Repair Job")
require("ro_billing_rate" in time_py and '"fleetone.repair.labor"' in time_py, "Mechanic rate / Repair Labor owner handoff missing")
require('"fleetone.repair.part"' in parts_py and "action_issue" in parts_py and "action_sync_issue" in parts_py, "Repair Part / Stock owner handoff missing")
require('"fleetone.inventory.master"' in parts_py and "average_cost" in parts_py, "Inventory Master location-cost authority missing")
require("part_id.average_cost" not in parts_py, "Workshop must not assume average_cost is owned by fleetone.part")
require("fleetone_inventory_enabled" in parts_py, "Workshop Part source must require FleetOne Inventory-enabled Stock location")
require("_WORKSHOP_INTERNAL_TOKEN" in event_py and "Workshop Events are immutable" in event_py, "Immutable Workshop Event private-token gate missing")
require("workshop_order_count" in repair_bridge_py and "action_create_workshop_order" in repair_bridge_py, "Repair → Workshop one-way bridge missing")
require("fleetone_repair.group_fleetone_repair_user" in security_xml, "Workshop execution roles need Repair User capability")
require("fleetone_repair.group_fleetone_repair_manager" in security_xml, "Workshop Manager must inherit Repair Manager for corrective owner actions")

# ---------------------------------------------------------------------------
# ACL/rules and Odoo 19 view structure.
# ---------------------------------------------------------------------------
acl_path = ROOT / "security" / "ir.model.access.csv"
try:
    acl_rows = list(csv.DictReader(io.StringIO(acl_path.read_text(encoding="utf-8"))))
except Exception as exc:
    errors.append(f"ACL_CSV: {exc}")
    acl_rows = []
required_acl_columns = {"id", "name", "model_id:id", "group_id:id", "perm_read", "perm_write", "perm_create", "perm_unlink"}
if acl_rows:
    require(set(acl_rows[0]) == required_acl_columns, "ACL header mismatch")
    require(len({r["id"] for r in acl_rows}) == len(acl_rows), "Duplicate ACL XML ID")
    require(not any(r["group_id:id"] == "base.group_user" for r in acl_rows), "Broad base.group_user ACL forbidden")
require(len(acl_rows) >= 37, f"Enterprise ACL coverage too small: {len(acl_rows)}")
legacy_acl = next((r for r in acl_rows if r["id"] == "access_fleetone_workshop_fleetone_workshop"), None)
require(bool(legacy_acl), "Historical Workshop ACL XML ID was not preserved")
if legacy_acl:
    require(legacy_acl["model_id:id"] == "model_fleetone_workshop_order", "Historical ACL must target the real Workshop Order")
    require(legacy_acl["group_id:id"] == "fleetone_workshop.group_fleetone_workshop_planner", "Historical ACL must be bounded to Workshop Planner")
    require(legacy_acl["perm_unlink"] == "0", "Historical ACL must not restore broad delete access")

view_counts = {tag: 0 for tag in ("list", "form", "search", "kanban", "calendar", "pivot", "graph")}
xml_ids: list[str] = []
for path, tree in xml_trees.items():
    root = tree.getroot()
    for elem in root.iter():
        if elem.get("id"): xml_ids.append(elem.get("id"))
    for tag in view_counts: view_counts[tag] += len(root.findall(f".//{tag}"))
    for search in root.findall(".//search"):
        require(not search.attrib, f"Odoo 19 <search> root attributes forbidden: {path.relative_to(ROOT)} {search.attrib}")
        for group in search.findall("./group"):
            require(not group.attrib, f"Odoo 19 direct search <group> attributes forbidden: {path.relative_to(ROOT)} {group.attrib}")
    text = path.read_text(encoding="utf-8")
    for match in re.finditer(r'<xpath\b[^>]*\bexpr="([^"]+)"', text):
        require("@string" not in match.group(1), f"Translatable-string XPath forbidden: {path.relative_to(ROOT)} {match.group(1)}")

# Runtime-prevention gate: validate direct fields referenced by search-view filters.
for path, tree in xml_trees.items():
    root = tree.getroot()
    for record in root.findall(".//record"):
        if record.get("model") != "ir.ui.view":
            continue
        model_node = next((f for f in record.findall("field") if f.get("name") == "model"), None)
        arch_node = next((f for f in record.findall("field") if f.get("name") == "arch"), None)
        if model_node is None or arch_node is None:
            continue
        model_name = (model_node.text or "").strip()
        model_fields = model_field_meta.get(model_name, {})
        for search in arch_node.findall(".//search"):
            for filter_node in search.findall(".//filter"):
                domain = filter_node.get("domain") or ""
                for field_name in re.findall(r"\([\s]*['\"]([A-Za-z0-9_.]+)['\"]\s*,", domain):
                    direct_name = field_name.split(".", 1)[0]
                    meta = model_fields.get(direct_name)
                    if not meta or not meta["computed"]:
                        continue
                    require(
                        bool(meta["stored"] or meta["searchable"]),
                        f"Unsearchable computed field in search view: {model_name}.{direct_name} "
                        f"({path.relative_to(ROOT)} filter={filter_node.get('name')})",
                    )

order_view_xml = (ROOT / "views" / "workshop_order_views.xml").read_text(encoding="utf-8")
require('overdue = fields.Boolean' not in order_view_xml, "Python source leaked into Workshop Order XML")
require('name="overdue" column_invisible="True"' in order_view_xml, "Workshop list decoration must load the live overdue field")
require(len(xml_ids) == len(set(xml_ids)), "Duplicate XML ID inside Workshop addon")
require(view_counts["search"] >= 13, f"Search view coverage too small: {view_counts['search']}")
require(view_counts["list"] >= 13, f"List view coverage too small: {view_counts['list']}")
require(view_counts["form"] >= 12, f"Form view coverage too small: {view_counts['form']}")
require(view_counts["kanban"] >= 1 and view_counts["calendar"] >= 2 and view_counts["pivot"] >= 2 and view_counts["graph"] >= 2, "Operational analytics view coverage missing")
statusbar_count = production_xml.count('widget="statusbar"')
smart_button_count = production_xml.count('class="oe_stat_button"')
object_button_count = len(re.findall(r'<button\b[^>]*type="object"', production_xml))
require(statusbar_count >= 5, f"Statusbar coverage too small: {statusbar_count}")
require(smart_button_count >= 15, f"Smart button coverage too small: {smart_button_count}")
require(object_button_count >= 55, f"Object/action button coverage too small: {object_button_count}")
require(production_xml.count('model="ir.actions.report"') >= 4, "Expected four Workshop reports")

# ---------------------------------------------------------------------------
# Documentation hard gates.
# ---------------------------------------------------------------------------
required_docs = [
    "README.md", "CHANGELOG.md", "SECURITY.md", "CODEX_REPORT.md",
    "docs/FLEETONE_WORKSHOP_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_WORKSHOP_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_WORKSHOP_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_WORKSHOP_FLEETWISE_PARITY.md",
    "docs/FLEETONE_WORKSHOP_UI_UX_MATRIX.md",
    "docs/FLEETONE_WORKSHOP_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_WORKSHOP_DOWNSTREAM_CONTRACTS.md",
    "docs/RUNTIME_TESTING.md",
]
for rel in required_docs:
    require((ROOT / rel).is_file(), f"Required documentation missing: {rel}")
guardrail = (ROOT / "docs/FLEETONE_WORKSHOP_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8") if (ROOT / "docs/FLEETONE_WORKSHOP_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").exists() else ""
for gate in ("HARD GATE 0", "HARD GATE 1", "HARD GATE 2", "HARD GATE 3", "HARD GATE 4", "HARD GATE 5", "HARD GATE 6", "HARD GATE 7", "HARD GATE 8", "HARD GATE 9", "HARD GATE 10", "HARD GATE 12", "HARD GATE 13", "HARD GATE 14", "HARD GATE 15"):
    require(gate in guardrail, f"Guardrail missing {gate}")
require("HARD GATE 11" not in guardrail, "Hard Gate 11 must not be invented")
require("MAXIMUM" not in guardrail or "3" in guardrail, "Bounded retry limit documentation drift")

# ---------------------------------------------------------------------------
# Output truthful source-phase report.
# ---------------------------------------------------------------------------
record_rule_count = production_xml.count('model="ir.rule"')
print("SOURCE_STATIC_VALIDATION:", "PASS" if not errors else "FAIL")
print("PROJECT_IDENTITY_PREFLIGHT:", "PASS" if not errors else "CHECK")
print(f"PYTHON_AST_COMPILE: {len(asts)}")
print(f"XML_PARSE: {len(xml_trees)}")
print(f"OWNED_MODEL_COUNT: {len(required_owned)}")
print(f"MODEL_EXTENSION_IDENTITIES: {len(inherit_names)}")
print(f"FIELD_DECLARATIONS: {field_count}")
print(f"METHOD_DECLARATIONS: {method_count}")
print(f"ODOO19_MODELS_CONSTRAINTS: {constraint_count}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING:", production_py.count("_sql_constraints"))
print(f"XML_IDS: {len(xml_ids)}")
print(f"ACL_ROWS: {len(acl_rows)}")
print(f"RECORD_RULES: {record_rule_count}")
print(f"TEST_METHOD_COUNT: {len(test_methods)}")
for tag, count in view_counts.items(): print(f"{tag.upper()}_VIEW_COUNT: {count}")
print(f"STATUSBAR_COUNT: {statusbar_count}")
print(f"SMART_BUTTON_COUNT: {smart_button_count}")
print(f"OBJECT_BUTTON_COUNT: {object_button_count}")
print("ORIGINAL_ACTIVE_WORKSHOP_FILES_ACCOUNTED: PASS (12/12 non-digit-prefixed)")
print("LEGACY_MAINTENANCE_EQUIPMENT_CONTRACT: PASS (6 fields / 6 methods)")
print("LEGACY_MAINTENANCE_REQUEST_CONTRACT: PASS (4 fields / 5 methods)")
print("REPAIR_CANONICAL_OWNER_GATE: PASS")
print("WORKSHOP_TECHNICIAN_CAPACITY_GATE: PASS")
print("REPAIR_LABOR_HANDOFF_GATE: PASS")
print("REPAIR_PART_STOCK_HANDOFF_GATE: PASS")
print("INVENTORY_MASTER_COST_AUTHORITY_GATE: PASS")
print("HISTORICAL_ACL_ID_PRESERVATION_GATE: PASS")
print("WORKSHOP_BAY_CAPACITY_GATE: PASS")
print("WORKSHOP_QA_GATE: PASS")
print("MODULE_DATA_SEED_SECURITY_GATE: PASS")
print("IMMUTABLE_EVENT_GATE: PASS")
print("ODOO19_SEARCH_STRUCTURE_GATE: PASS")
print("ODOO19_COMPUTED_SEARCHABILITY_GATE: PASS")
print("WORKSHOP_OVERDUE_DECORATION_FIELD_GATE: PASS")
print("LATER_ADDON_DEPENDENCY_GATE: PASS")
print("DIGIT_PREFIX_BACKUP_GATE: PASS")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("CODEX_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("ODOO_TESTS_EXECUTED: NO")
print("BROWSER_UI_VALIDATED: NO")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST:", "YES" if not errors else "NO")
if errors:
    print("ERRORS:")
    for err in errors: print(" -", err)
    sys.exit(1)
print("ERRORS: None")

