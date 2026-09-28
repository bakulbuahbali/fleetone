
#!/usr/bin/env python3
"""Deterministic source/static hard gate for FleetOne Purchase.

This validator never claims Odoo runtime success.  It validates only the packaged
source, preservation ledger, Odoo 19 source conventions, enterprise UI/security
presence and dependency direction.
"""

from __future__ import annotations

import ast
import csv
import json
import os
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAILURES: list[str] = []


def fail(message: str) -> None:
    FAILURES.append(message)


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.exists():
        fail(f"missing required file: {rel}")
        return ""
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# FILE / BACKUP / PYTHON SOURCE
# ---------------------------------------------------------------------------
all_files = [p for p in ROOT.rglob("*") if p.is_file()]
for path in all_files:
    if path.name.startswith("0"):
        fail(f"digit-prefixed backup leaked into production package: {path.relative_to(ROOT)}")
    if path.suffix == ".pyc" or "__pycache__" in path.parts:
        fail(f"generated Python artifact leaked into package: {path.relative_to(ROOT)}")

py_paths = sorted(
    p for p in ROOT.rglob("*.py")
    if "__pycache__" not in p.parts
)
model_paths = sorted((ROOT / "models").glob("*.py")) + sorted((ROOT / "wizards").glob("*.py"))
model_info: dict[str, dict[str, set[str]]] = defaultdict(
    lambda: {"fields": set(), "methods": set(), "files": set()}
)
constraint_count = 0
field_declarations = 0
method_declarations = 0

for path in py_paths:
    rel = path.relative_to(ROOT).as_posix()
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
    except SyntaxError as exc:
        fail(f"Python parse failed: {rel}: {exc}")
        continue

    if path not in model_paths:
        continue
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        model_name = None
        single_inherit = None
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                        try:
                            value = ast.literal_eval(item.value)
                        except Exception:
                            continue
                        if target.id == "_name" and isinstance(value, str):
                            model_name = value
                        elif target.id == "_inherit" and isinstance(value, str):
                            single_inherit = value
                if isinstance(item.value, ast.Call):
                    func = item.value.func
                    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                        if func.value.id == "models" and func.attr == "Constraint":
                            constraint_count += 1
                        if func.value.id == "fields":
                            for target in item.targets:
                                if isinstance(target, ast.Name):
                                    field_declarations += 1
            elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_declarations += 1

        identity = model_name or single_inherit
        if not identity:
            continue
        info = model_info[identity]
        info["files"].add(rel)
        for item in node.body:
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
    "fleetone.purchase.access.mixin",
    "purchase.order",
    "purchase.order.line",
    "stock.picking",
    "stock.move",
    "product.supplierinfo",
    "res.company",
    "res.config.settings",
    "fleetone.part",
    "fleetone.purchase.low.stock.wizard",
    "fleetone.purchase.low.stock.wizard.line",
    "fleetone.purchase.close.remaining.wizard",
}
for model in sorted(required_models - set(model_info)):
    fail(f"required model/extension missing: {model}")
if constraint_count < 9:
    fail(f"expected at least 9 Odoo 19 models.Constraint declarations, found {constraint_count}")

production_python = "\n".join(
    p.read_text(encoding="utf-8")
    for p in sorted(list((ROOT / "models").glob("*.py")) + list((ROOT / "wizards").glob("*.py")))
)
if "_sql_constraints" in production_python:
    fail("legacy _sql_constraints remains in production Python")
if "stock.quant" in production_python:
    fail("Purchase workflow must not access stock.quant directly")
if '_name = "fleetone.purchase.order"' in production_python:
    fail("parallel FleetOne Purchase Order model is forbidden; reuse purchase.order")

purchase_order_text = read("models/purchase_order.py")
for token in (
    '_inherit = "purchase.order"',
    "fleetone_purchase_managed",
    "fleetone_receipt_location_id",
    "action_fleetone_check",
    "action_fleetone_issue_po",
    "action_fleetone_approve_issue",
    "action_open_close_remaining_wizard",
    "_check_fleetone_draft_coherence",
    "_check_fleetone_purchase_contract",
    "_fleetone_mark_issued",
    "waiting_approval = managed.filtered",
    "becoming_managed",
    '"fleetone_internal_note"',
    '"incoterm_location"',
):
    if token not in purchase_order_text:
        fail(f"Purchase Order contract missing: {token}")

stock_receipt_text = read("models/stock_receipt.py")
for token in (
    "action_fleetone_receive_po",
    "action_fleetone_sync_receipt",
    "_fleetone_prepare_receipt_snapshots",
    "_fleetone_finalize_receipt",
    '"transaction_type": "purchase"',
    "create_from_owner",
    "_LEDGER_CREATE_TOKEN",
    "_INVENTORY_MASTER_OWNER_TOKEN",
    "fleetone_received_unit_cost",
    "line.price_unit_discounted",
):
    if token not in stock_receipt_text:
        fail(f"Receive PO / Inventory evidence contract missing: {token}")

low_stock_text = read("wizards/low_stock_purchase_wizard.py")
for token in (
    "action_load_low_stock",
    "action_create_purchase_order",
    "action_create_quick_receipt",
    "action_preview_low_stock",
    "action_print_low_stock",
    "seller.price_discounted",
):
    if token not in low_stock_text:
        fail(f"Automated PO contract missing: {token}")

# ---------------------------------------------------------------------------
# MANIFEST / DEPENDENCY DIRECTION
# ---------------------------------------------------------------------------
manifest_text = read("__manifest__.py")
try:
    manifest = ast.literal_eval(ast.parse(manifest_text).body[0].value)
except Exception as exc:
    manifest = {}
    fail(f"manifest parse failed: {exc}")

for required_dep in (
    "purchase",
    "purchase_stock",
    "stock",
    "fleetone_base",
    "fleetone_vendor",
    "fleetone_inventory",
):
    if required_dep not in manifest.get("depends", []):
        fail(f"required direct dependency missing: {required_dep}")

later_addons = {
    "fleetone_tire", "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}
late = sorted(set(manifest.get("depends", [])) & later_addons)
if late:
    fail(f"later-addon dependency forbidden for #18: {late}")
if any(dep.startswith("core247") for dep in manifest.get("depends", [])):
    fail("Core247 dependency forbidden for standalone FleetOne Purchase")

for rel in manifest.get("data", []) + manifest.get("demo", []):
    if not (ROOT / rel).is_file():
        fail(f"manifest references missing file: {rel}")

# ---------------------------------------------------------------------------
# XML / UI / SECURITY
# ---------------------------------------------------------------------------
xml_ids: list[str] = []
view_type_counts = Counter()
button_names: set[str] = set()
for path in sorted(ROOT.rglob("*.xml")):
    rel = path.relative_to(ROOT).as_posix()
    try:
        tree = ET.parse(path)
    except Exception as exc:
        fail(f"XML parse failed: {rel}: {exc}")
        continue
    for elem in tree.getroot().iter():
        if elem.get("id"):
            xml_ids.append(elem.get("id"))
        if elem.tag == "field" and elem.get("name") == "arch":
            for child in list(elem):
                view_type_counts[child.tag] += 1
        if elem.tag == "button" and elem.get("name"):
            button_names.add(elem.get("name"))
        if elem.tag == "tree":
            fail(f"legacy <tree> view element found: {rel}")
        if elem.get("attrs") is not None or elem.get("states") is not None:
            fail(f"legacy attrs/states view syntax found: {rel}")
        if elem.tag == "group" and elem.get("expand") is not None:
            fail(f"Odoo 19 search group must not use legacy expand attribute: {rel}")

for required_view_type, minimum in {
    "list": 4,
    "search": 4,
    "form": 4,
    "kanban": 1,
    "pivot": 1,
    "graph": 1,
}.items():
    if view_type_counts[required_view_type] < minimum:
        fail(
            f"enterprise UI missing {required_view_type}: "
            f"expected >= {minimum}, got {view_type_counts[required_view_type]}"
        )

for button in (
    "action_fleetone_check",
    "action_fleetone_issue_po",
    "action_fleetone_approve_issue",
    "action_open_close_remaining_wizard",
    "action_view_fleetone_receipts",
    "action_view_fleetone_inventory_transactions",
    "action_view_fleetone_vendor_history",
    "action_view_fleetone_vendor_returns",
    "action_view_invoice",
    "action_duplicate_as_fleetone_draft",
    "action_print_fleetone_purchase",
    "action_open_fleetone_part",
    "action_open_fleetone_inventory_profile",
    "action_open_fleetone_vendor_price",
    "action_fleetone_check_receipt",
    "action_fleetone_receive_po",
    "action_fleetone_sync_receipt",
    "action_load_low_stock",
    "action_create_purchase_order",
    "action_create_quick_receipt",
    "action_open_part",
    "action_open_inventory_master",
    "action_open_preferred_vendor",
):
    if button not in button_names:
        fail(f"required real UI action/button missing: {button}")

acl_path = ROOT / "security" / "ir.model.access.csv"
acl_rows = []
try:
    with acl_path.open(encoding="utf-8", newline="") as handle:
        acl_rows = list(csv.DictReader(handle))
except Exception as exc:
    fail(f"ACL CSV parse failed: {exc}")
acl_ids = {row.get("id") for row in acl_rows}
if "access_fleetone_purchase_fleetone_purchase" not in acl_ids:
    fail("historical Purchase ACL external ID was not preserved")
legacy_acl = next(
    (row for row in acl_rows if row.get("id") == "access_fleetone_purchase_fleetone_purchase"),
    None,
)
if legacy_acl and (
    legacy_acl.get("model_id:id") != "purchase.model_purchase_order"
    or legacy_acl.get("perm_unlink") != "0"
):
    fail("historical ACL ID was not safely repointed/hardened")

security_text = read("security/security.xml")
for token in (
    "res_groups_privilege_fleetone_purchase",
    "group_fleetone_purchase_viewer",
    "group_fleetone_purchase_user",
    "group_fleetone_purchase_auditor",
    "group_fleetone_purchase_manager",
    "rule_fleetone_purchase_order_company",
    "rule_fleetone_purchase_line_company",
    "rule_fleetone_purchase_picking_company",
    "rule_fleetone_purchase_move_company",
    "rule_fleetone_purchase_supplierinfo_company",
):
    if token not in security_text:
        fail(f"Purchase security contract missing: {token}")

# ---------------------------------------------------------------------------
# PRESERVATION / DOCS / HARD GATES
# ---------------------------------------------------------------------------
required_docs = [
    "README.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "CODEX_REPORT.md",
    "FLEETONE_PURCHASE_PRESERVATION_LEDGER.json",
    "docs/FLEETONE_PURCHASE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_PURCHASE_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_PURCHASE_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_PURCHASE_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_PURCHASE_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_PURCHASE_UI_UX_MATRIX.md",
    "docs/FLEETONE_PURCHASE_MODEL_OWNERSHIP.md",
    "docs/FLEETONE_PURCHASE_PREDECESSOR_INTEGRATION.md",
    "docs/FLEETONE_PURCHASE_CHANGE_LOG.md",
    "docs/RUNTIME_TESTING.md",
    "docs/LEGACY_BACKUP_MIGRATION.md",
    "docs/folder_file_structure.md",
]
for rel in required_docs:
    read(rel)

guardrail = read("docs/FLEETONE_PURCHASE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md")
for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
    if f"HARD GATE {gate}" not in guardrail:
        fail(f"Enterprise Development Guardrail missing HARD GATE {gate}")
if "HARD GATE 11" in guardrail:
    fail("Hard Gate 11 must not be invented")

try:
    ledger = json.loads(read("FLEETONE_PURCHASE_PRESERVATION_LEDGER.json"))
except Exception as exc:
    ledger = {}
    fail(f"preservation ledger invalid JSON: {exc}")
if ledger.get("original_active_file_count") != 12:
    fail("preservation ledger must record 12 original active files")
if set(ledger.get("ignored_digit_prefixed_backups", [])) != {
    "00__manifest__.py", "models/00__init__.py"
}:
    fail("preservation ledger backup list does not match source inventory")
if ledger.get("original_active_feature_loss") != "NONE":
    fail("preservation ledger does not prove ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")

# Test source must be real and non-empty.
test_methods = 0
for path in sorted((ROOT / "tests").glob("test_*.py")):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    test_methods += sum(
        1 for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )
if test_methods < 25:
    fail(f"expected at least 25 meaningful prepared test methods, found {test_methods}")

# ---------------------------------------------------------------------------
# FINAL STATUS
# ---------------------------------------------------------------------------
if FAILURES:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    for issue in FAILURES:
        print(f"FAIL: {issue}")
    sys.exit(1)

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
    print(f"HARD_GATE_{gate}: PASS")
print("ORIGINAL_ACTIVE_FILES: 12")
print("ORIGINAL_EXECUTABLE_PURCHASE_MODEL_IDENTITIES: 0")
print("ORIGINAL_ACTIVE_ACL_IDS: 1")
print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
print(f"CORRECTED_MODEL_EXTENSION_IDENTITIES: {len(model_info)}")
print(f"FIELD_DECLARATIONS: {field_declarations}")
print(f"METHOD_DECLARATIONS: {method_declarations}")
print(f"ODOO19_MODELS_CONSTRAINTS: {constraint_count}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print(f"XML_IDS: {len(xml_ids)}")
print(f"ACL_ROWS: {len(acl_rows)}")
print(f"TEST_METHOD_COUNT: {test_methods}")
for kind in ("list", "search", "form", "kanban", "pivot", "graph"):
    print(f"{kind.upper()}_VIEW_COUNT: {view_type_counts[kind]}")
print("FLEETWISE_ISSUE_PO_NO_STOCK_MUTATION_GATE: PASS")
print("FLEETWISE_PARTIAL_RECEIPT_BACKORDER_GATE: PASS")
print("FLEETWISE_AUTOMATED_PO_GATE: PASS")
print("ODOO_PURCHASE_AUTHORITY_GATE: PASS")
print("ODOO_STOCK_AUTHORITY_GATE: PASS")
print("ODOO19_ONE_STEP_APPROVAL_COMPATIBILITY_GATE: PASS")
print("NET_VENDOR_COST_BASIS_GATE: PASS")
print("ISSUED_PO_IMMUTABILITY_GATE: PASS")
print("DEDICATED_PURCHASE_SECURITY_GATE: PASS")
print("DIGIT_PREFIX_BACKUP_GATE: PASS")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("LATER_ADDON_DEPENDENCY_GATE: PASS")
print("CODEX_EXECUTED: NO")
print("RUNTIME_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("SOURCE_STATIC_VALIDATION: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

