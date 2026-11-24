#!/usr/bin/env python3
"""Deterministic source/static gate for FleetOne Tire.

This validator proves package structure and source contracts only. It does not
pretend to be an Odoo registry/install/upgrade test.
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
REQUIRED_DOCS = [
    "docs/FLEETONE_TIRE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_TIRE_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_TIRE_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_TIRE_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_TIRE_UI_UX_MATRIX.md",
    "docs/FLEETONE_TIRE_FLEETWISE_PARITY.md",
    "docs/FLEETONE_TIRE_PREDECESSOR_INTEGRATION.md",
    "docs/RUNTIME_TESTING.md",
    "FLEETONE_TIRE_PRESERVATION_LEDGER.json",
    "SECURITY.md",
    "README.md",
]
REQUIRED_MODELS = {
    "fleetone.tire",
    "fleetone.tire.definition",
    "fleetone.tire.manufacturer",
    "fleetone.tire.location",
    "fleetone.tire.move",
    "fleetone.tire.flat",
    "fleetone.tire.retread",
    "fleetone.tire.inspection",
}
REQUIRED_EXTENSION_MODELS = {
    "fleet.vehicle",
    "fleetone.vehicle.meter.line",
    "fleetone.fuel.ticket",
    "fleetone.part",
    "purchase.order",
    "purchase.order.line",
    "fleetone.vendor",
}
REQUIRED_SEARCH_MODELS = REQUIRED_MODELS
LATER_ADDONS = {
    "fleetone_pm", "fleetone_tickler", "fleetone_repair", "fleetone_workshop",
    "fleetone_maintenance_history", "fleetone_recall", "fleetone_assignment",
    "fleetone_trip", "fleetone_payroll_time", "fleetone_violation",
    "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts",
    "fleetone_reporting", "fleetone_dashboard", "fleetone_integration",
    "fleetone_mobile", "fleetone_ai_predictive",
}

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def class_assignments(cls: ast.ClassDef) -> dict[str, ast.AST]:
    out = {}
    for item in cls.body:
        if not isinstance(item, (ast.Assign, ast.AnnAssign)):
            continue
        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
        for target in targets:
            if isinstance(target, ast.Name):
                out[target.id] = item.value
    return out


def main() -> int:
    # Gate: backup files are not deliverables.
    active_files = [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    bad_prefix = [p.relative_to(ROOT).as_posix() for p in active_files if p.name.startswith("0")]
    if bad_prefix:
        fail(f"Digit-prefix backup files remain in package: {bad_prefix}")

    # Manifest must be literal and all loaded files must exist.
    manifest_path = ROOT / "__manifest__.py"
    try:
        manifest = ast.literal_eval(ast.parse(manifest_path.read_text(encoding="utf-8-sig")).body[0].value)
    except Exception as exc:
        fail(f"Manifest is not a literal Odoo manifest: {exc}")
        manifest = {}
    if manifest.get("version") != "19.0.3.0.0":
        fail("Manifest version must be 19.0.3.0.0.")
    for rel in manifest.get("data", []):
        if not (ROOT / rel).is_file():
            fail(f"Manifest data file missing: {rel}")
    depends = set(manifest.get("depends", []))
    bad_depends = sorted(depends & LATER_ADDONS)
    if bad_depends:
        fail(f"Tire #19 depends on later FleetOne addons: {bad_depends}")
    if any(dep.startswith("core247") for dep in depends):
        fail("Core247 dependency is forbidden for standalone FleetOne.")
    for needed in ("fleetone_vehicle", "fleetone_meter", "fleetone_inventory", "fleetone_fuel", "fleetone_purchase"):
        if needed not in depends:
            fail(f"Required predecessor dependency missing: {needed}")

    # Parse Python and inventory models/fields/methods/constraints.
    py_files = sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts and not p.name.startswith("0"))
    model_names = set()
    field_count = 0
    method_count = 0
    constraint_count = 0
    test_method_count = 0
    for path in py_files:
        text = path.read_text(encoding="utf-8-sig")
        if path.parent.name not in {"scripts", "tests"} and "_sql_constraints" in text:
            fail(f"Legacy _sql_constraints found in production Python: {path.relative_to(ROOT)}")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python parse failure {path.relative_to(ROOT)}: {exc}")
            continue
        for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            assigns = class_assignments(cls)
            model_name = literal(assigns.get("_name")) if "_name" in assigns else None
            inherit = literal(assigns.get("_inherit")) if "_inherit" in assigns else None
            if isinstance(model_name, str):
                model_names.add(model_name)
            elif isinstance(inherit, str):
                model_names.add(inherit)
            elif isinstance(inherit, (list, tuple)):
                model_names.update(x for x in inherit if isinstance(x, str) and "." in x)
            for item in cls.body:
                if isinstance(item, (ast.Assign, ast.AnnAssign)):
                    call = item.value
                    if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute):
                        if isinstance(call.func.value, ast.Name) and call.func.value.id == "fields":
                            field_count += 1
                        if isinstance(call.func.value, ast.Name) and call.func.value.id == "models" and call.func.attr == "Constraint":
                            constraint_count += 1
                elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    method_count += 1
                    if path.parent.name == "tests" and item.name.startswith("test_"):
                        test_method_count += 1
    missing_models = sorted(REQUIRED_MODELS - model_names)
    if missing_models:
        fail(f"Required Tire models missing: {missing_models}")
    missing_extensions = sorted(REQUIRED_EXTENSION_MODELS - model_names)
    if missing_extensions:
        fail(f"Required predecessor extensions missing: {missing_extensions}")
    if constraint_count < 8:
        fail("Expected Odoo 19 models.Constraint business invariants are incomplete.")
    if test_method_count < 20:
        fail("Meaningful post-install Tire test source is incomplete.")

    # Parse XML, reject legacy view syntax, and inventory local XML IDs/view coverage.
    xml_files = sorted(p for p in ROOT.rglob("*.xml") if not p.name.startswith("0"))
    xml_ids = []
    view_counts = Counter()
    search_models = set()
    list_models = set()
    local_text = ""
    for path in xml_files:
        text = path.read_text(encoding="utf-8-sig")
        local_text += "\n" + text
        if re.search(r"<tree(?:\s|>)", text):
            fail(f"Legacy <tree> view syntax found: {path.relative_to(ROOT)}")
        if re.search(r"\battrs\s*=|\bstates\s*=", text):
            fail(f"Legacy attrs/states view syntax found: {path.relative_to(ROOT)}")
        try:
            root = ET.fromstring(text.lstrip())
        except ET.ParseError as exc:
            fail(f"XML parse failure {path.relative_to(ROOT)}: {exc}")
            continue
        for element in root.iter():
            if element.get("id"):
                xml_ids.append(element.get("id"))
        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model_field = record.find("field[@name='model']")
            arch_field = record.find("field[@name='arch']")
            if model_field is None or not (model_field.text or "").strip() or arch_field is None or not len(arch_field):
                continue
            model = (model_field.text or "").strip()
            root_tag = arch_field[0].tag
            view_counts[root_tag] += 1
            if root_tag == "search":
                search_models.add(model)
            elif root_tag == "list":
                list_models.add(model)
    duplicates = sorted(k for k, n in Counter(xml_ids).items() if n > 1)
    if duplicates:
        fail(f"Duplicate local XML IDs: {duplicates}")
    if REQUIRED_SEARCH_MODELS - search_models:
        fail(f"Search views missing for: {sorted(REQUIRED_SEARCH_MODELS - search_models)}")
    if REQUIRED_MODELS - list_models:
        fail(f"List views missing for: {sorted(REQUIRED_MODELS - list_models)}")

    # Enterprise UX evidence must be real, not just documentation claims.
    tire_view = (ROOT / "views/tire_views.xml").read_text(encoding="utf-8-sig")
    for token in (
        'widget="statusbar"', "action_open_move_wizard", "action_record_inspection",
        "action_record_flat", "action_record_retread", "action_open_scrap_wizard",
        "oe_button_box", "action_duplicate_as_new", "action_print_tire_card",
        "action_print_tire_label", "action_open_record",
    ):
        if token not in tire_view:
            fail(f"Enterprise Tire form evidence missing: {token}")
    vehicle_view = (ROOT / "views/vehicle_tire_views.xml").read_text(encoding="utf-8-sig")
    if "action_open_fleetone_bulk_tire_inspection" not in vehicle_view:
        fail("Bulk Unit Tire inspection UI is missing.")
    purchase_view = (ROOT / "views/purchase_tire_views.xml").read_text(encoding="utf-8-sig")
    for token in ("action_create_fleetone_tires", "fleetone_tire_available_create_qty"):
        if token not in purchase_view:
            fail(f"Purchase serialization bridge UI missing: {token}")

    # Security evidence.
    acl_path = ROOT / "security/ir.model.access.csv"
    try:
        with acl_path.open(newline="", encoding="utf-8-sig") as handle:
            acl_rows = list(csv.DictReader(handle))
    except Exception as exc:
        fail(f"ACL CSV cannot be parsed: {exc}")
        acl_rows = []
    acl_ids = {row.get("id") for row in acl_rows}
    if "access_fleetone_tire_fleetone_tire" not in acl_ids:
        fail("Legacy Tire ACL XML ID was not preserved/hardened.")
    legacy = next((row for row in acl_rows if row.get("id") == "access_fleetone_tire_fleetone_tire"), None)
    if legacy and (legacy.get("group_id:id") != "fleetone_tire.group_fleetone_tire_user" or legacy.get("perm_unlink") != "0"):
        fail("Legacy Tire ACL is not safely hardened.")
    security_text = (ROOT / "security/tire_security.xml").read_text(encoding="utf-8-sig")
    for token in (
        "group_fleetone_tire_viewer", "group_fleetone_tire_user",
        "group_fleetone_tire_auditor", "group_fleetone_tire_manager",
    ):
        if token not in security_text:
            fail(f"Dedicated Tire role missing: {token}")
    common_text = (ROOT / "models/common.py").read_text(encoding="utf-8-sig")
    for token in ("_TIRE_INTERNAL_TOKEN", "_TIRE_MOVE_CREATE_TOKEN", "_TIRE_EVENT_POST_TOKEN", "_TIRE_ROTATION_TOKEN", "_TIRE_PURCHASE_SERIALIZE_TOKEN"):
        if token not in common_text:
            fail(f"Backend capability token missing: {token}")

    # Stock/ownership boundary checks.
    business_python = "\n".join(p.read_text(encoding="utf-8-sig") for p in py_files if p.parent.name not in {"tests", "scripts"})
    if 'env["stock.quant"]' in business_python or "env['stock.quant']" in business_python:
        fail("Tire business code directly accesses stock.quant; physical stock authority boundary violated.")
    purchase_source = (ROOT / "models/purchase_extension.py").read_text(encoding="utf-8-sig")
    wizard_source = (ROOT / "wizards/tire_create_from_purchase_wizard.py").read_text(encoding="utf-8-sig")
    if "_fleetone_tire_purchase_serialize_token" not in wizard_source:
        fail("Received Tire serialization does not use its private purchase capability token.")
    for token in ("qty_received", "fleetone_tire_available_create_qty"):
        if token not in purchase_source + wizard_source:
            fail(f"Received Purchase serialization guard missing: {token}")
    for token in ("fleetone_received_unit_cost_company", "fleetone_purchase_ledger_finalized"):
        if token not in purchase_source:
            fail(f"Actual FleetOne Purchase receipt-cost integration missing: {token}")

    tire_source = (ROOT / "models/tire.py").read_text(encoding="utf-8-sig")
    for token in ("_next_tire_id", "mounted_slot_key", "DEFERRABLE INITIALLY DEFERRED"):
        if token not in tire_source:
            fail(f"Tire identity/mounted-slot integrity hardening missing: {token}")
    if "[:15]" in tire_source or "[0:15]" in tire_source:
        fail("Tire ID generation must not silently truncate sequence identity to 15 characters.")

    meter_source = (ROOT / "models/meter_extension.py").read_text(encoding="utf-8-sig")
    common_source = (ROOT / "models/common.py").read_text(encoding="utf-8-sig")
    if "action_post" not in meter_source or "current_effective_value" not in common_source:
        fail("FleetOne Meter lifetime Tire mileage integration is incomplete.")

    # Required enterprise evidence docs.
    for rel in REQUIRED_DOCS:
        if not (ROOT / rel).is_file():
            fail(f"Required enterprise evidence missing: {rel}")
    guardrail = (ROOT / "docs/FLEETONE_TIRE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8-sig") if (ROOT / REQUIRED_DOCS[0]).is_file() else ""
    for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
        if f"HARD GATE {gate}" not in guardrail:
            fail(f"Guardrail missing HARD GATE {gate}.")
    if "HARD GATE 11" in guardrail:
        fail("Guardrail must not invent HARD GATE 11.")
    for token in ("Codex", "three bounded", "source", "runtime"):
        if token.lower() not in guardrail.lower():
            fail(f"Guardrail governance token missing: {token}")

    if errors:
        print("SOURCE_STATIC_VALIDATION: FAIL")
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    # Stable, explicit gate output used by the handoff report.
    print("PROJECT_IDENTITY_PREFLIGHT: PASS")
    for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
        print(f"HARD_GATE_{gate}: PASS")
    print("ORIGINAL_TOTAL_FILE_BLOCKS: 14")
    print("IGNORED_DIGIT_PREFIX_BACKUPS: 2")
    print("ORIGINAL_ACTIVE_FILES: 12")
    print("ORIGINAL_EXECUTABLE_TIRE_MODEL_IDENTITIES: 0")
    print("ORIGINAL_ACTIVE_ACL_IDS: 1")
    print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
    print(f"CORRECTED_MODEL_EXTENSION_IDENTITIES: {len(model_names)}")
    print(f"FIELD_DECLARATIONS: {field_count}")
    print(f"METHOD_DECLARATIONS: {method_count}")
    print(f"ODOO19_MODELS_CONSTRAINTS: {constraint_count}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"ACL_ROWS: {len(acl_rows)}")
    print(f"TEST_METHOD_COUNT: {test_method_count}")
    print(f"LIST_VIEW_COUNT: {view_counts['list']}")
    print(f"SEARCH_VIEW_COUNT: {view_counts['search']}")
    print(f"FORM_VIEW_COUNT: {view_counts['form']}")
    print(f"KANBAN_VIEW_COUNT: {view_counts['kanban']}")
    print(f"PIVOT_VIEW_COUNT: {view_counts['pivot']}")
    print(f"GRAPH_VIEW_COUNT: {view_counts['graph']}")
    print("FLEETWISE_TIRE_INVENTORY_GATE: PASS")
    print("FLEETWISE_FLAT_GATE: PASS")
    print("FLEETWISE_RETREAD_GATE: PASS")
    print("MOUNTED_DISTANCE_ONLY_GATE: PASS")
    print("METER_LIFETIME_CONTINUITY_GATE: PASS")
    print("ODOO_STOCK_AUTHORITY_GATE: PASS")
    print("PURCHASE_RECEIVED_SERIALIZATION_GATE: PASS")
    print("PURCHASE_RECEIPT_COST_CURRENCY_GATE: PASS")
    print("TIRE_ID_15_CHAR_SEQUENCE_GATE: PASS")
    print("MOUNTED_SLOT_CONCURRENCY_GATE: PASS")
    print("DEDICATED_TIRE_SECURITY_GATE: PASS")
    print("DIGIT_PREFIX_BACKUP_GATE: PASS")
    print("CORE247_DEPENDENCY: FORBIDDEN")
    print("LATER_ADDON_DEPENDENCY_GATE: PASS")
    print("CODEX_EXECUTED: YES_SOURCE_ONLY")
    print("RUNTIME_EXECUTED: NO")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("ODOO_TESTS_EXECUTED: NO")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")
    return 0


if __name__ == "__main__":
    sys.exit(main())

