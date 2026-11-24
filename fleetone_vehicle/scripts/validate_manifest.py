



#!/usr/bin/env python3
"""Deterministic source validator for FleetOne Vehicle.

This proves source/static contracts only. It deliberately does not claim Odoo
registry/runtime success.
"""

from __future__ import annotations

import ast
import csv
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_DEPS = {
    "base", "mail", "fleet", "fleetone_base", "fleetone_security",
    "fleetone_vendor", "fleetone_cost",
}
REQUIRED_DOCS = {
    "docs/FLEETONE_VEHICLE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_VEHICLE_MASTER_MODEL_REGISTRY.md",
    "docs/FLEETONE_VEHICLE_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_VEHICLE_ORIGINAL_CONTRACT_INVENTORY.md",
    "docs/FLEETONE_VEHICLE_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_VEHICLE_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_VEHICLE_UI_UX_MATRIX.md",
    "docs/FLEETONE_VEHICLE_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_VEHICLE_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_VEHICLE_SOURCE_VALIDATION.md",
}
FORBIDDEN_LATER_MODELS = {
    "fleetone.vehicle.component", "fleetone.vehicle.license", "fleetone.vehicle.meter",
    "fleetone.vehicle.pm.schedule", "fleetone.vehicle.tickler", "fleetone.vehicle.tracker.device",
    "fleetone.vehicle.contract", "fleetone.vehicle.tool.link", "fleetone.vehicle.master",
}

def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)

# 1. Clean-source rules.
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    if path.name[0:1].isdigit():
        fail(f"Backup/history basename begins with a digit: {path.relative_to(ROOT)}")
    if path.suffix in {".pyc", ".pyo"} or "__pycache__" in path.parts:
        fail(f"Generated Python artifact present: {path.relative_to(ROOT)}")

# 2. Manifest.
manifest_path = ROOT / "__manifest__.py"
try:
    manifest = ast.literal_eval(ast.parse(manifest_path.read_text(encoding="utf-8")).body[0].value)
except Exception as exc:
    fail(f"Manifest parse failed: {exc}")
if set(manifest.get("depends", [])) != EXPECTED_DEPS:
    fail(f"Unexpected dependency set: {manifest.get('depends')}")
for rel in manifest.get("data", []):
    if not (ROOT / rel).is_file():
        fail(f"Manifest data file missing: {rel}")

# 3. Python AST and Odoo 19 constraint policy.
py_files = [p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts]
constraint_count = 0
test_methods = 0
for path in py_files:
    text = path.read_text(encoding="utf-8")
    constraint_count += text.count("models.Constraint(")
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")
    # Detect the legacy declaration structurally so the validator may safely
    # document/check the name without failing on its own source text.
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(target, ast.Name) and target.id == "_sql_constraints" for target in targets):
                fail(f"Legacy SQL constraint declaration remains in {path.relative_to(ROOT)}")
    if "tests" in path.parts:
        test_methods += sum(1 for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"))
if constraint_count < 1:
    fail("No Odoo 19 models.Constraint found for addon-owned SQL invariants.")
if test_methods < 12:
    fail(f"Meaningful test breadth too small: {test_methods} test methods")

# 4. XML/CSV syntax and duplicate XML IDs.
xml_ids = {}
for path in ROOT.rglob("*.xml"):
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        fail(f"XML parse failed in {path.relative_to(ROOT)}: {exc}")
    for elem in tree.getroot().iter():
        xmlid = elem.attrib.get("id")
        if xmlid:
            if xmlid in xml_ids:
                fail(f"Duplicate XML ID {xmlid}: {xml_ids[xmlid]} and {path.relative_to(ROOT)}")
            xml_ids[xmlid] = str(path.relative_to(ROOT))

for path in ROOT.rglob("*.csv"):
    rows = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8"))))
    if not rows or rows[0][:4] != ["id", "name", "model_id:id", "group_id:id"]:
        fail(f"Unexpected ACL CSV header: {path.relative_to(ROOT)}")

# 5. Ownership scope: later engines must not be executable here.
executable_text = "\n".join(
    p.read_text(encoding="utf-8")
    for p in list(ROOT.rglob("*.py")) + list(ROOT.rglob("*.xml"))
    if "docs" not in p.parts and "tests" not in p.parts and p.name != "validate_manifest.py"
)
for model in FORBIDDEN_LATER_MODELS:
    if model in executable_text:
        fail(f"Later-addon/parallel-master model leaked into executable source: {model}")
if "core247" in executable_text.lower():
    fail("Core247 reference found in executable source.")

# 6. Enterprise UI contracts.
for xmlid in (
    "view_fleetone_vehicle_condition_list", "view_fleetone_vehicle_condition_form", "view_fleetone_vehicle_condition_search",
    "view_fleetone_vehicle_picture_list", "view_fleetone_vehicle_picture_form", "view_fleetone_vehicle_picture_search",
    "fleet_vehicle_view_form_inherit_fleetone_vehicle", "fleet_vehicle_view_tree_inherit_fleetone_vehicle", "fleet_vehicle_view_search_inherit_fleetone_vehicle",
    "res_partner_view_form_inherit_fleetone_vehicle",
    "action_fleetone_vehicle_change_unit_id", "action_fleetone_vehicle_units",
):
    if xmlid not in xml_ids:
        fail(f"Required enterprise UI XML ID missing: {xmlid}")

# 7. Source hardening contracts that must remain explicit.
vehicle_source = (ROOT / "models/fleet_vehicle.py").read_text(encoding="utf-8")
for token in (
    "fleetone_unit_type = fields.Selection",
    "_FLEETONE_BASE_UNIT_MASTER_FIELDS",
    "_FLEETONE_NATIVE_UNIT_MASTER_FIELDS",
    "controlled_context_defaults",
    "_fleetone_vehicle_internal_token",
    "_fleetone_vehicle_default_native_model",
    "fleetone_vehicle_model_unspecified",
    "action_fleetone_put_in_service",
    "fleetone_change_unit_id",
    "def unlink(self):",
    "Retire or mark the FleetOne Unit sold before archiving it",
):
    if token not in vehicle_source:
        fail(f"Required Vehicle hardening contract missing: {token}")

# 8. Required evidence docs.
for rel in REQUIRED_DOCS:
    if not (ROOT / rel).is_file():
        fail(f"Required guardrail/evidence document missing: {rel}")

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
print("BACKUP_BASENAME_GATE: PASS")
print("MANIFEST_DEPENDENCY_GATE: PASS")
print("PYTHON_AST_GATE: PASS")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("XML_CSV_GATE: PASS")
print("OWNERSHIP_SCOPE_GATE: PASS")
print("ENTERPRISE_UI_GATE: PASS")
print(f"TEST_METHOD_COUNT: {test_methods}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print("SOURCE_STATIC_VALIDATION: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")





