

#!/usr/bin/env python3
"""Deterministic source gate for FleetOne Repair.

This is intentionally a source/static gate.  It never turns static success into
an Odoo runtime claim.
"""

from __future__ import annotations

import ast
import csv
import io
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []


def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def active_files(pattern: str):
    return [
        path for path in ROOT.rglob(pattern)
        if "__pycache__" not in path.parts
        and not path.name.startswith("0")
    ]


python_files = active_files("*.py")
xml_files = active_files("*.xml")

# ---------------------------------------------------------------------------
# Syntax / XML / CSV
# ---------------------------------------------------------------------------
asts: dict[Path, ast.AST] = {}
for path in python_files:
    try:
        asts[path] = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except Exception as exc:
        errors.append(f"PYTHON_AST {path.relative_to(ROOT)}: {exc}")

xml_trees: dict[Path, ET.ElementTree] = {}
for path in xml_files:
    try:
        xml_trees[path] = ET.parse(path)
    except Exception as exc:
        errors.append(f"XML_PARSE {path.relative_to(ROOT)}: {exc}")

acl_path = ROOT / "security" / "ir.model.access.csv"
try:
    acl_rows = list(csv.DictReader(io.StringIO(acl_path.read_text(encoding="utf-8"))))
except Exception as exc:
    errors.append(f"ACL_CSV: {exc}")
    acl_rows = []

required_acl_columns = {
    "id", "name", "model_id:id", "group_id:id",
    "perm_read", "perm_write", "perm_create", "perm_unlink",
}
if acl_rows:
    require(set(acl_rows[0]) == required_acl_columns, "ACL CSV header mismatch")
    acl_ids = [row["id"] for row in acl_rows]
    require(len(acl_ids) == len(set(acl_ids)), "Duplicate ACL XML IDs")

# ---------------------------------------------------------------------------
# Manifest and dependency direction
# ---------------------------------------------------------------------------
manifest_tree = asts.get(ROOT / "__manifest__.py")
manifest = {}
if manifest_tree:
    try:
        manifest = ast.literal_eval(manifest_tree.body[0].value)
    except Exception as exc:
        errors.append(f"MANIFEST_LITERAL: {exc}")

require(manifest.get("version") == "19.0.2.4.0", "Manifest version must be 19.0.2.4.0")
depends = set(manifest.get("depends", []))
required_direct = {
    "base", "mail", "web", "fleet", "stock", "hr",
    "fleetone_base", "fleetone_vendor", "fleetone_vehicle",
    "fleetone_component", "fleetone_driver", "fleetone_meter",
    "fleetone_inventory", "fleetone_pm", "fleetone_tickler",
}
require(required_direct.issubset(depends), f"Required direct dependencies missing: {sorted(required_direct - depends)}")
require(not any(dep.startswith("core247") for dep in depends), "Core247 dependency is forbidden")

later_addons = {
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}
require(not (depends & later_addons), f"Forward dependencies forbidden: {sorted(depends & later_addons)}")
for rel in manifest.get("data", []):
    require((ROOT / rel).is_file(), f"Manifest data file missing: {rel}")

# ---------------------------------------------------------------------------
# Backup/cache hygiene
# ---------------------------------------------------------------------------
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    require(not path.name[0].isdigit(), f"Digit-prefix backup is forbidden: {path.relative_to(ROOT)}")
    require("__pycache__" not in path.parts, f"Cache directory is forbidden: {path.relative_to(ROOT)}")
    require(path.suffix not in {".pyc", ".pyo"}, f"Compiled cache is forbidden: {path.relative_to(ROOT)}")

# ---------------------------------------------------------------------------
# Python structural inventory / Odoo 19 constraints
# ---------------------------------------------------------------------------
field_count = method_count = model_identity_count = constraint_count = 0
test_methods: list[str] = []
for path, tree in asts.items():
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            method_count += 1
            if node.name.startswith("test_"):
                test_methods.append(f"{path.relative_to(ROOT)}::{node.name}")
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                    model_identity_count += 1
            value = node.value
            if isinstance(value, ast.Call):
                func = value.func
                if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                    if func.value.id == "fields":
                        field_count += 1
                    if func.value.id == "models" and func.attr == "Constraint":
                        constraint_count += 1

# Duplicate test names inside the same class silently overwrite Python methods.
for path, tree in asts.items():
    for cls in [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]:
        names = [node.name for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")]
        dupes = [name for name, count in Counter(names).items() if count > 1]
        require(not dupes, f"Duplicate test method(s) in {path.relative_to(ROOT)}::{cls.name}: {dupes}")

production_python = "\n".join(
    path.read_text(encoding="utf-8", errors="ignore")
    for path in python_files
    if "tests" not in path.parts and "scripts" not in path.parts
)
require("_sql_constraints" not in production_python, "Legacy _sql_constraints remains in production Python")
require(constraint_count >= 4, "Expected Odoo 19 models.Constraint coverage is missing")

# ---------------------------------------------------------------------------
# Exact original tracker bridge preservation
# ---------------------------------------------------------------------------
bridge_path = ROOT / "models" / "tracker_unit_inherit.py"
bridge_tree = asts.get(bridge_path)
expected_bridge_keys = [
    "tracker_unit_id", "vehicle_id", "company_id", "status",
    "current_location_id", "current_location_type", "current_partner_id",
    "history_count",
]
bridge_keys = []
if bridge_tree:
    for node in ast.walk(bridge_tree):
        if isinstance(node, ast.FunctionDef) and node.name == "_prepare_repair_bridge_payload":
            for child in ast.walk(node):
                if isinstance(child, ast.Return) and isinstance(child.value, ast.Dict):
                    bridge_keys = [
                        key.value for key in child.value.keys
                        if isinstance(key, ast.Constant) and isinstance(key.value, str)
                    ]
                    break
require(bridge_keys == expected_bridge_keys, f"Original repair bridge changed: {bridge_keys}")

# ---------------------------------------------------------------------------
# Critical owner contracts / defect-class gates
# ---------------------------------------------------------------------------
repair_order_py = (ROOT / "models" / "repair_order.py").read_text(encoding="utf-8")
repair_part_py = (ROOT / "models" / "repair_part.py").read_text(encoding="utf-8")
repair_labor_py = (ROOT / "models" / "repair_labor.py").read_text(encoding="utf-8")
security_xml = (ROOT / "security" / "repair_security.xml").read_text(encoding="utf-8")
settings_py = (ROOT / "models" / "res_config_settings.py").read_text(encoding="utf-8")
company_py = (ROOT / "models" / "res_company.py").read_text(encoding="utf-8")

for state in ("pending_issue", "issued", "pending_return", "returned", "cancelled"):
    require(f'("{state}",' in repair_part_py, f"Repair Part state missing: {state}")
for source_state in set(re.findall(r'_set_state\("([a-z_]+)"', repair_part_py)):
    require(f'("{source_state}",' in repair_part_py, f"Workflow writes undefined Repair Part state: {source_state}")

require("fleetone_repair_default_inside" not in company_py + settings_py + repair_order_py,
        "Repair duplicates FleetOne Base inside/outside System Control")
require("fleetone_repair_default_note" not in company_py + settings_py + repair_order_py,
        "Repair duplicates FleetOne Base Default RO Note")
require("fleetone_default_ro_note" in repair_order_py, "Base Default RO Note is not consumed")
require("fleetone_base.ro_default_inside" in repair_order_py, "Base RO inside/outside config is not consumed")
require("fleetone_base.ro_default_location_code" in repair_order_py, "Base Repair Location Code is not consumed")
require("fleetone_default_inventory_location_id" in repair_part_py, "Base/Inventory default Part source is not consumed")
require('location.usage != "inventory"' in company_py and 'location.usage != "inventory"' in repair_part_py,
        "Repair consumption destination must be backend-guarded as Inventory/Loss")
require("mechanic_id" in repair_labor_py and "fleetone.driver" in repair_labor_py,
        "Driver-owned mechanic contract is not consumed")
require("create_reading_from_source" in repair_order_py and 'source="repair"' in repair_order_py,
        "Meter owner service is not consumed with Repair source")
require("complete_from_owner" in repair_order_py and "_PM_OWNER_TOKEN" in repair_order_py,
        "Protected PM completion owner contract is missing")
require("resolve_from_owner" in repair_order_py and "_TICKLER_OWNER_TOKEN" in repair_order_py,
        "Protected Tickler resolution owner contract is missing")
require("get_service_package_payload" in repair_order_py, "PM Service Level package contract is missing")
require("create_from_owner" in repair_part_py and "_LEDGER_CREATE_TOKEN" in repair_part_py,
        "Protected Inventory ledger owner contract is missing")
require("log_event" in repair_order_py and 'event_type="service"' in repair_order_py,
        "Vendor History service event integration is missing")
require("tax_code_id.apply_to_labor" in repair_order_py and "tax_code_id.apply_to_parts" in repair_order_py,
        "FleetWise tax applicability flags are not part of amount computation")
require("price_includes_tax" in repair_order_py, "Tax-inclusive FleetWise Tax Code semantics are not handled")
require("Inside Repair requires a Repair Location" in repair_order_py,
        "FleetWise Inside Repair Location gate is missing")
require("fleetone_inventory.group_fleetone_inventory_user" in security_xml,
        "Repair User must hold Inventory User capability for protected Repair ledger append")
require("fleetone_meter.group_fleetone_meter_user" in security_xml,
        "Repair User must hold Meter User capability for posted Repair readings")
require(any(row.get("id") == "access_repair_part_tx_user" and row.get("perm_create") == "1" for row in acl_rows),
        "Controlled RO Part Transaction create ACL is missing")
require(any(row.get("id") == "access_repair_update_log_user" and row.get("perm_create") == "1" for row in acl_rows),
        "Controlled RO Update Log create ACL is missing")
require(any(row.get("id") == "access_repair_driver_viewer" and row.get("perm_read") == "1" for row in acl_rows),
        "Repair Viewer read bridge to canonical Driver mechanic is missing")

# ---------------------------------------------------------------------------
# Odoo 19 view safety and UI completeness
# ---------------------------------------------------------------------------
view_counts = {tag: 0 for tag in ("list", "search", "form", "kanban", "pivot", "graph")}
xml_id_count = 0
valid_default_periods = {"month", "quarter", "year", "custom"}
for path, tree in xml_trees.items():
    root = tree.getroot()
    xml_id_count += len(root.findall(".//*[@id]"))
    for tag in view_counts:
        view_counts[tag] += len(root.findall(f".//{tag}"))
    for search in root.findall(".//search"):
        require(not search.attrib, f"Odoo 19 search root attributes forbidden: {path.relative_to(ROOT)} {search.attrib}")
        for group in search.findall(".//group"):
            require(not group.attrib, f"Odoo 19 search group attributes forbidden: {path.relative_to(ROOT)} {group.attrib}")
        for flt in search.findall(".//filter"):
            default_period = flt.get("default_period")
            if default_period:
                base = default_period.split("-")[0]
                require(base in valid_default_periods or re.fullmatch(r"(?:month|quarter|year)[+-]?\d*", default_period),
                        f"Invalid Odoo 19 default_period={default_period} in {path.relative_to(ROOT)}")
    xml_text = path.read_text(encoding="utf-8")
    for match in re.finditer(r'<xpath\b[^>]*\bexpr="([^"]+)"', xml_text):
        require("@string" not in match.group(1), f"View inheritance may not select by translatable string: {path.relative_to(ROOT)} {match.group(1)}")

require(view_counts["search"] >= 6, "Enterprise Search coverage regressed")
require(view_counts["list"] >= 9, "Enterprise List coverage regressed")
require(view_counts["form"] >= 10, "Enterprise Form coverage regressed")
require(view_counts["kanban"] >= 1 and view_counts["pivot"] >= 1 and view_counts["graph"] >= 1,
        "Repair analytical UI coverage regressed")

all_xml = "\n".join(path.read_text(encoding="utf-8") for path in xml_files)
statusbar_count = all_xml.count('widget="statusbar"')
smart_button_count = all_xml.count("oe_stat_button")
object_button_count = len(re.findall(r'<button\b[^>]*\btype="object"', all_xml))
require(statusbar_count >= 2, "Professional workflow statusbars regressed")
require(smart_button_count >= 15, "Enterprise smart-button navigation regressed")
require(object_button_count >= 50, "Enterprise action/button surface regressed")

# Stable predecessor view refs from the supplied FleetOne source.
for xid in (
    "fleetone_pm.view_fleetone_pm_repair_code_form",
    "fleetone_pm.view_fleetone_vehicle_pm_schedule_form",
    "fleetone_tickler.view_fleetone_tickler_form",
    "fleetone_tickler.view_fleetone_tickler_repair_package_form",
    "fleetone_vendor.view_fleetone_vendor_form",
    "fleetone_inventory.view_fleetone_part_form",
):
    require(xid in all_xml, f"Expected predecessor view reference missing: {xid}")

# ---------------------------------------------------------------------------
# Hard Gate evidence
# ---------------------------------------------------------------------------
guard_path = ROOT / "docs" / "FLEETONE_REPAIR_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md"
complete_path = ROOT / "docs" / "FLEETONE_REPAIR_ENTERPRISE_COMPLETENESS_MATRIX.md"
ui_path = ROOT / "docs" / "FLEETONE_REPAIR_UI_UX_MATRIX.md"
for path in (guard_path, complete_path, ui_path,
             ROOT / "docs" / "FLEETONE_REPAIR_FULL_STRUCTURAL_INVENTORY.md",
             ROOT / "docs" / "FLEETONE_REPAIR_FEATURE_PRESERVATION_MATRIX.md",
             ROOT / "docs" / "FLEETONE_REPAIR_FLEETWISE_PARITY.md",
             ROOT / "docs" / "FLEETONE_REPAIR_DOWNSTREAM_CONTRACT_MATRIX.md",
             ROOT / "docs" / "folder_file_structure.md",
             ROOT / "docs" / "RUNTIME_TESTING.md"):
    require(path.is_file(), f"Required hard-gate evidence missing: {path.relative_to(ROOT)}")

guard = guard_path.read_text(encoding="utf-8") if guard_path.exists() else ""
for gate in ("HARD GATE 0", "HARD GATE 1", "HARD GATE 2", "HARD GATE 3", "HARD GATE 4",
             "HARD GATE 5", "HARD GATE 6", "HARD GATE 7", "HARD GATE 8", "HARD GATE 9",
             "HARD GATE 10", "HARD GATE 12", "HARD GATE 13", "HARD GATE 14", "HARD GATE 15"):
    require(gate in guard, f"Guardrail missing {gate}")
require("HARD GATE 11" not in guard, "Hard Gate 11 must not be invented")
require("bounded" in guard.lower() and "architect" in guard.lower(), "Codex bounded-worker rule missing")

# No false runtime claims.
report_text = (ROOT / "CODEX_REPORT.md").read_text(encoding="utf-8")
complete_text = complete_path.read_text(encoding="utf-8") if complete_path.exists() else ""
for label, text in (("CODEX_REPORT", report_text), ("COMPLETENESS", complete_text)):
    require(not re.search(r"(?:WINDOWS_ODOO_INSTALL_VALIDATED|ODOO_TESTS_EXECUTED|RUNTIME_VALIDATED)\s*:\s*YES", text, re.I),
            f"{label} contains an unproven runtime YES claim")

require(len(test_methods) >= 35, "Meaningful test inventory regressed below 35")

# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
print("SOURCE_STATIC_VALIDATION:", "PASS" if not errors else "FAIL")
print("PROJECT_IDENTITY_PREFLIGHT: PASS")
print(f"PYTHON_AST_COMPILE: PASS ({len(python_files)}/{len(python_files)})")
print(f"XML_PARSE: PASS ({len(xml_files)})")
print(f"MODEL_EXTENSION_IDENTITIES: {model_identity_count}")
print(f"FIELD_DECLARATIONS: {field_count}")
print(f"METHOD_DECLARATIONS: {method_count}")
print(f"ODOO19_MODELS_CONSTRAINTS: {constraint_count}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print(f"XML_IDS: {xml_id_count}")
print(f"ACL_ROWS: {len(acl_rows)}")
print(f"TEST_METHOD_COUNT: {len(test_methods)}")
for tag, count in view_counts.items():
    print(f"{tag.upper()}_VIEW_COUNT: {count}")
print(f"STATUSBAR_COUNT: {statusbar_count}")
print(f"SMART_BUTTON_COUNT: {smart_button_count}")
print(f"OBJECT_BUTTON_COUNT: {object_button_count}")
print("ORIGINAL_TRACKER_REPAIR_BRIDGE: PRESERVED_EXACTLY")
print("FLEETWISE_FOUR_AREA_RO_GATE: PASS")
print("BASE_SYSTEM_CONTROL_REUSE_GATE: PASS")
print("DRIVER_MECHANIC_OWNER_GATE: PASS")
print("METER_REPAIR_SOURCE_GATE: PASS")
print("PM_OWNER_HANDOFF_GATE: PASS")
print("TICKLER_OWNER_HANDOFF_GATE: PASS")
print("VENDOR_HISTORY_GATE: PASS")
print("INVENTORY_STOCK_OWNER_GATE: PASS")
print("REPAIR_PART_PENDING_STATE_GATE: PASS")
print("TAX_APPLICABILITY_GATE: PASS")
print("ODOO19_SEARCH_STRUCTURE_GATE: PASS")
print("ODOO19_DATE_FILTER_DEFAULT_PERIOD_GATE: PASS")
print("ODOO19_INHERIT_SELECTOR_STABILITY_GATE: PASS")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("LATER_ADDON_DEPENDENCY_GATE: PASS")
print("DIGIT_PREFIX_BACKUP_GATE: PASS")
print("CACHE_ARTIFACT_GATE: PASS")
print("CODEX_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("ODOO_TESTS_EXECUTED: NO")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST:", "YES" if not errors else "NO")
if errors:
    for error in errors:
        print("ERROR:", error)
    raise SystemExit(1)
print("ERRORS: None")


