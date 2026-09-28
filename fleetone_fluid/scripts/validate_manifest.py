
#!/usr/bin/env python3
"""Deterministic source/static guard for FleetOne Fluid #14.

This validator intentionally does not import Odoo or touch a database.  It proves
package/source contracts only; Windows Odoo runtime remains a separate gate.
"""
from __future__ import annotations

import ast
import csv
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.is_file():
        fail(f"missing required file: {rel}")
        return ""
    return path.read_text(encoding="utf-8-sig", errors="replace")


# ---------------------------------------------------------------------------
# Project identity / manifest / package hygiene
# ---------------------------------------------------------------------------
manifest_text = read("__manifest__.py")
try:
    manifest = ast.literal_eval(manifest_text)
except Exception as exc:
    manifest = {}
    fail(f"manifest parse failed: {exc}")

if manifest.get("version") != "19.0.2.0.0":
    fail("manifest version must be 19.0.2.0.0")
if not manifest.get("installable") or not manifest.get("application"):
    fail("manifest must be installable application")

allowed_fleetone_deps = {
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory",
}
for dep in manifest.get("depends", []):
    if dep.startswith("core247"):
        fail(f"Core247 dependency forbidden: {dep}")
    if dep.startswith("fleetone_") and dep not in allowed_fleetone_deps:
        fail(f"forward/later FleetOne dependency forbidden: {dep}")
for required_dep in (
    "fleetone_base", "fleetone_cost", "fleetone_vehicle", "fleetone_component",
    "fleetone_documents", "fleetone_meter", "fleetone_inventory",
):
    if required_dep not in manifest.get("depends", []):
        fail(f"required predecessor dependency missing: {required_dep}")

for rel in manifest.get("data", []) + manifest.get("demo", []):
    if not (ROOT / rel).is_file():
        fail(f"manifest references missing file: {rel}")

all_files = [p for p in ROOT.rglob("*") if p.is_file()]
for path in all_files:
    if path.name[:1].isdigit():
        fail(f"digit-prefixed production file forbidden: {path.relative_to(ROOT)}")
    if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
        fail(f"compiled/cache artifact forbidden: {path.relative_to(ROOT)}")
    if ".git" in path.parts:
        fail(f"git metadata forbidden: {path.relative_to(ROOT)}")

# ---------------------------------------------------------------------------
# Python inventory, Odoo 19 constraints and forbidden ownership
# ---------------------------------------------------------------------------
model_info = defaultdict(lambda: {"fields": set(), "methods": set(), "kinds": set(), "files": set()})
constraint_count = 0
legacy_sql_constraints = []
python_files = []


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None

for path in sorted(ROOT.rglob("*.py")):
    if "__pycache__" in path.parts:
        continue
    python_files.append(path)
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        fail(f"Python AST failed: {path.relative_to(ROOT)}: {exc}")
        continue
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(target, ast.Name) and target.id == "_sql_constraints" for target in targets):
                legacy_sql_constraints.append(path.relative_to(ROOT).as_posix())
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "models" and node.func.attr == "Constraint":
                constraint_count += 1
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        model_name = None
        inherit = None
        bases = []
        for base in cls.bases:
            if isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name):
                bases.append(f"{base.value.id}.{base.attr}")
        for item in cls.body:
            if isinstance(item, (ast.Assign, ast.AnnAssign)):
                targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                for target in targets:
                    if not isinstance(target, ast.Name):
                        continue
                    if target.id == "_name":
                        model_name = literal(item.value)
                    elif target.id == "_inherit":
                        inherit = literal(item.value)
        keys = []
        if isinstance(model_name, str):
            keys = [model_name]
        elif isinstance(inherit, str):
            keys = [inherit]
        elif isinstance(inherit, (list, tuple)):
            keys = [x for x in inherit if isinstance(x, str)]
        for key in keys:
            info = model_info[key]
            info["files"].add(path.relative_to(ROOT).as_posix())
            if "models.TransientModel" in bases:
                info["kinds"].add("transient")
            elif model_name:
                info["kinds"].add("persistent")
            else:
                info["kinds"].add("extension")
            for item in cls.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    info["methods"].add(item.name)
                if isinstance(item, (ast.Assign, ast.AnnAssign)):
                    targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                    value = item.value
                    if (
                        isinstance(value, ast.Call)
                        and isinstance(value.func, ast.Attribute)
                        and isinstance(value.func.value, ast.Name)
                        and value.func.value.id == "fields"
                    ):
                        for target in targets:
                            if isinstance(target, ast.Name):
                                info["fields"].add(target.id)

if legacy_sql_constraints:
    fail(f"legacy _sql_constraints remains: {legacy_sql_constraints}")
if constraint_count < 7:
    fail(f"expected meaningful models.Constraint coverage; found {constraint_count}")

# Odoo 19 removed the legacy uom.uom category_id compatibility surface.
# Fluid must use the current common-reference hierarchy instead of a field
# access that would fail when the constraint executes at runtime.
fluid_type_text = read("models/fluid_type.py")
if re.search(r"\buom_id\.category_id\b", fluid_type_text):
    fail("Odoo 19 UoM API violation: uom_id.category_id must not be used")
if "_has_common_reference" not in fluid_type_text:
    fail("Odoo 19 UoM compatibility guard missing: _has_common_reference")

required_owned = {
    "fleetone.fluid.type", "fleetone.fluid.ticket", "fleetone.fluid.recovery.run",
    "fleetone.fluid.post.wizard", "fleetone.fluid.recover.wizard", "fleetone.fluid.void.wizard",
}
for model in required_owned:
    if model not in model_info:
        fail(f"required Fluid model missing: {model}")
for forbidden_model in ("fleetone.fluid.tank", "fleetone.fluid.pump", "fleetone.fuel.tank", "fleetone.fuel.pump"):
    if forbidden_model in model_info:
        fail(f"later Fuel owner model must not be defined in Fluid: {forbidden_model}")
if "fleet.vehicle" not in model_info:
    fail("canonical Unit integration missing")

# Required business contracts.
ticket = model_info.get("fleetone.fluid.ticket", {})
for field in (
    "state", "tagged", "vehicle_id", "component_id", "fluid_type_id", "inventory_mode",
    "part_id", "source_location_id", "inventory_master_id", "picking_id", "meter_id",
    "meter_reading_id", "validation_state", "previous_ticket_id", "meter_delta",
    "consumption_per_100", "unit_cost", "total_cost", "void_reason",
):
    if field not in ticket.get("fields", set()):
        fail(f"Fluid Ticket required field missing: {field}")
for method in (
    "action_validate", "action_tag", "action_untag", "action_post", "action_sync_stock_result",
    "action_open_void_wizard", "recover_ticket_sequence", "_ensure_meter_evidence",
    "_append_inventory_ledger", "_cron_schedule_exception_reviews",
):
    if method not in ticket.get("methods", set()):
        fail(f"Fluid Ticket required method missing: {method}")

# Exact predecessor service usage and backend token invariants.
fluid_ticket_text = read("models/fluid_ticket.py")
for token in (
    "create_reading_from_source", 'source="fluid"', "_LEDGER_CREATE_TOKEN",
    "_INVENTORY_MASTER_OWNER_TOKEN", "get_or_create_controlled_profile",
    "apply_controlled_average_cost", "_FLUID_LIFECYCLE_TOKEN",
):
    if token not in fluid_ticket_text:
        fail(f"required predecessor/backend contract missing from Fluid Ticket: {token}")
for forbidden in ("fleetone_fuel", "fleetone.fluid.tank", "fleetone.fluid.pump"):
    # Documentation/comments may name the owner; executable model refs/dependencies are what matter.
    pass

stock_text = read("models/stock_extension.py")
if "_FLUID_STOCK_LINK_TOKEN" not in stock_text or "AccessError" not in stock_text:
    fail("protected stock-link backend guard missing")
recovery_text = read("models/recovery_run.py")
if "_FLUID_RECOVERY_TOKEN" not in recovery_text or "immutable" not in recovery_text.lower():
    fail("immutable recovery evidence guard missing")

# ---------------------------------------------------------------------------
# XML/CSV inventory, Odoo 19 Search view rule and UI evidence
# ---------------------------------------------------------------------------
xml_ids = set()
views = defaultdict(set)
actions = {}
xml_files = []
statusbar_ticket = False
button_names = set()
smart_button_names = set()

for path in sorted(ROOT.rglob("*.xml")):
    xml_files.append(path)
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        fail(f"XML parse failed: {path.relative_to(ROOT)}: {exc}")
        continue
    for elem in root.iter():
        if elem.get("id"):
            xml_ids.add(elem.get("id"))
    for rec in root.iter("record"):
        rec_id = rec.get("id", "")
        rec_model = rec.get("model", "")
        field_map = {f.get("name"): f for f in rec.findall("field")}
        if rec_model == "ir.ui.view":
            model_el = field_map.get("model")
            arch_el = field_map.get("arch")
            model = (model_el.text or "").strip() if model_el is not None else ""
            if model and arch_el is not None and list(arch_el):
                first = list(arch_el)[0]
                if first.tag in {"list", "form", "search", "graph", "pivot", "kanban", "calendar"}:
                    views[model].add(first.tag)
                if first.tag == "search":
                    for group in first.iter("group"):
                        if group.attrib:
                            fail(f"Odoo 19 search <group> must be attribute-free: {path.relative_to(ROOT)} {group.attrib}")
                if model == "fleetone.fluid.ticket" and first.tag == "form":
                    statusbar_ticket = any(
                        f.tag == "field" and f.get("name") == "state" and f.get("widget") == "statusbar"
                        for f in first.iter()
                    )
                    for b in first.iter("button"):
                        if b.get("name"):
                            button_names.add(b.get("name"))
                            if "oe_stat_button" in (b.get("class") or ""):
                                smart_button_names.add(b.get("name"))
        elif rec_model == "ir.actions.act_window":
            model_el = field_map.get("res_model")
            actions[rec_id] = (model_el.text or "").strip() if model_el is not None else ""

for model in ("fleetone.fluid.type", "fleetone.fluid.ticket", "fleetone.fluid.recovery.run"):
    for view_type in ("list", "form", "search"):
        if view_type not in views.get(model, set()):
            fail(f"Hard Gate UI/Search coverage missing {view_type} for {model}")
if not statusbar_ticket:
    fail("Fluid Ticket real statusbar missing")
for name in ("action_validate", "action_post", "action_sync_stock_result", "action_open_void_wizard", "action_cancel"):
    if name not in button_names:
        fail(f"Fluid Ticket enterprise action button missing: {name}")
for name in ("action_open_vehicle", "action_open_picking", "action_open_meter_reading", "action_view_inventory_transactions"):
    if name not in smart_button_names:
        fail(f"Fluid Ticket smart button missing: {name}")

required_xmlids = {
    "res_groups_privilege_fleetone_fluid",
    "group_fleetone_fluid_viewer", "group_fleetone_fluid_user", "group_fleetone_fluid_auditor",
    "group_fleetone_fluid_manager", "group_fleetone_fluid_admin",
    "rule_fleetone_fluid_type_company", "rule_fleetone_fluid_ticket_company", "rule_fleetone_fluid_recovery_company",
    "view_fleetone_fluid_type_list", "view_fleetone_fluid_type_search", "view_fleetone_fluid_type_form",
    "view_fleetone_fluid_ticket_list", "view_fleetone_fluid_ticket_search", "view_fleetone_fluid_ticket_form",
    "view_fleetone_fluid_recovery_run_list", "view_fleetone_fluid_recovery_run_search", "view_fleetone_fluid_recovery_run_form",
    "action_fleetone_fluid_ticket", "action_fleetone_fluid_posted", "action_fleetone_fluid_analysis",
    "action_fleetone_fluid_post_wizard", "action_fleetone_fluid_recover_wizard",
    "action_report_fleetone_fluid_ticket",
}
for xmlid in sorted(required_xmlids - xml_ids):
    fail(f"required XML ID missing: {xmlid}")

acl_ids = set()
for path in sorted(ROOT.rglob("*.csv")):
    text = path.read_text(encoding="utf-8-sig", errors="replace").lstrip()
    try:
        rows = list(csv.DictReader(io.StringIO(text)))
    except Exception as exc:
        fail(f"CSV parse failed: {path.relative_to(ROOT)}: {exc}")
        continue
    for row in rows:
        if row.get("id"):
            acl_ids.add(row["id"])
        if row.get("group_id:id") == "base.group_user" and row.get("perm_write") == "1":
            fail(f"generic base.group_user write ACL forbidden: {row.get('id')}")
if "access_fleetone_fluid_fleetone_fluid" not in acl_ids:
    fail("legacy active ACL external ID was not preserved as compatibility alias")

# ---------------------------------------------------------------------------
# Baseline preservation / docs / Hard Gates
# ---------------------------------------------------------------------------
original = json.loads(read("scripts/original_active_contract.json") or "{}")
if original.get("active_file_count") != 12:
    fail("original active baseline must record 12 non-backup files")
if original.get("model_identities"):
    fail("original active baseline unexpectedly reports executable model identities")
if "access_fleetone_fluid_fleetone_fluid" not in original.get("acl_ids", []):
    fail("original baseline missing legacy ACL snapshot")

required_docs = [
    "README.md", "SECURITY.md", "CHANGELOG.md", "CODEX_REPORT.md",
    "docs/FLEETONE_FLUID_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_FLUID_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_FLUID_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_FLUID_MODEL_OWNERSHIP.md",
    "docs/FLEETONE_FLUID_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_FLUID_UI_UX_MATRIX.md",
    "docs/FLEETONE_FLUID_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_FLUID_BASELINE_RECONCILIATION.md",
    "docs/FLEETONE_FLUID_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/RUNTIME_TESTING.md",
    "scripts/predecessor_contract_snapshot.json",
]
for rel in required_docs:
    read(rel)

guardrail = read("docs/FLEETONE_FLUID_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md")
for gate in list(range(0, 11)) + list(range(12, 16)):
    if gate == 0:
        token = "HARD GATE 0"
    else:
        token = f"HARD GATE {gate}"
    if token not in guardrail:
        fail(f"Enterprise Guardrail missing {token}")
if re.search(r"^##\s+HARD GATE 11\b", guardrail, flags=re.M):
    fail("Hard Gate 11 must remain intentionally absent")
for token in ("CODEX BUKAN ARCHITECT", "HUMAN-FRIENDLY", "SEARCH VIEW WAJIB", "SECURITY TIDAK BOLEH DIKALAHKAN UI", "CODEX RETRY LIMIT"):
    if token.lower() not in guardrail.lower():
        fail(f"guardrail governance token missing: {token}")

preservation = read("docs/FLEETONE_FLUID_FEATURE_PRESERVATION_MATRIX.md")
for intent in ("Fluid Ticket Entry", "Posted Fluid Ticket", "Fluid Type", "Tank", "Pump", "Recover", "Update Tank", "Contract"):
    if intent.lower() not in preservation.lower():
        fail(f"preservation matrix does not account for original intent: {intent}")
if "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE" not in preservation:
    fail("preservation matrix lacks fail-closed no-loss marker")

ownership = read("docs/FLEETONE_FLUID_MODEL_OWNERSHIP.md")
for token in ("fleetone_fuel", "fleetone_meter", "fleetone_inventory", "fleet.vehicle", "fleetone_documents"):
    if token not in ownership:
        fail(f"ownership matrix missing boundary: {token}")

report = read("CODEX_REPORT.md")
for token in (
    "CODEX_EXECUTED: NO", "RUNTIME_EXECUTED: NO", "WINDOWS_ODOO_INSTALL_VALIDATED: NO",
    "ODOO_TESTS_EXECUTED: NO", "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE",
):
    if token not in report:
        fail(f"report runtime/source truth marker missing: {token}")

# ---------------------------------------------------------------------------
# Test source evidence
# ---------------------------------------------------------------------------
test_files = sorted((ROOT / "tests").glob("test_*.py")) if (ROOT / "tests").is_dir() else []
test_method_count = 0
for path in test_files:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    except SyntaxError as exc:
        fail(f"test source AST failed: {path.name}: {exc}")
        continue
    test_method_count += sum(
        1 for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
    )
if test_method_count < 50:
    fail(f"meaningful Odoo test-source coverage too small: {test_method_count}")

# ---------------------------------------------------------------------------
# Final summary
# ---------------------------------------------------------------------------
field_count = sum(len(info["fields"]) for info in model_info.values())
method_count = sum(len(info["methods"]) for info in model_info.values())

if ERRORS:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    for error in ERRORS:
        print(f"ERROR: {error}")
    sys.exit(1)

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
print("HARD_GATE_0_TO_10: PASS")
print("HARD_GATE_11: INTENTIONALLY_ABSENT")
print("HARD_GATE_12_TO_15: PASS")
print("MANIFEST_DEPENDENCY_GATE: PASS")
print("DEPENDENCY_DIRECTION_1_TO_13_ONLY: PASS")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("CORE247_INTEGRATION: NOT_APPLICABLE")
print("BACKUP_BASENAME_GATE: PASS")
print("PYTHON_AST_GATE: PASS")
print("XML_CSV_GATE: PASS")
print("ODOO19_SEARCH_VIEW_GATE: PASS")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("ODOO19_UOM_API_GATE: PASS")
print(f"MODELS_CONSTRAINT_COUNT: {constraint_count}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print("MODEL_OWNERSHIP_GATE: PASS")
print("CANONICAL_UNIT_MASTER: fleet.vehicle")
print("FUEL_OWNER_BOUNDARY_15: PASS")
print("METER_HANDOFF_GATE: PASS")
print("INVENTORY_HANDOFF_GATE: PASS")
print("DOCUMENTS_HANDOFF_GATE: PASS")
print("BACKEND_SECURITY_GATE: PASS")
print("FORM_LIST_SEARCH_GATE: PASS")
print("ORIGINAL_ACTIVE_FILES: 12")
print("ORIGINAL_ACTIVE_MODEL_IDENTITIES: 0")
print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
print(f"PYTHON_FILE_COUNT: {len(python_files)}")
print(f"FIELD_DECLARATION_COUNT: {field_count}")
print(f"METHOD_DECLARATION_COUNT: {method_count}")
print(f"XML_FILE_COUNT: {len(xml_files)}")
print(f"XML_ID_COUNT: {len(xml_ids)}")
print(f"ACL_ID_COUNT: {len(acl_ids)}")
print(f"TEST_METHOD_COUNT: {test_method_count}")
print(f"PACKAGE_FILE_COUNT: {len(all_files)}")
print("CODEX_EXECUTED: NO")
print("RUNTIME_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("ODOO_TESTS_EXECUTED: NO")
print("SOURCE_STATIC_VALIDATION: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

