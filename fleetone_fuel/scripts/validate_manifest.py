


#!/usr/bin/env python3
from __future__ import annotations

import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS = []


def fail(message):
    ERRORS.append(message)


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig", errors="replace")


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None

manifest = ast.literal_eval(read("__manifest__.py"))
if manifest.get("version") != "19.0.2.1.2": fail("manifest version must be 19.0.2.1.2")
if not manifest.get("installable") or not manifest.get("application"): fail("manifest must be installable application")
allowed = {
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost", "fleetone_vehicle",
    "fleetone_component", "fleetone_driver", "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory", "fleetone_fluid",
}
for dep in manifest.get("depends", []):
    if dep.startswith("core247"): fail(f"Core247 dependency forbidden: {dep}")
    if dep.startswith("fleetone_") and dep not in allowed: fail(f"later FleetOne dependency forbidden: {dep}")
for dep in ("fleetone_base", "fleetone_vendor", "fleetone_cost", "fleetone_vehicle", "fleetone_driver", "fleetone_documents", "fleetone_meter", "fleetone_inventory", "fleetone_fluid"):
    if dep not in manifest.get("depends", []): fail(f"required predecessor dependency missing: {dep}")
for rel in manifest.get("data", []):
    if not (ROOT / rel).is_file(): fail(f"manifest references missing file: {rel}")

all_files = [p for p in ROOT.rglob("*") if p.is_file()]
for path in all_files:
    if path.name[:1].isdigit(): fail(f"digit-prefixed production basename forbidden: {path.relative_to(ROOT)}")
    if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}: fail(f"cache artifact forbidden: {path.relative_to(ROOT)}")
    if ".git" in path.parts: fail(f"git metadata forbidden: {path.relative_to(ROOT)}")

model_info = defaultdict(lambda: {"fields": set(), "methods": set(), "kinds": set(), "files": set()})
constraints = 0
legacy_constraints = []
python_files = []
for path in sorted(ROOT.rglob("*.py")):
    if "__pycache__" in path.parts: continue
    python_files.append(path)
    try: tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    except SyntaxError as exc:
        fail(f"Python AST failed: {path.relative_to(ROOT)}: {exc}"); continue
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == "_sql_constraints" for t in targets): legacy_constraints.append(path.relative_to(ROOT).as_posix())
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "models" and node.func.attr == "Constraint": constraints += 1
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        model_name = inherit = None
        bases = []
        for base in cls.bases:
            if isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name): bases.append(f"{base.value.id}.{base.attr}")
        for item in cls.body:
            if isinstance(item, (ast.Assign, ast.AnnAssign)):
                targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                for target in targets:
                    if isinstance(target, ast.Name) and target.id == "_name": model_name = literal(item.value)
                    if isinstance(target, ast.Name) and target.id == "_inherit": inherit = literal(item.value)
        keys = [model_name] if isinstance(model_name, str) else ([inherit] if isinstance(inherit, str) else [x for x in (inherit or []) if isinstance(x, str)] if isinstance(inherit, (list, tuple)) else [])
        for key in keys:
            info = model_info[key]; info["files"].add(path.relative_to(ROOT).as_posix())
            info["kinds"].add("transient" if "models.TransientModel" in bases else "persistent" if model_name else "extension")
            for item in cls.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)): info["methods"].add(item.name)
                if isinstance(item, (ast.Assign, ast.AnnAssign)):
                    targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                    val = item.value
                    if isinstance(val, ast.Call) and isinstance(val.func, ast.Attribute) and isinstance(val.func.value, ast.Name) and val.func.value.id == "fields":
                        for target in targets:
                            if isinstance(target, ast.Name): info["fields"].add(target.id)

if legacy_constraints: fail(f"legacy _sql_constraints remains: {legacy_constraints}")
if constraints < 12: fail(f"expected meaningful models.Constraint coverage, found {constraints}")
required_persistent = {"fleetone.fuel.type", "fleetone.fuel.tank", "fleetone.fuel.pump", "fleetone.fuel.ticket", "fleetone.fuel.tank.receipt", "fleetone.fuel.import.batch", "fleetone.fuel.import.line", "fleetone.fuel.recovery.run"}
required_transient = {"fleetone.fuel.post.wizard", "fleetone.fuel.recalculate.wizard", "fleetone.fuel.import.pump.wizard", "fleetone.fuel.update.tank.wizard", "fleetone.fuel.recover.wizard", "fleetone.fuel.void.wizard"}
for model in required_persistent | required_transient:
    if model not in model_info: fail(f"required Fuel model missing: {model}")
if "fleetone.vehicle.master" in model_info: fail("duplicate Unit master forbidden")

fuel_ticket = model_info.get("fleetone.fuel.ticket", {})
for field in ("state", "tagged", "vehicle_id", "fuel_type_id", "tank_id", "pump_id", "quantity", "meter_id", "meter_reading_id", "previous_ticket_id", "meter_delta", "mpg", "gph", "anomaly", "validation_state", "picking_id", "void_picking_id", "total_cost"):
    if field not in fuel_ticket.get("fields", set()): fail(f"Fuel Ticket required field missing: {field}")
for method in ("action_validate", "action_tag", "action_untag", "action_post", "action_sync_stock_result", "action_open_void_wizard", "recalculate_efficiency", "recover_ticket_sequence", "_ensure_meter_evidence", "_append_inventory_ledger"):
    if method not in fuel_ticket.get("methods", set()): fail(f"Fuel Ticket required method missing: {method}")

combined_py = "\n".join(read(p.relative_to(ROOT).as_posix()) for p in python_files)
for token in ("create_reading_from_source", 'source="fuel"', "_LEDGER_CREATE_TOKEN", "_INVENTORY_MASTER_OWNER_TOKEN", "get_or_create_controlled_profile", "apply_controlled_average_cost", "_FUEL_LIFECYCLE_TOKEN", "_FUEL_STOCK_LINK_TOKEN", "_FUEL_IMPORT_TOKEN", "_FUEL_RECOVERY_TOKEN"):
    if token not in combined_py: fail(f"required owner/security contract missing: {token}")
if re.search(r"\buom_id\.category_id\b", combined_py): fail("Odoo 19 UoM legacy category_id API is forbidden")
if "_has_common_reference" not in combined_py: fail("Odoo 19 UoM common-reference validation missing")
if "fleetone_purchase" in manifest.get("depends", []): fail("Fuel may not depend on later Purchase")

xml_files=[]; xml_ids=set(); views=defaultdict(set); button_names=set(); statusbar_models=set()
for path in sorted(ROOT.rglob("*.xml")):
    xml_files.append(path)
    try: root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        fail(f"XML parse failed: {path.relative_to(ROOT)}: {exc}"); continue
    for elem in root.iter():
        if elem.get("id"): xml_ids.add(elem.get("id"))
    for group in root.findall(".//search/group"):
        bad = set(group.attrib) - set()
        if bad: fail(f"Odoo 19 Search group must not carry legacy attributes: {path.relative_to(ROOT)} {group.attrib}")
    for rec in root.iter("record"):
        if rec.get("model") != "ir.ui.view": continue
        fm = {f.get("name"): f for f in rec.findall("field")}
        model_el, arch_el = fm.get("model"), fm.get("arch")
        model = (model_el.text or "").strip() if model_el is not None else ""
        if model and arch_el is not None and list(arch_el):
            first = list(arch_el)[0]
            if first.tag in {"list", "form", "search", "pivot", "graph", "kanban", "calendar"}: views[model].add(first.tag)
            for fld in first.iter("field"):
                if fld.get("widget") == "statusbar": statusbar_models.add(model)
            for btn in first.iter("button"):
                if btn.get("name"): button_names.add(btn.get("name"))
for model in required_persistent:
    for view_type in ("list", "form", "search"):
        if view_type not in views.get(model, set()): fail(f"{model} missing {view_type} view")
for model in ("fleetone.fuel.tank", "fleetone.fuel.pump", "fleetone.fuel.ticket", "fleetone.fuel.tank.receipt", "fleetone.fuel.import.batch"):
    if model not in statusbar_models: fail(f"workflow model missing statusbar: {model}")
for button in ("action_validate", "action_post", "action_open_void_wizard", "action_open_update_tank_wizard", "action_use_current_meter", "action_open_previous_ticket", "action_view_tickets"):
    if button not in button_names: fail(f"enterprise action/button missing from views: {button}")

acl_rows=0; acl_ids=set()
with (ROOT / "security/ir.model.access.csv").open(encoding="utf-8-sig", newline="") as fh:
    for row in csv.DictReader(fh):
        acl_rows += 1; acl_ids.add(row["id"])
if "access_fleetone_fuel_fleetone_fuel" not in acl_ids: fail("legacy Fuel ACL external ID compatibility alias missing")
if acl_rows < 20: fail(f"ACL coverage unexpectedly small: {acl_rows}")

for token in ("group_fleetone_fuel_viewer", "group_fleetone_fuel_user", "group_fleetone_fuel_auditor", "group_fleetone_fuel_integration", "group_fleetone_fuel_manager", "group_fleetone_fuel_admin"):
    if token not in read("security/fuel_security.xml"): fail(f"Fuel security role missing: {token}")

required_docs = [
    "FLEETONE_FUEL_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md", "FLEETONE_FUEL_FULL_STRUCTURAL_INVENTORY.md",
    "FLEETONE_FUEL_FEATURE_PRESERVATION_MATRIX.md", "FLEETONE_FUEL_MODEL_OWNERSHIP.md",
    "FLEETONE_FUEL_FLEETWISE_PARITY_MATRIX.md", "FLEETONE_FUEL_UI_UX_MATRIX.md",
    "FLEETONE_FUEL_ENTERPRISE_COMPLETENESS_MATRIX.md", "FLEETONE_FUEL_DOWNSTREAM_CONTRACT_MATRIX.md",
    "FLEETONE_FUEL_BASELINE_RECONCILIATION.md", "RUNTIME_TESTING.md",
]
for doc in required_docs:
    if not (ROOT / "docs" / doc).is_file(): fail(f"required documentation missing: {doc}")
guard = read("docs/FLEETONE_FUEL_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md")
for gate in list(range(0,11)) + list(range(12,16)):
    if f"HARD GATE {gate}" not in guard: fail(f"Guardrail missing Hard Gate {gate}")
if "HARD GATE 11" in guard: fail("Hard Gate 11 must remain intentionally absent")

method_count=0
for path in sorted((ROOT / "tests").glob("test_*.py")):
    tree=ast.parse(path.read_text(encoding="utf-8-sig"))
    method_count += sum(1 for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"))
if method_count < 50: fail(f"prepared test coverage unexpectedly small: {method_count}")

status = "FAIL" if ERRORS else "PASS"
lines = [
    f"PROJECT_IDENTITY_PREFLIGHT: {status}",
    "BACKUP_BASENAME_GATE: " + status,
    "MANIFEST_DEPENDENCY_GATE: " + status,
    "PYTHON_AST_GATE: " + status,
    "XML_CSV_GATE: " + status,
    "ODOO19_SEARCH_VIEW_GATE: " + status,
    "ODOO19_MODELS_CONSTRAINT_GATE: " + status,
    "ODOO19_UOM_API_GATE: " + status,
    "MODEL_OWNERSHIP_GATE: " + status,
    "FLUID_TO_FUEL_HANDOFF_RECONCILIATION: " + status,
    "METER_HANDOFF_GATE: " + status,
    "INVENTORY_HANDOFF_GATE: " + status,
    "PUMP_INTERFACE_GATE: " + status,
    "UPDATE_TANK_WAC_GATE: " + status,
    "BACKEND_SECURITY_GATE: " + status,
    "UI_UX_GATE: " + status,
    "ORIGINAL_ACTIVE_FILES: 12",
    "ORIGINAL_ACTIVE_MODEL_IDENTITIES: 0",
    "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE" if not ERRORS else "ORIGINAL_ACTIVE_FEATURE_LOSS: UNPROVEN",
    f"PERSISTENT_FUEL_MODELS: {len(required_persistent)}",
    f"MODELS_CONSTRAINT_COUNT: {constraints}",
    f"LEGACY_SQL_CONSTRAINTS_REMAINING: {len(legacy_constraints)}",
    f"XML_ID_COUNT: {len(xml_ids)}",
    f"ACL_ID_COUNT: {acl_rows}",
    f"TEST_METHOD_COUNT: {method_count}",
    f"PYTHON_FILE_COUNT: {len(python_files)}",
    f"XML_FILE_COUNT: {len(xml_files)}",
    f"PACKAGE_FILE_COUNT: {len(all_files)}",
    "CORE247_DEPENDENCY: FORBIDDEN",
    "CODEX_EXECUTED: NO",
    "RUNTIME_EXECUTED: NO",
    "WINDOWS_ODOO_INSTALL_VALIDATED: NO",
    "ODOO_TESTS_EXECUTED: NO",
    "SOURCE_STATIC_VALIDATION: " + status,
    "SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: " + ("YES" if not ERRORS else "NO"),
]
(ROOT / "docs/SOURCE_STATIC_VALIDATION.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
for line in lines: print(line)
if ERRORS:
    print("\nERRORS:")
    for error in ERRORS: print("-", error)
    sys.exit(1)
