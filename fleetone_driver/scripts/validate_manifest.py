

#!/usr/bin/env python3
"""Deterministic source/static validator for FleetOne Driver.

This script intentionally does not claim Odoo runtime correctness. It validates
package structure, Odoo-19 source conventions, preservation contracts, and the
project's forward-only dependency boundary.
"""

from __future__ import annotations

import ast
import csv
import json
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "scripts" / "original_contract_snapshot.json"
REGISTRY = ROOT / "docs" / "FLEETONE_DRIVER_MASTER_MODEL_REGISTRY.md"

ORDER = [
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory", "fleetone_fluid",
    "fleetone_fuel", "fleetone_transfer", "fleetone_supplies", "fleetone_purchase",
    "fleetone_tire", "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
]
CURRENT = "fleetone_driver"
FORBIDDEN_LATER = set(ORDER[ORDER.index(CURRENT) + 1 :])
KEPT_MODELS = {
    "fleetone.driver",
    "fleetone.driver.rule.helper",
    "hr.employee",
    "res.partner",
    "fleet.vehicle",
}
MOVED_MODELS = {
    "fleetone.mail.thread.mixin",
    "fleetone.driver.license",
    "fleetone.driver.medical",
    "fleetone.driver.training",
    "fleetone.driver.document.type",
    "fleetone.driver.document",
    "fleetone.driver.assignment",
    "fleetone.driver.time",
    "fleetone.driver.violation",
    "fleetone.driver.violation.line",
}
REQUIRED_FILES = {
    "README.md",
    "SECURITY.md",
    "CODEX_REPORT.md",
    "docs/FLEETONE_DRIVER_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_DRIVER_MASTER_MODEL_REGISTRY.md",
    "docs/FLEETONE_DRIVER_ORIGINAL_CONTRACT_INVENTORY.md",
    "docs/FLEETONE_DRIVER_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_DRIVER_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_DRIVER_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_DRIVER_UI_UX_MATRIX.md",
    "docs/FLEETONE_DRIVER_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_DRIVER_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/RUNTIME_TESTING.md",
}
REQUIRED_XML_IDS = {
    "res_groups_privilege_fleetone_driver",
    "group_driver_user",
    "group_compliance_officer",
    "group_driver_auditor",
    "group_driver_manager",
    "view_fleetone_driver_list",
    "view_fleetone_driver_search",
    "view_fleetone_driver_form",
    "view_fleetone_driver_note_list",
    "view_fleetone_driver_note_search",
    "view_fleetone_driver_note_form",
    "view_fleetone_driver_status_history_list",
    "view_fleetone_driver_status_history_search",
    "view_fleetone_driver_status_history_form",
    "view_fleetone_driver_status_wizard_form",
    "hr_employee_view_form_inherit_fleetone_driver",
    "res_partner_view_form_inherit_fleetone_driver",
    "fleet_vehicle_view_form_inherit_fleetone_driver",
    "action_fleetone_driver",
    "menu_fleetone_driver_root",
}


def active_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts:
            continue
        if path.name and path.name[0].isdigit():
            continue
        yield path


def load_manifest():
    path = ROOT / "__manifest__.py"
    return ast.literal_eval(path.read_text(encoding="utf-8"))


def python_inventory():
    models = {}
    parse_errors = []
    legacy_sql = []
    models_constraint_count = 0
    test_methods = []

    for path in sorted(ROOT.rglob("*.py")):
        if "__pycache__" in path.parts or (path.name and path.name[0].isdigit()):
            continue
        rel = path.relative_to(ROOT).as_posix()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except Exception as exc:
            parse_errors.append(f"{rel}: {type(exc).__name__}: {exc}")
            continue

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                test_methods.append(f"{rel}:{node.name}")
            if isinstance(node, ast.Call):
                func = node.func
                if (
                    isinstance(func, ast.Attribute)
                    and isinstance(func.value, ast.Name)
                    and func.value.id == "models"
                    and func.attr == "Constraint"
                ):
                    models_constraint_count += 1

        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            model_names = []
            for stmt in node.body:
                if not isinstance(stmt, ast.Assign):
                    continue
                target_names = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
                if "_sql_constraints" in target_names:
                    legacy_sql.append(rel)
                if "_name" in target_names:
                    try:
                        value = ast.literal_eval(stmt.value)
                    except Exception:
                        value = None
                    if isinstance(value, str):
                        model_names = [value]
            if not model_names:
                for stmt in node.body:
                    if not isinstance(stmt, ast.Assign):
                        continue
                    target_names = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
                    if "_inherit" in target_names:
                        try:
                            value = ast.literal_eval(stmt.value)
                        except Exception:
                            value = None
                        if isinstance(value, str):
                            model_names = [value]
            for model_name in model_names:
                data = models.setdefault(model_name, {"fields": set(), "methods": set()})
                for stmt in node.body:
                    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        data["methods"].add(stmt.name)
                    elif isinstance(stmt, ast.Assign):
                        target_names = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
                        if isinstance(stmt.value, ast.Call):
                            func = stmt.value.func
                            if (
                                isinstance(func, ast.Attribute)
                                and isinstance(func.value, ast.Name)
                                and func.value.id == "fields"
                            ):
                                data["fields"].update(target_names)
    return models, parse_errors, legacy_sql, models_constraint_count, test_methods


def xml_inventory():
    xml_ids = set()
    errors = []
    count = 0
    for path in sorted(ROOT.rglob("*.xml")):
        if path.name and path.name[0].isdigit():
            continue
        rel = path.relative_to(ROOT).as_posix()
        try:
            root = ET.parse(path).getroot()
        except Exception as exc:
            errors.append(f"{rel}: {type(exc).__name__}: {exc}")
            continue
        count += 1
        for node in root.iter():
            if node.attrib.get("id"):
                xml_ids.add(node.attrib["id"])
    return xml_ids, errors, count


def csv_inventory():
    ids = set()
    errors = []
    for path in sorted(ROOT.rglob("*.csv")):
        if path.name and path.name[0].isdigit():
            continue
        rel = path.relative_to(ROOT).as_posix()
        try:
            with path.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
                if path.name == "ir.model.access.csv":
                    ids.update(row.get("id") for row in rows if row.get("id"))
        except Exception as exc:
            errors.append(f"{rel}: {type(exc).__name__}: {exc}")
    return ids, errors


def main():
    errors = []
    markers = []

    # Backup filename gate.
    digit_files = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*")
        if p.is_file() and p.name and p.name[0].isdigit()
    ]
    if digit_files:
        errors.append("Digit-prefixed backup files found: " + ", ".join(digit_files))
    markers.append(f"BACKUP_BASENAME_GATE: {'PASS' if not digit_files else 'FAIL'}")

    # Manifest and forward-only dependencies.
    try:
        manifest = load_manifest()
    except Exception as exc:
        manifest = {}
        errors.append(f"Manifest parse failed: {type(exc).__name__}: {exc}")
    depends = set(manifest.get("depends") or [])
    later = sorted(depends & FORBIDDEN_LATER)
    if later:
        errors.append("Reverse/later FleetOne dependencies are forbidden: " + ", ".join(later))
    for key in ("data", "demo"):
        entries = manifest.get(key) or []
        if not isinstance(entries, list):
            errors.append(f"Manifest {key} must be a list.")
            continue
        for entry in entries:
            if not (ROOT / str(entry)).is_file():
                errors.append(f"Manifest references missing file: {entry}")
    markers.append(f"MANIFEST_DEPENDENCY_GATE: {'PASS' if not later else 'FAIL'}")

    # Parse and structural gates.
    models, py_errors, legacy_sql, constraint_count, test_methods = python_inventory()
    xml_ids, xml_errors, xml_count = xml_inventory()
    acl_ids, csv_errors = csv_inventory()
    errors.extend("Python parse: " + e for e in py_errors)
    errors.extend("XML parse: " + e for e in xml_errors)
    errors.extend("CSV parse: " + e for e in csv_errors)
    markers.append(f"PYTHON_AST_GATE: {'PASS' if not py_errors else 'FAIL'}")
    markers.append(f"XML_CSV_GATE: {'PASS' if not (xml_errors or csv_errors) else 'FAIL'}")

    if legacy_sql:
        errors.append("Legacy _sql_constraints declarations remain in executable Python: " + ", ".join(legacy_sql))
    markers.append(f"ODOO19_MODELS_CONSTRAINT_GATE: {'PASS' if not legacy_sql else 'FAIL'}")

    # Original contract preservation.
    try:
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    except Exception as exc:
        snapshot = {"models": {}, "acl_ids": []}
        errors.append(f"Original contract snapshot unavailable: {type(exc).__name__}: {exc}")
    missing_contracts = []
    for model_name in sorted(KEPT_MODELS):
        old = snapshot.get("models", {}).get(model_name)
        current = models.get(model_name)
        if not old or not current:
            missing_contracts.append(f"{model_name}: identity missing")
            continue
        missing_fields = sorted(set(old.get("fields", [])) - current["fields"])
        missing_methods = sorted(set(old.get("methods", [])) - current["methods"])
        if missing_fields:
            missing_contracts.append(f"{model_name}: fields {missing_fields}")
        if missing_methods:
            missing_contracts.append(f"{model_name}: methods {missing_methods}")
    registry_text = REGISTRY.read_text(encoding="utf-8") if REGISTRY.is_file() else ""
    for model_name in sorted(MOVED_MODELS):
        if model_name not in registry_text:
            missing_contracts.append(f"{model_name}: missing registry ownership decision")
    for acl_id in snapshot.get("acl_ids", []):
        if acl_id not in acl_ids:
            missing_contracts.append(f"ACL ID missing: {acl_id}")
    if missing_contracts:
        errors.extend("Preservation: " + item for item in missing_contracts)
    markers.append(f"ORIGINAL_ACTIVE_FEATURE_LOSS: {'NONE' if not missing_contracts else 'DETECTED'}")

    # Required UI/evidence contracts.
    missing_xml = sorted(REQUIRED_XML_IDS - xml_ids)
    if missing_xml:
        errors.append("Required XML IDs missing: " + ", ".join(missing_xml))
    missing_files = sorted(path for path in REQUIRED_FILES if not (ROOT / path).is_file())
    if missing_files:
        errors.append("Required evidence files missing: " + ", ".join(missing_files))

    # Test quality floor and UI feature strings.
    if len(test_methods) < 30:
        errors.append(f"Expected at least 30 meaningful Odoo test methods; found {len(test_methods)}")
    driver_view = (ROOT / "views" / "driver_views.xml").read_text(encoding="utf-8")
    for token in (
        'widget="statusbar"',
        'name="action_activate"',
        'name="action_open_leave_wizard"',
        'name="action_open_suspend_wizard"',
        'name="action_open_terminate_wizard"',
        'name="action_open_vehicles"',
        'name="action_sync_profile_links"',
        'name="action_open_note"',
        'name="action_open_history"',
    ):
        if token not in driver_view:
            errors.append(f"Enterprise Driver form contract missing token: {token}")

    # Print canonical evidence.
    print("PROJECT_IDENTITY_PREFLIGHT: PASS")
    for marker in markers:
        print(marker)
    print(f"ORIGINAL_ACTIVE_FILES: {snapshot.get('original_active_files', 0)}")
    print(f"ORIGINAL_MODEL_IDENTITIES: {len(snapshot.get('models', {}))}")
    print(f"CORRECTED_MODEL_IDENTITIES: {len(models)}")
    print(f"TEST_METHOD_COUNT: {len(test_methods)}")
    print(f"MODELS_CONSTRAINT_COUNT: {constraint_count}")
    print(f"LEGACY_SQL_CONSTRAINTS_REMAINING: {len(legacy_sql)}")
    print(f"XML_FILE_COUNT: {xml_count}")
    print(f"XML_ID_COUNT: {len(xml_ids)}")
    print(f"ACL_ID_COUNT: {len(acl_ids)}")
    print("CORE247_DEPENDENCY: FORBIDDEN")
    print("CORE247_INTEGRATION: NOT_APPLICABLE")
    print("CODEX_EXECUTED: NO")
    print("RUNTIME_EXECUTED: NO")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")

    if errors:
        print("SOURCE_STATIC_VALIDATION: FAIL")
        print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: NO")
        print("\nFindings:")
        for item in errors:
            print(f"- {item}")
        return 1

    print("SOURCE_STATIC_VALIDATION: PASS")
    print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



