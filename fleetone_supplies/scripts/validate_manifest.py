
#!/usr/bin/env python3
"""Deterministic source/static hard gate for FleetOne Supplies #17.

This script intentionally does not import Odoo or connect to a database. It
proves package/source contracts only. Windows Odoo install/upgrade and tagged
runtime tests remain a separate acceptance gate.
"""

from __future__ import annotations

import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "SOURCE_STATIC_VALIDATION.txt"
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.is_file():
        fail(f"missing required file: {rel}")
        return ""
    return path.read_text(encoding="utf-8-sig", errors="replace")


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# PROJECT IDENTITY / PACKAGE HYGIENE
# ---------------------------------------------------------------------------
manifest_text = read("__manifest__.py")
try:
    manifest = ast.literal_eval(manifest_text)
except Exception as exc:
    manifest = {}
    fail(f"manifest parse failed: {exc}")

if manifest.get("name") != "FleetOne Supplies":
    fail("manifest name must be FleetOne Supplies")
if manifest.get("version") != "19.0.2.0.0":
    fail("manifest version must be 19.0.2.0.0")
if manifest.get("license") != "LGPL-3":
    fail("manifest license must be LGPL-3")
if not manifest.get("installable"):
    fail("manifest must be installable")
if manifest.get("application") is not False:
    fail("fleetone_supplies must remain a sub-application under FleetOne/Inventory")

all_files = [p for p in ROOT.rglob("*") if p.is_file()]
for path in all_files:
    rel = path.relative_to(ROOT)
    if path.name[:1].isdigit():
        fail(f"digit-prefixed production basename forbidden: {rel}")
    if "__pycache__" in rel.parts or path.suffix.lower() in {".pyc", ".pyo"}:
        fail(f"cache/bytecode artifact forbidden: {rel}")
    if ".git" in rel.parts:
        fail(f"git metadata forbidden: {rel}")
    if path.suffix.lower() in {".bak", ".tmp", ".swp"}:
        fail(f"backup/temp artifact forbidden: {rel}")

# ---------------------------------------------------------------------------
# DEPENDENCY DIRECTION
# ---------------------------------------------------------------------------
depends = set(manifest.get("depends") or [])
required_depends = {
    "base", "mail", "stock", "hr", "fleet", "web",
    "fleetone_base", "fleetone_vehicle", "fleetone_component",
    "fleetone_inventory", "fleetone_driver", "fleetone_cost",
}
for dep in sorted(required_depends - depends):
    fail(f"required dependency missing: {dep}")

allowed_predecessors = {
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory",
    "fleetone_fluid", "fleetone_fuel", "fleetone_transfer",
}
for dep in sorted(depends):
    if dep.startswith("core247"):
        fail(f"Core247 dependency forbidden: {dep}")
    if dep.startswith("fleetone_") and dep not in allowed_predecessors:
        fail(f"forward/later FleetOne dependency forbidden: {dep}")

for key in ("data", "demo"):
    entries = manifest.get(key) or []
    if not isinstance(entries, list):
        fail(f"manifest {key} must be a list")
        continue
    for rel in entries:
        path = ROOT / str(rel)
        if not path.is_file():
            fail(f"manifest references missing file: {rel}")
        if Path(str(rel)).name[:1].isdigit():
            fail(f"manifest loads digit-prefixed backup: {rel}")

# ---------------------------------------------------------------------------
# PYTHON STRUCTURE / ODOO 19 CONSTRAINT STYLE
# ---------------------------------------------------------------------------
model_info: dict[str, dict[str, set[str]]] = {}
constraint_count = 0
legacy_constraints: list[str] = []
python_count = 0
python_compile_count = 0
sudo_hits: list[str] = []

for path in sorted(ROOT.rglob("*.py")):
    rel = path.relative_to(ROOT).as_posix()
    source = path.read_text(encoding="utf-8-sig")
    python_count += 1
    try:
        tree = ast.parse(source, filename=rel)
        compile(source, rel, "exec")
        python_compile_count += 1
    except Exception as exc:
        fail(f"Python parse/compile failed: {rel}: {exc}")
        continue

    if re.search(r"(?m)^\s*_sql_constraints\s*=", source):
        legacy_constraints.append(rel)
        fail(f"legacy _sql_constraints remains: {rel}")
    if re.search(r"\bsudo\s*\(", source) and rel.startswith("models/"):
        sudo_hits.append(rel)
        fail(f"broad sudo() forbidden in Supplies production model source: {rel}")

    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        model_name = None
        inherit_names: list[str] = []
        for item in cls.body:
            if not isinstance(item, ast.Assign):
                continue
            for target in item.targets:
                if not isinstance(target, ast.Name):
                    continue
                if target.id == "_name":
                    value = literal(item.value)
                    if isinstance(value, str):
                        model_name = value
                elif target.id == "_inherit":
                    value = literal(item.value)
                    if isinstance(value, str):
                        inherit_names = [value]
                    elif isinstance(value, (list, tuple)):
                        inherit_names = [x for x in value if isinstance(x, str)]
                if (
                    isinstance(item.value, ast.Call)
                    and isinstance(item.value.func, ast.Attribute)
                    and isinstance(item.value.func.value, ast.Name)
                    and item.value.func.value.id == "models"
                    and item.value.func.attr == "Constraint"
                ):
                    constraint_count += 1

        keys = [model_name] if model_name else inherit_names
        for key in keys:
            info = model_info.setdefault(key, {"fields": set(), "methods": set(), "classes": set()})
            info["classes"].add(cls.name)
            for item in cls.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    info["methods"].add(item.name)
                if isinstance(item, ast.Assign) and isinstance(item.value, ast.Call):
                    func = item.value.func
                    if (
                        isinstance(func, ast.Attribute)
                        and isinstance(func.value, ast.Name)
                        and func.value.id == "fields"
                    ):
                        for target in item.targets:
                            if isinstance(target, ast.Name):
                                info["fields"].add(target.id)

required_models = {
    "fleetone.supplies.access.mixin",
    "fleetone.supplies.tx",
    "fleetone.supplies.tx.line",
    "res.company",
    "res.config.settings",
    "stock.picking",
    "stock.move",
    "fleetone.driver",
    "fleet.vehicle",
    "fleetone.part",
}
for model in sorted(required_models - set(model_info)):
    fail(f"required model/extension missing: {model}")

if constraint_count < 3:
    fail("expected at least 3 Odoo 19 models.Constraint declarations")

header_text = read("models/supplies_transaction.py")
line_text = read("models/supplies_transaction_line.py")
common_text = read("models/common.py")
for token in (
    '_name = "fleetone.supplies.tx"',
    '"fleetone.inventory.document.mixin"',
    '"fleetone.supplies.access.mixin"',
    'transaction_type": "supplies"',
    "action_check_availability",
    "action_mark_ready",
    "action_post_issue",
    "action_sync_stock_result",
    "action_duplicate_as_draft",
    "create_from_owner",
    "_LEDGER_CREATE_TOKEN",
    "_INVENTORY_MASTER_OWNER_TOKEN",
    "_SUPPLIES_STOCK_LINK_TOKEN",
):
    if token not in header_text:
        fail(f"primary Supplies contract missing: {token}")
for token in (
    '_name = "fleetone.supplies.tx.line"',
    "models.Constraint",
    "analytic_tag_ids",
    '"fleetone.cost.tag"',
    "posted_issue_value",
    "_validate_reserved_or_available",
    "action_open_part",
    "action_open_source_inventory",
    "action_open_stock_move",
    "_clear_readiness_evidence",
):
    if token not in line_text:
        fail(f"line Supplies contract missing: {token}")
for token in (
    "group_fleetone_supplies_viewer",
    "group_fleetone_supplies_user",
    "group_fleetone_supplies_manager",
):
    if token not in common_text:
        fail(f"backend Supplies authorization missing: {token}")

if "stock.quant" in header_text or "stock.quant" in line_text:
    fail("production Supplies workflow must consume Inventory Master/Odoo Stock, not access stock.quant directly")
if "fleetone.vehicle.master" in header_text + line_text:
    fail("duplicate Unit master forbidden; fleet.vehicle is canonical")
if "fleetone_purchase" in header_text + line_text:
    fail("Purchase owner executable reference forbidden in Supplies #17")

# ---------------------------------------------------------------------------
# XML / UI / SECURITY / DATA
# ---------------------------------------------------------------------------
xml_ids: list[str] = []
xml_count = 0
view_type_counts = Counter()
button_names = set()
for path in sorted(ROOT.rglob("*.xml")):
    rel = path.relative_to(ROOT).as_posix()
    try:
        tree = ET.parse(path)
        xml_count += 1
    except Exception as exc:
        fail(f"XML parse failed: {rel}: {exc}")
        continue
    for elem in tree.getroot().iter():
        if elem.get("id"):
            xml_ids.append(elem.get("id"))
        if elem.tag in {"list", "form", "search", "kanban", "pivot", "graph"}:
            view_type_counts[elem.tag] += 1
        if elem.tag == "button" and elem.get("name"):
            button_names.add(elem.get("name"))
if len(xml_ids) != len(set(xml_ids)):
    duplicates = sorted(k for k, v in Counter(xml_ids).items() if v > 1)
    fail(f"duplicate XML IDs: {duplicates}")

views = read("views/supplies_transaction_views.xml")
if "<tree" in views:
    fail("obsolete <tree> found; Odoo 19 list views must use <list>")
for token in (
    '<list string="Supplies Issues"',
    '<search string="Search Supplies Issues"',
    '<search string="Search Supplies Issue Lines"',
    '<pivot string="Supplies Analysis"',
    '<graph string="Supplies Analysis"',
    '<kanban string="Supplies Issues"',
    'widget="statusbar"',
    "action_check_availability",
    "action_mark_ready",
    "action_post_issue",
    "action_sync_stock_result",
    "action_cancel",
    "action_reset_to_draft",
    "action_open_picking",
    "action_view_transactions",
    "action_view_source_inventory",
    "action_open_recipient",
    "action_open_vehicle",
    "action_duplicate_as_draft",
    "action_open_part",
    "action_open_source_inventory",
    "action_open_stock_move",
    "Print Issue Note",
    "analytic_tag_ids",
    "posted_issue_value",
    'view_mode">list,kanban,form',
    'view_mode">list,pivot,graph',
    "fleetone_supplies.group_fleetone_supplies_user",
    "fleetone_supplies.group_fleetone_supplies_manager",
):
    if token not in views:
        fail(f"enterprise UI evidence missing: {token}")

security_text = read("security/supplies_security.xml")
for token in (
    "res_groups_privilege_fleetone_supplies",
    "group_fleetone_supplies_viewer",
    "group_fleetone_supplies_user",
    "group_fleetone_supplies_auditor",
    "group_fleetone_supplies_manager",
    "fleetone_inventory.group_fleetone_inventory_viewer",
    "fleetone_inventory.group_fleetone_inventory_user",
    "fleetone_inventory.group_fleetone_inventory_auditor",
    "fleetone_inventory.group_fleetone_inventory_manager",
):
    if token not in security_text:
        fail(f"security role contract missing: {token}")

acl_rows = []
acl_path = ROOT / "security" / "ir.model.access.csv"
try:
    with acl_path.open("r", encoding="utf-8-sig", newline="") as handle:
        acl_rows = list(csv.DictReader(handle))
except Exception as exc:
    fail(f"ACL CSV parse failed: {exc}")
acl_ids = {row.get("id") for row in acl_rows}
for acl_id in (
    "access_fleetone_supplies_fleetone_supplies",
    "access_fleetone_supplies_tx_viewer",
    "access_fleetone_supplies_tx_manager",
    "access_fleetone_supplies_tx_auditor",
    "access_fleetone_supplies_line_user",
    "access_fleetone_driver_supplies_viewer",
    "access_fleet_vehicle_supplies_viewer",
    "access_fleetone_cost_tag_supplies_viewer",
):
    if acl_id not in acl_ids:
        fail(f"required/preserved ACL missing: {acl_id}")
for row in acl_rows:
    gid = row.get("group_id:id", "")
    if row.get("model_id:id") in {"model_fleetone_supplies_tx", "model_fleetone_supplies_tx_line"}:
        if not gid.startswith("fleetone_supplies.group_fleetone_supplies_"):
            fail(f"Supplies-owned ACL must use dedicated Supplies groups: {row.get('id')}")

rules = read("security/supplies_record_rules.xml")
for token in (
    "rule_fleetone_supplies_tx_company",
    "rule_fleetone_supplies_tx_line_company",
    "rule_fleetone_driver_supplies_company",
    "rule_fleet_vehicle_supplies_company",
    "company_ids",
    "fleetone_unit_id",
):
    if token not in rules:
        fail(f"company/supporting record-rule contract missing: {token}")

stock_view = read("views/stock_picking_views.xml")
if "fleetone_supplies.group_fleetone_supplies_user" not in stock_view:
    fail("Stock Picking Supplies navigation must be UI-restricted to Supplies User")
settings_view = read("views/res_config_settings_views.xml")
if "fleetone_supplies.group_fleetone_supplies_manager" not in settings_view:
    fail("Supplies settings block must be UI-restricted to Supplies Manager")

master_navigation = read("views/master_navigation_views.xml")
for token in (
    "fleetone_driver.view_fleetone_driver_form",
    "fleetone_inventory.view_fleetone_part_form",
    "fleetone_inventory.fleet_vehicle_view_form_inherit_fleetone_inventory",
    "action_view_supplies_issues",
    "action_view_supplies_issue_lines",
    "action_view_fleetone_supplies_issues",
):
    if token not in master_navigation:
        fail(f"master navigation UI contract missing: {token}")

required_files = (
    "README.md", "SECURITY.md", "CODEX_REPORT.md",
    "security/supplies_security.xml", "security/ir.model.access.csv",
    "security/supplies_record_rules.xml", "data/supplies_sequence.xml",
    "report/supplies_report_templates.xml", "report/supplies_report.xml",
    "views/supplies_transaction_views.xml", "views/res_config_settings_views.xml",
    "views/stock_picking_views.xml", "views/master_navigation_views.xml",
    "views/supplies_menu.xml",
    "tests/test_supplies_core.py", "tests/test_supplies_security_ui.py",
    "docs/FLEETONE_SUPPLIES_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_SUPPLIES_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_SUPPLIES_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_SUPPLIES_MODEL_OWNERSHIP.md",
    "docs/FLEETONE_SUPPLIES_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_SUPPLIES_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_SUPPLIES_UI_UX_MATRIX.md",
    "docs/FLEETONE_SUPPLIES_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/RUNTIME_TESTING.md",
)
for rel in required_files:
    if not (ROOT / rel).is_file():
        fail(f"required enterprise artifact missing: {rel}")

# ---------------------------------------------------------------------------
# TEST SOURCE / HARD-GATE DOCUMENTATION
# ---------------------------------------------------------------------------
test_methods = 0
for path in sorted((ROOT / "tests").glob("test_*.py")):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    except Exception:
        continue
    test_methods += sum(
        1 for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
    )
if test_methods < 25:
    fail(f"prepared Odoo test coverage too small: {test_methods} methods (minimum 25)")

test_text = "\n".join(
    p.read_text(encoding="utf-8-sig", errors="replace")
    for p in sorted((ROOT / "tests").glob("test_*.py"))
)
if "assertRaises(Exception)" in test_text:
    fail("broad assertRaises(Exception) forbidden in Supplies tests")
for token in (
    "inventory_only",
    "group_fleetone_supplies_viewer",
    "group_fleetone_supplies_user",
    "group_fleetone_supplies_manager",
    "list,kanban,form",
    "list,pivot,graph",
    "analytic_tag_ids",
):
    if token not in test_text:
        fail(f"test coverage contract missing: {token}")

guardrail = read("docs/FLEETONE_SUPPLIES_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md")
for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
    token = "PROJECT IDENTITY PREFLIGHT" if gate == 0 else f"HARD GATE {gate}"
    if token not in guardrail:
        fail(f"Enterprise Development Guardrail missing {token}")
if "HARD GATE 11" in guardrail:
    fail("Hard Gate 11 must not be invented; user numbering intentionally skips it")
for phrase in (
    "Codex",
    "bounded implementation worker",
    "not architect",
    "not simplifier",
    "retry",
):
    if phrase.lower() not in guardrail.lower():
        fail(f"Codex guardrail phrase missing: {phrase}")

# ---------------------------------------------------------------------------
# FINAL REPORT
# ---------------------------------------------------------------------------
status = "PASS" if not ERRORS else "FAIL"
field_count = sum(len(info["fields"]) for info in model_info.values())
method_count = sum(len(info["methods"]) for info in model_info.values())
report_lines = [
    f"SOURCE_STATIC_VALIDATION: {status}",
    f"PROJECT_IDENTITY_PREFLIGHT: {'PASS' if not ERRORS else 'REVIEW'}",
    f"PYTHON_AST_COMPILE: {'PASS' if python_compile_count == python_count else 'FAIL'} ({python_compile_count}/{python_count})",
    f"XML_PARSE: {'PASS' if xml_count == len(list(ROOT.rglob('*.xml'))) else 'FAIL'} ({xml_count})",
    f"MODEL_EXTENSION_IDENTITIES: {len(model_info)}",
    f"FIELD_DECLARATIONS: {field_count}",
    f"METHOD_DECLARATIONS: {method_count}",
    f"ODOO19_MODELS_CONSTRAINTS: {constraint_count}",
    f"LEGACY_SQL_CONSTRAINTS_REMAINING: {len(legacy_constraints)}",
    f"XML_IDS: {len(xml_ids)}",
    f"ACL_ROWS: {len(acl_rows)}",
    f"TEST_METHOD_COUNT: {test_methods}",
    f"LIST_VIEW_COUNT: {view_type_counts['list']}",
    f"SEARCH_VIEW_COUNT: {view_type_counts['search']}",
    f"FORM_VIEW_COUNT: {view_type_counts['form']}",
    f"KANBAN_VIEW_COUNT: {view_type_counts['kanban']}",
    f"PIVOT_VIEW_COUNT: {view_type_counts['pivot']}",
    f"GRAPH_VIEW_COUNT: {view_type_counts['graph']}",
    "CORE247_DEPENDENCY: FORBIDDEN",
    f"LATER_ADDON_DEPENDENCY_GATE: {'PASS' if not any('forward/later' in e for e in ERRORS) else 'FAIL'}",
    f"DIGIT_PREFIX_BACKUP_GATE: {'PASS' if not any('digit-prefixed' in e for e in ERRORS) else 'FAIL'}",
    f"CACHE_ARTIFACT_GATE: {'PASS' if not any('cache/bytecode' in e for e in ERRORS) else 'FAIL'}",
    f"DEDICATED_SUPPLIES_SECURITY_GATE: {'PASS' if not any('security' in e.lower() or 'ACL' in e for e in ERRORS) else 'REVIEW'}",
    f"SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: {'YES' if not ERRORS else 'NO'}",
    "CODEX_EXECUTED: NO",
    "RUNTIME_EXECUTED: NO",
    "WINDOWS_ODOO_INSTALL_VALIDATED: NO",
    "",
    "ERRORS:",
]
report_lines.extend([f"- {item}" for item in ERRORS] or ["- None"])
REPORT.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
print("\n".join(report_lines))
sys.exit(0 if not ERRORS else 1)

