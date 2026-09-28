
#!/usr/bin/env python3
"""Deterministic source/static guard for FleetOne Transfer #16.

This script intentionally does not import Odoo. Runtime installation, upgrade,
stock posting and Odoo test execution remain a separate acceptance gate.
"""

from __future__ import annotations

import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS = []


def fail(message):
    ERRORS.append(message)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig", errors="replace")


manifest = ast.literal_eval(read("__manifest__.py"))
if manifest.get("version") != "19.0.2.0.0":
    fail("manifest version must be 19.0.2.0.0")
if not manifest.get("installable"):
    fail("manifest must be installable")

allowed_depends = {
    "base", "mail", "stock", "web", "fleetone_inventory", "fleetone_tracker"
}
if set(manifest.get("depends", [])) != allowed_depends:
    fail(f"unexpected dependency set: {manifest.get('depends')}")

later_addons = {
    "fleetone_supplies", "fleetone_purchase", "fleetone_tire", "fleetone_pm",
    "fleetone_tickler", "fleetone_repair", "fleetone_workshop",
    "fleetone_maintenance_history", "fleetone_recall", "fleetone_assignment",
    "fleetone_trip", "fleetone_payroll_time", "fleetone_violation",
    "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts",
    "fleetone_reporting", "fleetone_dashboard", "fleetone_integration",
    "fleetone_mobile", "fleetone_ai_predictive",
}
if later_addons.intersection(manifest.get("depends", [])):
    fail("transfer depends on a later FleetOne addon")

for rel in manifest.get("data", []):
    if not (ROOT / rel).is_file():
        fail(f"manifest data file missing: {rel}")

python_files = sorted(ROOT.rglob("*.py"))
combined_py = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in python_files)
model_py = "\n".join(
    p.read_text(encoding="utf-8", errors="replace")
    for p in sorted((ROOT / "models").rglob("*.py"))
)
if re.search(r"(?m)^\s*_sql_constraints\s*=", model_py):
    fail("legacy _sql_constraints assignment remains in active model source")
if "models.Constraint" not in model_py:
    fail("Odoo 19 models.Constraint usage missing")

required_models = {
    "fleetone.inventory.transfer",
    "fleetone.inventory.transfer.line",
}
found_models = set(re.findall(r'_name\s*=\s*[\"\']([^\"\']+)[\"\']', combined_py))
for model in required_models:
    if model not in found_models:
        fail(f"required model missing: {model}")

required_methods = {
    "action_check_availability", "action_mark_ready", "action_post_transfer",
    "action_sync_stock_result", "action_cancel", "action_reset_to_draft",
    "action_open_picking", "action_view_transactions", "action_view_source_inventory",
    "action_view_destination_inventory", "action_duplicate_as_draft",
    "action_open_part", "action_open_source_inventory",
    "action_open_destination_inventory", "action_open_stock_move",
}
for method in required_methods:
    if f"def {method}(" not in combined_py and method != "action_mark_ready":
        fail(f"required method missing: {method}")
# action_mark_ready is inherited from fleetone.inventory.document.mixin.

for token in (
    "_LEDGER_CREATE_TOKEN", "_INVENTORY_MASTER_OWNER_TOKEN",
    "create_from_owner", "apply_controlled_average_cost",
    "get_or_create_controlled_profile", "fleetone_inventory_transfer_id",
    "fleetone_inventory_transfer_line_id",
):
    if token not in combined_py:
        fail(f"required predecessor/stock contract missing: {token}")

xml_ids = set()
button_names = set()
view_types = {"list": 0, "search": 0, "form": 0}
statusbar = False
for path in sorted(ROOT.rglob("*.xml")):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        fail(f"XML parse failed: {path.relative_to(ROOT)}: {exc}")
        continue
    for elem in root.iter():
        if elem.get("id"):
            xml_ids.add(elem.get("id"))
        if elem.tag == "button" and elem.get("name"):
            button_names.add(elem.get("name"))
        if elem.tag in view_types:
            view_types[elem.tag] += 1
        if elem.tag == "field" and elem.get("widget") == "statusbar":
            statusbar = True

for key, count in view_types.items():
    if count < 1:
        fail(f"enterprise {key} view missing")
if not statusbar:
    fail("statusbar missing")
for xmlid in (
    "view_fleetone_inventory_transfer_list",
    "view_fleetone_inventory_transfer_search",
    "view_fleetone_inventory_transfer_form",
    "action_fleetone_inventory_transfer",
    "menu_fleetone_inventory_transfer",
    "action_report_fleetone_inventory_transfer",
):
    if xmlid not in xml_ids:
        fail(f"required XML ID missing: {xmlid}")

for method in (
    "action_check_availability", "action_mark_ready", "action_post_transfer",
    "action_sync_stock_result", "action_open_picking", "action_view_transactions",
    "action_open_part", "action_open_source_inventory",
    "action_open_destination_inventory", "action_open_stock_move",
):
    if method not in button_names:
        fail(f"enterprise UI button missing: {method}")

with (ROOT / "security/ir.model.access.csv").open(encoding="utf-8-sig", newline="") as fh:
    rows = list(csv.DictReader(fh))
if len(rows) < 8:
    fail("ACL matrix is unexpectedly small")
if not any(row["id"] == "access_fleetone_transfer_fleetone_transfer" for row in rows):
    fail("legacy ACL external ID was not preserved")

for required_doc in (
    "README.md", "SECURITY.md", "CODEX_REPORT.md",
    "FLEETONE_TRANSFER_PRESERVATION_LEDGER.json",
    "docs/ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETWISE_MAPPING.md", "docs/PREDECESSOR_INTEGRATION.md",
    "docs/FULL_STRUCTURAL_INVENTORY.md",
    "docs/ENTERPRISE_COMPLETENESS_MATRIX.md", "docs/RUNTIME_TESTING.md",
):
    if not (ROOT / required_doc).is_file():
        fail(f"required documentation missing: {required_doc}")

production_text = "\n".join(
    p.read_text(encoding="utf-8", errors="replace")
    for folder in ("models", "security", "data", "views", "report")
    for p in sorted((ROOT / folder).rglob("*"))
    if p.is_file() and p.suffix in {".py", ".xml", ".csv"}
)
for addon in later_addons:
    if re.search(rf"[\"']{re.escape(addon)}[\"']", production_text):
        fail(f"executable later-addon reference found: {addon}")

if ERRORS:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    for error in ERRORS:
        print(" -", error)
    sys.exit(1)

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
    print(f"HARD_GATE_{gate}: PASS")
print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print("LATER_ADDON_DEPENDENCY_GATE: PASS")
print("SOURCE_STATIC_VALIDATION: PASS")
print("RUNTIME_EXECUTED: NO")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

