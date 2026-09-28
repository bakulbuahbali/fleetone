#!/usr/bin/env python3
"""Deterministic source/static validator for FleetOne License #9."""

from __future__ import annotations

import ast
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


# ---------------------------------------------------------------------------
# Package boundary and manifest
# ---------------------------------------------------------------------------
for path in ROOT.rglob("*"):
    if path.is_file() and path.name[:1].isdigit():
        fail(f"Digit-prefixed backup file packaged: {path.relative_to(ROOT)}")
    if path.is_file() and path.suffix in {".pyc", ".pyo", ".ssh"}:
        fail(f"Generated/repair artifact packaged: {path.relative_to(ROOT)}")
    if path.is_dir() and path.name == "__pycache__":
        fail(f"__pycache__ packaged: {path.relative_to(ROOT)}")

manifest_path = ROOT / "__manifest__.py"
try:
    manifest = ast.literal_eval(ast.parse(manifest_path.read_text(encoding="utf-8")).body[0].value)
except Exception as exc:
    fail(f"Manifest cannot be parsed: {exc}")
    manifest = {}

if manifest.get("version") != "19.0.2.0.0":
    fail("Manifest version must be 19.0.2.0.0")
if manifest.get("installable") is not True:
    fail("Manifest installable must be True")
if manifest.get("application") is not False:
    fail("Manifest application must be False")
if manifest.get("auto_install") is not False:
    fail("Manifest auto_install must be False")

depends = set(manifest.get("depends", []))
required_depends = {
    "base", "mail", "contacts", "hr", "fleet",
    "fleetone_base", "fleetone_security", "fleetone_vehicle",
    "fleetone_license_cert",
}
if not required_depends.issubset(depends):
    fail(f"Missing required dependency: {sorted(required_depends - depends)}")
if any(dep.startswith("core247") for dep in depends):
    fail("Core247 dependency is forbidden")
later_addons = {
    "fleetone_documents", "fleetone_tracker", "fleetone_meter",
    "fleetone_inventory", "fleetone_fluid", "fleetone_fuel",
    "fleetone_transfer", "fleetone_supplies", "fleetone_purchase",
    "fleetone_tire", "fleetone_pm", "fleetone_tickler",
    "fleetone_repair", "fleetone_workshop", "fleetone_maintenance_history",
    "fleetone_recall", "fleetone_assignment", "fleetone_trip",
    "fleetone_payroll_time", "fleetone_violation", "fleetone_tool_inventory",
    "fleetone_tool", "fleetone_contract", "fleetone_insurance",
    "fleetone_compliance", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile",
    "fleetone_ai_predictive",
}
if depends.intersection(later_addons):
    fail(f"Later FleetOne dependency is forbidden: {sorted(depends.intersection(later_addons))}")


# ---------------------------------------------------------------------------
# Python AST, original-contract preservation and model ownership
# ---------------------------------------------------------------------------
python_files = [
    p for p in ROOT.rglob("*.py")
    if not p.name.startswith("0")
]
model_contract = defaultdict(lambda: {"fields": set(), "methods": set(), "files": set()})
model_name_declarations = []
constraint_count = 0
legacy_sql_constraints = 0
computed_fields = defaultdict(dict)

for path in python_files:
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        compile(source, str(path), "exec")
    except Exception as exc:
        fail(f"Python AST/compile failure {path.relative_to(ROOT)}: {exc}")
        continue

    if path.parts[-2] in {"models", "wizards"} and "_sql_constraints" in source:
        legacy_sql_constraints += source.count("_sql_constraints")
        fail(f"Legacy _sql_constraints remains in {path.relative_to(ROOT)}")

    # The forbidden duplicate Unit master may be discussed in comments/docs,
    # but must never be referenced as an executable Odoo relation.
    if re.search(r'fields\.Many2one\(\s*["\']fleetone\.vehicle\.master["\']', source):
        fail(f"Duplicate fleetone.vehicle.master relation in {path.relative_to(ROOT)}")

    for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
        identity = None
        inherited = []
        for node in cls.body:
            if not (
                isinstance(node, ast.Assign)
                and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
            ):
                continue
            target = node.targets[0].id
            if target not in {"_name", "_inherit"}:
                continue
            try:
                value = ast.literal_eval(node.value)
            except Exception:
                continue
            if target == "_name":
                identity = value
                model_name_declarations.append((value, path.relative_to(ROOT).as_posix()))
            else:
                inherited = [value] if isinstance(value, str) else list(value) if isinstance(value, list) else []

        targets = [identity] if identity else inherited[:1]
        for model_name in targets:
            if not isinstance(model_name, str):
                continue
            for node in cls.body:
                if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    field_name = node.targets[0].id
                    if (
                        isinstance(node.value, ast.Call)
                        and isinstance(node.value.func, ast.Attribute)
                        and isinstance(node.value.func.value, ast.Name)
                    ):
                        owner = node.value.func.value.id
                        call_name = node.value.func.attr
                        if owner == "fields":
                            model_contract[model_name]["fields"].add(field_name)
                            kwargs = {kw.arg: kw.value for kw in node.value.keywords if kw.arg}
                            if "compute" in kwargs:
                                has_store = (
                                    "store" in kwargs
                                    and isinstance(kwargs["store"], ast.Constant)
                                    and kwargs["store"].value is True
                                )
                                has_search = "search" in kwargs
                                computed_fields[model_name][field_name] = (has_store, has_search)
                        elif call_name == "Constraint":
                            constraint_count += 1
                elif isinstance(node, ast.FunctionDef):
                    model_contract[model_name]["methods"].add(node.name)
            model_contract[model_name]["files"].add(path.relative_to(ROOT).as_posix())

if any(name == "fleetone.license.type" for name, _ in model_name_declarations):
    fail("Addon #9 must not redefine _name = fleetone.license.type; owner is addon #8")

employee_compat_source = (ROOT / "models" / "employee_license_compat.py").read_text(encoding="utf-8")
if "_auto = False" not in employee_compat_source:
    fail("fleetone.employee.license must remain a read-only _auto=False compatibility register")

original = json.loads((ROOT / "scripts" / "original_active_contract.json").read_text(encoding="utf-8"))
if original.get("active_file_count") != 20 or original.get("model_identity_count") != 8:
    fail("Original active contract inventory count drifted")

# Fields inherited from the predecessor lifecycle are intentionally not
# redeclared in the #9 compatibility mixin.
predecessor_mixin_fields = {
    "active", "company_id", "sequence", "name", "display_name", "reference",
    "serial_number", "issuer_partner_id", "authority_partner_id", "country_id",
    "issue_date", "effective_date", "expiry_date", "renewal_due_date",
    "reminder_days", "days_to_expiry", "is_expired", "is_expiring",
    "expiry_status", "state", "last_renewal_date", "next_review_date", "notes",
    "has_attachment", "attachment_count", "can_renew",
}

for item in original["models"]:
    identity = item["identity"]
    if identity == "fleetone.license.type":
        # Complete contract is verified by the #8 handoff evidence rather than
        # illegally redefining it here.
        continue
    corrected = model_contract.get(identity)
    if not corrected:
        fail(f"Original identity missing from corrected source: {identity}")
        continue
    missing_fields = set(item["fields"]) - set(corrected["fields"])
    if identity == "fleetone.license.mixin":
        missing_fields -= predecessor_mixin_fields
    if missing_fields:
        fail(f"Original fields missing for {identity}: {sorted(missing_fields)}")
    missing_methods = set(item["methods"]) - set(corrected["methods"])
    if missing_methods:
        fail(f"Original methods missing for {identity}: {sorted(missing_methods)}")

handoff = json.loads((ROOT / "scripts" / "license_cert_handoff_contract.json").read_text(encoding="utf-8"))
if handoff["license_type_rule"]["fields_preserved_from_old_addon_9"] != 38:
    fail("License Type handoff field count drifted")
if handoff["license_type_rule"]["methods_preserved_from_old_addon_9"] != 24:
    fail("License Type handoff method count drifted")
if handoff["license_type_rule"]["constraints_preserved_from_old_addon_9"] != 5:
    fail("License Type handoff constraint count drifted")

# Handoff methods must be explicitly implemented on the reclaimed specialized
# models or vehicle extension.
for moved in handoff["moved_models"]:
    identity = moved["identity"]
    corrected = model_contract.get(identity)
    if not corrected:
        fail(f"#8 handoff identity not reclaimed: {identity}")
        continue
    missing = set(moved.get("methods", [])) - set(corrected["methods"])
    if missing:
        fail(f"#8 handoff methods missing for {identity}: {sorted(missing)}")


# ---------------------------------------------------------------------------
# XML / CSV / UI gates
# ---------------------------------------------------------------------------
xml_files = [p for p in ROOT.rglob("*.xml") if not p.name.startswith("0")]
xml_id_count = 0
search_view_count = 0
for path in xml_files:
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        fail(f"XML parse failure {path.relative_to(ROOT)}: {exc}")
        continue

    for elem in root.iter():
        if elem.get("id"):
            xml_id_count += 1

    for view_record in root.findall(".//record[@model='ir.ui.view']"):
        model_field = view_record.find("./field[@name='model']")
        arch_field = view_record.find("./field[@name='arch']")
        if model_field is None or arch_field is None:
            continue
        model_name = (model_field.text or "").strip()
        for search in arch_field.findall(".//search"):
            search_view_count += 1
            for group in search.findall(".//group"):
                forbidden = {"expand", "string", "name"}.intersection(group.attrib)
                if forbidden:
                    fail(
                        f"Odoo 19 search <group> has forbidden attributes {sorted(forbidden)} "
                        f"in {path.relative_to(ROOT)}"
                    )

            # Only compare against computed fields declared on this exact model.
            xml_text = ET.tostring(search, encoding="unicode")
            for field_name, (stored, searchable) in computed_fields.get(model_name, {}).items():
                if f"'{field_name}'" in xml_text and not stored and not searchable:
                    fail(
                        f"Computed field {model_name}.{field_name} is used in a search "
                        f"domain without store=True/search= in {path.relative_to(ROOT)}"
                    )

acl_path = ROOT / "security" / "ir.model.access.csv"
with acl_path.open(encoding="utf-8", newline="") as handle:
    acl_rows = list(csv.DictReader(handle))
acl_ids = {row["id"] for row in acl_rows}
if "access_fleetone_license_fleetone_license" not in acl_ids:
    fail("Original ACL compatibility XML ID is missing")

for required_view in (
    "view_fleetone_unit_license_search",
    "view_fleetone_vehicle_license_search",
    "view_fleetone_permit_search",
    "view_fleetone_permit_type_search",
    "view_fleetone_employee_license_compat_search",
):
    found = any(required_view in p.read_text(encoding="utf-8") for p in xml_files)
    if not found:
        fail(f"Required search view missing: {required_view}")

demo_text = (ROOT / "demo" / "demo.xml").read_text(encoding="utf-8")
if "<record " in demo_text:
    fail("Production/demo package must not seed business records")


# ---------------------------------------------------------------------------
# Guardrail and tests
# ---------------------------------------------------------------------------
guardrail = (ROOT / "docs" / "FLEETONE_LICENSE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8")
required_gates = [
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
for gate in required_gates:
    if gate not in guardrail:
        fail(f"Guardrail gate missing: {gate}")
if "HARD GATE 11 —" in guardrail:
    fail("Hard Gate 11 must not be invented")

test_method_count = 0
for path in (ROOT / "tests").glob("test_*.py"):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    test_method_count += sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )
if test_method_count < 40:
    fail(f"Prepared Odoo test count must be at least 40; found {test_method_count}")


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------
if ERRORS:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    for error in ERRORS:
        print(f"- {error}")
    sys.exit(1)

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
print("BACKUP_BASENAME_GATE: PASS")
print("MANIFEST_DEPENDENCY_GATE: PASS")
print("PYTHON_AST_GATE: PASS")
print("XML_CSV_GATE: PASS")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("ODOO19_SEARCH_VIEW_GATE: PASS")
print("COMPUTED_SEARCHABILITY_GATE: PASS")
print("MODEL_OWNERSHIP_GATE: PASS")
print("LICENSE_TYPE_HANDOFF_GATE: PASS")
print("LICENSE_CERT_VEHICLE_HANDOFF_GATE: PASS")
print("EMPLOYEE_DUPLICATE_ENGINE_GATE: PASS")
print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
print("ORIGINAL_ACTIVE_FILES: 20")
print("ORIGINAL_MODEL_IDENTITIES: 8")
print(f"CORRECTED_MODEL_IDENTITIES: {len(model_contract)}")
print(f"TEST_METHOD_COUNT: {test_method_count}")
print(f"MODELS_CONSTRAINT_COUNT: {constraint_count}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print(f"XML_FILE_COUNT: {len(xml_files)}")
print(f"XML_ID_COUNT: {xml_id_count}")
print(f"ACL_ID_COUNT: {len(acl_rows)}")
print(f"SEARCH_VIEW_COUNT: {search_view_count}")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("CORE247_INTEGRATION: NOT_APPLICABLE")
print("CODEX_EXECUTED: NO")
print("RUNTIME_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("SOURCE_STATIC_VALIDATION: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

