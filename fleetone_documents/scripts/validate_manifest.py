#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic source/static validation for FleetOne Documents #10."""

from __future__ import annotations

import ast
import csv
import io
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = json.loads((ROOT / "scripts/original_active_contract.json").read_text(encoding="utf-8"))
DRIVER_HANDOFF = json.loads((ROOT / "scripts/driver_document_handoff_from_addon_7.json").read_text(encoding="utf-8"))
PREDECESSORS = json.loads((ROOT / "scripts/predecessor_contract_snapshot.json").read_text(encoding="utf-8"))


def fail(message: str) -> None:
    print(f"VALIDATION_ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def active_files():
    return [
        path for path in ROOT.rglob("*")
        if path.is_file()
        and not path.name[:1].isdigit()
        and "__pycache__" not in path.parts
    ]


def python_inventory():
    models = {}
    classes = 0
    constraint_count = 0
    for path in active_files():
        if path.suffix != ".py":
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")

        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            classes += 1
            model_name = None
            inherit = None
            fields = set()
            methods = set()
            for item in node.body:
                if isinstance(item, ast.Assign):
                    for target in item.targets:
                        if not isinstance(target, ast.Name):
                            continue
                        if target.id in {"_name", "_inherit"}:
                            try:
                                value = ast.literal_eval(item.value)
                            except Exception:
                                value = None
                            if target.id == "_name":
                                model_name = value
                            else:
                                inherit = value
                        if isinstance(item.value, ast.Call):
                            func = item.value.func
                            if (
                                isinstance(func, ast.Attribute)
                                and isinstance(func.value, ast.Name)
                                and func.value.id == "fields"
                            ):
                                fields.add(target.id)
                            if (
                                isinstance(func, ast.Attribute)
                                and isinstance(func.value, ast.Name)
                                and func.value.id == "models"
                                and func.attr == "Constraint"
                            ):
                                constraint_count += 1
                elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods.add(item.name)

            identity = model_name if isinstance(model_name, str) else (
                inherit if isinstance(inherit, str) else None
            )
            if identity:
                info = models.setdefault(identity, {"fields": set(), "methods": set(), "files": set()})
                info["fields"].update(fields)
                info["methods"].update(methods)
                info["files"].add(path.relative_to(ROOT).as_posix())
    return models, classes, constraint_count


def xml_inventory():
    xml_ids = set()
    xml_count = 0
    for path in active_files():
        if path.suffix != ".xml":
            continue
        try:
            tree = ET.parse(path)
        except Exception as exc:
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
        xml_count += 1
        for element in tree.iter():
            if element.get("id"):
                xml_ids.add(element.get("id"))
    return xml_ids, xml_count


def csv_acl_inventory():
    ids = set()
    path = ROOT / "security/ir.model.access.csv"
    content = path.read_text(encoding="utf-8-sig").lstrip("\r\n")
    rows = list(csv.DictReader(io.StringIO(content)))
    for row in rows:
        if row.get("id"):
            ids.add(row["id"])
    return ids, rows


def parse_manifest():
    manifest_path = ROOT / "__manifest__.py"
    try:
        value = ast.literal_eval(ast.parse(manifest_path.read_text(encoding="utf-8-sig")).body[0].value)
    except Exception:
        # Manifest is an expression statement containing a dict; fall back to
        # evaluating only the AST literal safely.
        tree = ast.parse(manifest_path.read_text(encoding="utf-8-sig"))
        expr = next((node for node in tree.body if isinstance(node, ast.Expr)), None)
        if not expr:
            fail("Manifest dictionary could not be parsed.")
        value = ast.literal_eval(expr.value)
    if not isinstance(value, dict):
        fail("Manifest is not a dict.")
    return value


def compare_contract(expected_models, candidate_models, label):
    missing_models = []
    missing_fields = []
    missing_methods = []
    for model, expected in expected_models.items():
        if model not in candidate_models:
            missing_models.append(model)
            continue
        candidate = candidate_models[model]
        for field_name in expected.get("fields", []):
            if field_name not in candidate["fields"]:
                missing_fields.append(f"{model}.{field_name}")
        for method_name in expected.get("methods", []):
            if method_name not in candidate["methods"]:
                missing_methods.append(f"{model}.{method_name}")
    if missing_models or missing_fields or missing_methods:
        fail(
            f"{label} contract loss. missing_models={missing_models}; "
            f"missing_fields={missing_fields}; missing_methods={missing_methods}"
        )


files = active_files()

# Packaging / backup hygiene.
bad_names = [
    path.relative_to(ROOT).as_posix()
    for path in ROOT.rglob("*")
    if path.is_file() and path.name[:1].isdigit()
]
if bad_names:
    fail(f"Digit-prefixed backup/history files are present: {bad_names}")
bad_artifacts = [
    path.relative_to(ROOT).as_posix()
    for path in ROOT.rglob("*")
    if path.is_file() and (
        path.suffix.lower() in {".pyc", ".pyo", ".ssh"}
        or "__pycache__" in path.parts
    )
]
if bad_artifacts:
    fail(f"Non-production artifacts are present: {bad_artifacts}")

manifest = parse_manifest()
if manifest.get("version") != "19.0.2.0.0":
    fail("Manifest version must be 19.0.2.0.0.")
if not manifest.get("installable"):
    fail("Manifest must be installable.")
if manifest.get("auto_install"):
    fail("fleetone_documents must not auto-install.")

expected_predecessors = [
    "fleetone_base",
    "fleetone_security",
    "fleetone_vendor",
    "fleetone_cost",
    "fleetone_vehicle",
    "fleetone_component",
    "fleetone_driver",
    "fleetone_license_cert",
    "fleetone_license",
]
depends = manifest.get("depends", [])
for module in expected_predecessors:
    if module not in depends:
        fail(f"Missing required predecessor dependency: {module}")
for module in depends:
    if module.startswith("core247"):
        fail(f"Core247 dependency is forbidden: {module}")
later_fleetone = {
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory", "fleetone_fluid",
    "fleetone_fuel", "fleetone_transfer", "fleetone_supplies", "fleetone_purchase",
    "fleetone_tire", "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}
illegal = sorted(set(depends) & later_fleetone)
if illegal:
    fail(f"Illegal reverse/later FleetOne dependencies: {illegal}")

for relative in manifest.get("data", []) + manifest.get("demo", []):
    if not (ROOT / relative).is_file():
        fail(f"Manifest file missing: {relative}")

models, class_count, constraint_count = python_inventory()
xml_ids, xml_count = xml_inventory()
acl_ids, acl_rows = csv_acl_inventory()

# Odoo 19 constraint gate.
legacy_occurrences = []
for path in files:
    if path.suffix == ".py" and "models" in path.parts:
        text = path.read_text(encoding="utf-8-sig")
        legacy_token = "_" + "sql_constraints"
        if legacy_token in text:
            legacy_occurrences.append(path.relative_to(ROOT).as_posix())
if legacy_occurrences:
    fail(f"Legacy _sql_constraints remains: {legacy_occurrences}")
if constraint_count < ORIGINAL["models_constraint_count"]:
    fail(
        f"models.Constraint count regressed: {constraint_count} < "
        f"{ORIGINAL['models_constraint_count']}"
    )

# Original active source contract.
compare_contract(ORIGINAL["models"], models, "ORIGINAL_ACTIVE")
for required_acl in ORIGINAL["acl_ids"]:
    if required_acl not in acl_ids:
        fail(f"Original ACL XML ID not preserved: {required_acl}")

# Driver #7 explicit handoff contract.
compare_contract(DRIVER_HANDOFF["models"], models, "DRIVER_HANDOFF")

# Canonical ownership / no duplicate engines.
if "fleetone.vehicle.picture" in models:
    fail("fleetone.vehicle.picture must remain owned by fleetone_vehicle.")
for expected_model in (
    "fleetone.document",
    "fleetone.document.line",
    "fleetone.document.type",
    "fleetone.document.tag",
    "fleetone.driver.document",
    "fleetone.driver.document.type",
):
    if expected_model not in models:
        fail(f"Required Documents model missing: {expected_model}")

required_document_fields = {
    "driver_profile_id", "component_id",
    "driver_license_id", "driver_certification_id", "driver_medical_id", "driver_training_id",
    "unit_license_id", "vehicle_license_id", "permit_id",
    "target_kind", "target_display_name",
}
missing = sorted(required_document_fields - models["fleetone.document"]["fields"])
if missing:
    fail(f"Predecessor integration fields missing on fleetone.document: {missing}")

# Security hard gate.
for row in acl_rows:
    if row.get("group_id:id") == "base.group_user" and any(
        row.get(key) == "1"
        for key in ("perm_write", "perm_create", "perm_unlink")
    ):
        fail(f"Generic internal-user write/create/delete ACL is forbidden: {row.get('id')}")
security_text = "\n".join(
    (ROOT / path).read_text(encoding="utf-8-sig")
    for path in (
        "security/fleetone_documents_security.xml",
        "security/record_rules.xml",
        "security/ir.model.access.csv",
    )
)
for token in (
    "group_document_user",
    "group_document_officer",
    "group_document_auditor",
    "group_document_manager",
    "rule_document_company",
    "rule_document_user_confidentiality",
):
    if token not in security_text:
        fail(f"Security contract missing: {token}")

enterprise_text = (ROOT / "models/document_enterprise.py").read_text(encoding="utf-8")
for token in (
    "_DOCUMENT_LIFECYCLE_TOKEN",
    "_fleetone_require_document_officer",
    "_fleetone_require_document_manager",
    "_fleetone_check_confidential_access",
    "action_open_reassign_wizard",
):
    if token not in enterprise_text:
        fail(f"Backend security/workflow token missing: {token}")

# UI completeness.
all_xml_text = "\n".join(
    path.read_text(encoding="utf-8-sig")
    for path in files if path.suffix == ".xml"
)
required_view_ids = (
    "view_fleetone_document_form",
    "view_fleetone_document_list",
    "view_fleetone_document_search",
    "view_fleetone_document_line_form",
    "view_fleetone_document_line_list",
    "view_fleetone_document_line_search",
    "view_fleetone_document_type_form",
    "view_fleetone_document_type_list",
    "view_fleetone_document_type_search",
    "view_fleetone_document_tag_form",
    "view_fleetone_document_tag_list",
    "view_fleetone_document_tag_search",
    "view_fleetone_driver_document_compat_form",
    "view_fleetone_driver_document_compat_list",
    "view_fleetone_driver_document_compat_search",
    "view_fleetone_driver_document_type_compat_form",
    "view_fleetone_driver_document_type_compat_list",
    "view_fleetone_driver_document_type_compat_search",
)
for view_id in required_view_ids:
    if view_id not in xml_ids:
        fail(f"Required UI XML ID missing: {view_id}")
for token in (
    'widget="statusbar"',
    "action_open_upload_wizard",
    "action_open_link_existing_wizard",
    "action_open_reassign_wizard",
    "action_set_as_current",
    'name="button_box"',
):
    if token not in all_xml_text:
        fail(f"Enterprise UI token missing: {token}")
if "<tree" in all_xml_text:
    fail("Legacy <tree> view syntax found; Odoo 19 package must use <list>.")

# Exact predecessor view references used by #10 must exist in the captured finished source.
external_refs = re.findall(r'ref="([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)"', all_xml_text)
missing_refs = []
for module, xid in external_refs:
    if module in PREDECESSORS["xml_ids"] and xid not in set(PREDECESSORS["xml_ids"][module]):
        # Automatic model ids are not ordinary source XML IDs.
        if not xid.startswith("model_"):
            missing_refs.append(f"{module}.{xid}")
if missing_refs:
    fail(f"Referenced predecessor XML IDs not present in snapshot: {sorted(set(missing_refs))}")

# Documentation hard gate.
required_docs = (
    "docs/FLEETONE_DOCUMENTS_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_DOCUMENTS_MASTER_MODEL_REGISTRY.md",
    "docs/FLEETONE_DOCUMENTS_ORIGINAL_CONTRACT_INVENTORY.md",
    "docs/FLEETONE_DOCUMENTS_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_DOCUMENTS_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_DOCUMENTS_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_DOCUMENTS_UI_UX_MATRIX.md",
    "docs/FLEETONE_DOCUMENTS_DRIVER_HANDOFF_MATRIX.md",
    "docs/FLEETONE_DOCUMENTS_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_DOCUMENTS_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/RUNTIME_TESTING.md",
)
for relative in required_docs:
    if not (ROOT / relative).is_file():
        fail(f"Required guardrail/evidence doc missing: {relative}")
guardrail = (ROOT / required_docs[0]).read_text(encoding="utf-8")
required_gate_labels = (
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
)
for label in required_gate_labels:
    if label not in guardrail:
        fail(f"Guardrail label missing: {label}")
if "HARD GATE 11 —" in guardrail:
    fail("Hard Gate 11 must remain intentionally absent.")

# Test-source coverage.
test_methods = 0
for path in (ROOT / "tests").glob("test_*.py"):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    test_methods += sum(
        1 for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )
if test_methods < 40:
    fail(f"Expected at least 40 prepared Odoo test methods, found {test_methods}.")

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
print("BACKUP_BASENAME_GATE: PASS")
print("MANIFEST_DEPENDENCY_GATE: PASS")
print("PYTHON_AST_GATE: PASS")
print("XML_PARSE_GATE: PASS")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("SECURITY_BACKEND_GATE: PASS")
print("UI_UX_GATE: PASS")
print("DRIVER_HANDOFF_RECONCILIATION: PASS")
print("PREDECESSOR_INTEGRATION_GATE: PASS")
print("UNIT_PICTURE_OWNERSHIP_GATE: PASS")
print(f"ORIGINAL_ACTIVE_FILES: {ORIGINAL['active_file_count']}")
print(f"ORIGINAL_MODEL_IDENTITIES: {len(ORIGINAL['models'])}")
print("ORIGINAL_KEPT_FIELDS_MISSING: 0")
print("ORIGINAL_KEPT_METHODS_MISSING: 0")
print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
print(f"MODELS_CONSTRAINT_COUNT: {constraint_count}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print(f"PYTHON_CLASS_COUNT: {class_count}")
print(f"XML_FILE_COUNT: {xml_count}")
print(f"XML_ID_COUNT: {len(xml_ids)}")
print(f"ACL_ID_COUNT: {len(acl_ids)}")
print(f"TEST_METHOD_COUNT: {test_methods}")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("CODEX_EXECUTED: NO")
print("RUNTIME_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("ODOO_TESTS_EXECUTED: NO")
print("SOURCE_STATIC_VALIDATION: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

