#!/usr/bin/env python3
"""Deterministic source gate for FleetOne Tracker #11.

This validator deliberately does not import Odoo. It proves source/package contracts only;
it never upgrades source/static PASS into an Odoo runtime claim.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import ast
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def scalar(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def class_model_keys(cls: ast.ClassDef) -> list[str]:
    model_name = None
    inherits: list[str] = []
    for item in cls.body:
        if not isinstance(item, (ast.Assign, ast.AnnAssign)):
            continue
        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
        value = item.value
        for target in targets:
            if not isinstance(target, ast.Name):
                continue
            if target.id == "_name":
                literal = scalar(value)
                if isinstance(literal, str):
                    model_name = literal
            elif target.id == "_inherit":
                literal = scalar(value)
                if isinstance(literal, str):
                    inherits = [literal]
                elif isinstance(literal, (list, tuple)):
                    inherits = [x for x in literal if isinstance(x, str)]
    if model_name:
        return [model_name]
    return sorted(set(inherits))


# ---------------------------------------------------------------------------
# Package cleanliness / text hygiene
# ---------------------------------------------------------------------------
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    rel = path.relative_to(ROOT)
    if any(part[:1].isdigit() for part in rel.parts):
        fail(f"Digit-prefixed backup/artifact packaged: {rel}")
    if ".git" in rel.parts or "__pycache__" in rel.parts:
        fail(f"Git/cache artifact packaged: {rel}")
    if path.suffix.lower() in {".pyc", ".pyo", ".log", ".sqlite", ".db", ".ssh"}:
        fail(f"Generated/runtime/prompt artifact packaged: {rel}")
    if path.suffix.lower() in {".py", ".xml", ".csv", ".md", ".txt", ".json"}:
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            fail(f"UTF-8 BOM is forbidden: {rel}")
        if b"\r\n" in raw:
            fail(f"CRLF is forbidden; use LF: {rel}")


# ---------------------------------------------------------------------------
# Manifest / dependency direction
# ---------------------------------------------------------------------------
try:
    manifest = ast.literal_eval((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
except Exception as exc:
    fail(f"Manifest parse failed: {exc}")
    manifest = {}

if manifest.get("name") != "FleetOne - Tracker":
    fail(f"Unexpected manifest name: {manifest.get('name')!r}")
if manifest.get("version") != "19.0.2.0.0":
    fail(f"Unexpected manifest version: {manifest.get('version')!r}")
if manifest.get("license") != "LGPL-3":
    fail("Manifest license must be LGPL-3.")
if not manifest.get("installable"):
    fail("Manifest installable must be True.")

required_dependencies = {
    "base", "web", "mail", "contacts", "fleet",
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
}
depends = set(manifest.get("depends") or [])
missing_dependencies = sorted(required_dependencies - depends)
if missing_dependencies:
    fail(f"Required predecessor dependencies missing: {missing_dependencies}")
for dependency in sorted(depends):
    if dependency.startswith("core247"):
        fail(f"Core247 dependency is forbidden: {dependency}")

later_dependencies = {
    "fleetone_meter", "fleetone_inventory", "fleetone_fluid", "fleetone_fuel",
    "fleetone_transfer", "fleetone_supplies", "fleetone_purchase", "fleetone_tire",
    "fleetone_pm", "fleetone_tickler", "fleetone_repair", "fleetone_workshop",
    "fleetone_maintenance_history", "fleetone_recall", "fleetone_assignment",
    "fleetone_trip", "fleetone_payroll_time", "fleetone_violation",
    "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts",
    "fleetone_reporting", "fleetone_dashboard", "fleetone_integration",
    "fleetone_mobile", "fleetone_ai_predictive",
}
for dependency in sorted(depends & later_dependencies):
    fail(f"Later FleetOne dependency is forbidden in addon #11: {dependency}")

for key in ("data", "demo"):
    value = manifest.get(key) or []
    if not isinstance(value, list):
        fail(f"Manifest {key} must be a list.")
        continue
    for rel in value:
        path = ROOT / str(rel)
        if not path.is_file():
            fail(f"Manifest references missing file: {rel}")
        if Path(rel).name[:1].isdigit():
            fail(f"Manifest references digit-prefixed backup: {rel}")

expected_data_prefix = [
    "security/tracker_security.xml",
    "security/ir.model.access.csv",
    "security/record_rules.xml",
    "data/sequence_data.xml",
]
if (manifest.get("data") or [])[:4] != expected_data_prefix:
    fail("Manifest security/data load order is not the expected fail-closed order.")


# ---------------------------------------------------------------------------
# Python AST inventory / Odoo 19 constraints / ownership
# ---------------------------------------------------------------------------
model_info = defaultdict(lambda: {"fields": set(), "methods": set(), "files": set()})
python_files = []
models_constraints = []
legacy_sql_constraints = []
field_relations: list[tuple[str, str, str]] = []

for path in sorted(ROOT.rglob("*.py")):
    rel = path.relative_to(ROOT).as_posix()
    if path.name[:1].isdigit():
        continue
    python_files.append(rel)
    text = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(text, filename=rel)
        compile(text, rel, "exec")
    except Exception as exc:
        fail(f"Python parse/compile failed {rel}: {type(exc).__name__}: {exc}")
        continue

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "models" and node.func.attr == "Constraint":
                models_constraints.append(rel)

    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        # Odoo 19 constraint gate: detect the legacy class attribute by AST,
        # not by raw substring, so documentation/comments may name the old API.
        for item in cls.body:
            if isinstance(item, (ast.Assign, ast.AnnAssign)):
                targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                if any(isinstance(target, ast.Name) and target.id == "_sql_constraints" for target in targets):
                    legacy_sql_constraints.append(rel)

        keys = class_model_keys(cls)
        if not keys:
            continue
        for key in keys:
            entry = model_info[key]
            entry["files"].add(rel)
            for item in cls.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    entry["methods"].add(item.name)
                if isinstance(item, (ast.Assign, ast.AnnAssign)) and isinstance(item.value, ast.Call):
                    fn = item.value.func
                    if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "fields":
                        for target in (item.targets if isinstance(item, ast.Assign) else [item.target]):
                            if isinstance(target, ast.Name):
                                entry["fields"].add(target.id)
                                relation = None
                                if item.value.args:
                                    relation = scalar(item.value.args[0])
                                for kw in item.value.keywords:
                                    if kw.arg == "comodel_name":
                                        relation = scalar(kw.value)
                                if isinstance(relation, str):
                                    field_relations.append((key, target.id, relation))

if legacy_sql_constraints:
    fail(f"Legacy _sql_constraints remain in Python: {legacy_sql_constraints}")
if len(models_constraints) < 6:
    fail(f"Expected at least 6 Odoo 19 models.Constraint declarations; found {len(models_constraints)}")

required_models = {
    "fleetone.tracker.unit",
    "fleetone.tracker.location",
    "fleetone.tracker.rate",
    "fleetone.tracker.history",
    "fleetone.vehicle.tracker.device",
    "fleetone.vehicle.tracker.assignment",
    "fleetone.vehicle.tracker.history",
}
missing_models = sorted(required_models - set(model_info))
if missing_models:
    fail(f"Required persistent Tracker models missing: {missing_models}")
if "fleetone.vehicle.master" in model_info:
    fail("Duplicate vehicle master fleetone.vehicle.master is forbidden.")

for forbidden_model in ("fleetone.tool.inventory", "fleetone.tool.kit", "fleetone.tool.kit.line", "fleetone.tool.assignment"):
    if forbidden_model in model_info:
        fail(f"Tool Tracker model belongs to addon #30/#31, not #11: {forbidden_model}")

for owner, field_name, relation in field_relations:
    if relation.startswith("fleetone.tool"):
        fail(f"Executable Tool Tracker relation remains in #11: {owner}.{field_name} -> {relation}")
    if relation == "fleetone.vehicle.master":
        fail(f"Forbidden duplicate Unit relation: {owner}.{field_name}")

# Preserve latest active core source, with only the explicitly named Tool handoff removed.
try:
    original = json.loads((ROOT / "docs/FLEETONE_TRACKER_ORIGINAL_ACTIVE_CONTRACT.json").read_text(encoding="utf-8"))
except Exception as exc:
    fail(f"Original-active contract JSON missing/invalid: {exc}")
    original = {"models": {}, "active_files": []}
if len(original.get("active_files") or []) != 21:
    fail("Original active file inventory must contain exactly 21 non-backup files.")

approved_missing = {
    "fleetone.tracker.unit": {
        "fields": {"tool_assignment_ids", "tool_assignment_count"},
        "methods": {"_compute_tool_assignment_count", "action_open_tool_assignments"},
    }
}
core_original_models = {
    "fleet.vehicle", "fleetone.tracker.unit", "fleetone.tracker.location",
    "fleetone.tracker.rate", "fleetone.tracker.history",
}
for model in sorted(core_original_models):
    before = (original.get("models") or {}).get(model) or {}
    after = model_info.get(model) or {"fields": set(), "methods": set()}
    allowed = approved_missing.get(model, {"fields": set(), "methods": set()})
    missing_fields = set(before.get("fields") or []) - set(after["fields"]) - allowed["fields"]
    missing_methods = set(before.get("methods") or []) - set(after["methods"]) - allowed["methods"]
    if missing_fields:
        fail(f"Original active fields missing from {model}: {sorted(missing_fields)}")
    if missing_methods:
        fail(f"Original active methods missing from {model}: {sorted(missing_methods)}")

# The removed active identities must be documented as named-owner handoffs.
for moved_model in ("hr.employee", "fleetone.tool.inventory", "fleetone.tool.kit", "fleetone.tool.kit.line"):
    if moved_model not in (original.get("models") or {}):
        fail(f"Original handoff identity unexpectedly absent from baseline: {moved_model}")

# Reclaim exact predecessor tracker-device contracts.
try:
    handoff = json.loads((ROOT / "docs/FLEETONE_TRACKER_PREDECESSOR_HANDOFF_CONTRACT.json").read_text(encoding="utf-8"))
except Exception as exc:
    fail(f"Predecessor handoff contract JSON missing/invalid: {exc}")
    handoff = {"models": {}}
for model, contract in (handoff.get("models") or {}).items():
    current = model_info.get(model)
    if not current:
        fail(f"Vehicle handoff model not reclaimed: {model}")
        continue
    missing_fields = set(contract.get("fields") or []) - current["fields"]
    missing_methods = set(contract.get("methods") or []) - current["methods"]
    if missing_fields:
        fail(f"Vehicle handoff fields missing from {model}: {sorted(missing_fields)}")
    if missing_methods:
        fail(f"Vehicle handoff methods missing from {model}: {sorted(missing_methods)}")

# Critical non-forgeable backend patterns.
security_patterns = {
    "models/tracker_unit.py": [
        'self.env.su and self.env.context.get("fleetone_tracker_transfer_write")',
        'self.env.su and self.env.context.get("fleetone_tracker_workflow_write")',
        "def _apply_transfer_snapshot",
    ],
    "models/tracker_history.py": [
        'self.env.su and self.env.context.get("fleetone_tracker_history_create")',
        'self.env.su and self.env.context.get("fleetone_tracker_history_workflow")',
        "def _create_from_transfer",
    ],
    "models/tracker_device.py": [
        'self.env.su and self.env.context.get("fleetone_tracker_device_workflow")',
        "def _apply_device_workflow",
    ],
    "models/tracker_device_assignment.py": [
        'self.env.su and self.env.context.get("fleetone_tracker_assignment_workflow")',
    ],
    "models/tracker_device_history.py": [
        'self.env.su and self.env.context.get("fleetone_tracker_device_event")',
    ],
}
for rel, patterns in security_patterns.items():
    text = (ROOT / rel).read_text(encoding="utf-8")
    for pattern in patterns:
        if pattern not in text:
            fail(f"Backend security gate missing in {rel}: {pattern}")


# ---------------------------------------------------------------------------
# XML/UI inventory
# ---------------------------------------------------------------------------
xml_files = []
xml_ids = set()
duplicate_xml_ids = set()
view_coverage = defaultdict(set)
search_groups_with_attrs = []
legacy_tree_roots = []
view_buttons = defaultdict(set)
statusbar_models = set()

for path in sorted(ROOT.rglob("*.xml")):
    rel = path.relative_to(ROOT).as_posix()
    xml_files.append(rel)
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except Exception as exc:
        fail(f"XML parse failed {rel}: {exc}")
        continue

    for node in root.iter():
        node_id = node.attrib.get("id")
        if node_id:
            if node_id in xml_ids:
                duplicate_xml_ids.add(node_id)
            xml_ids.add(node_id)

    for record in root.iter("record"):
        if record.attrib.get("model") != "ir.ui.view":
            continue
        model_field = record.find("field[@name='model']")
        arch_field = record.find("field[@name='arch']")
        if model_field is None or arch_field is None:
            continue
        model = (model_field.text or "").strip()
        arch_roots = list(arch_field)
        if not arch_roots:
            continue
        arch = arch_roots[0]
        if arch.tag in {"form", "list", "search", "kanban", "calendar", "graph", "pivot"}:
            view_coverage[model].add(arch.tag)
        if arch.tag == "tree":
            legacy_tree_roots.append((rel, model))
        for search in arch.iter("search") if arch.tag != "search" else [arch]:
            for group in search.iter("group"):
                if group.attrib:
                    search_groups_with_attrs.append((rel, model, dict(group.attrib)))
        for field in arch.iter("field"):
            if field.attrib.get("widget") == "statusbar":
                statusbar_models.add(model)
        for button in arch.iter("button"):
            if button.attrib.get("type") == "object" and button.attrib.get("name"):
                view_buttons[model].add(button.attrib["name"])

if duplicate_xml_ids:
    fail(f"Duplicate XML IDs: {sorted(duplicate_xml_ids)}")
if search_groups_with_attrs:
    fail(f"Odoo 19 search <group> elements must be attribute-free: {search_groups_with_attrs}")
if legacy_tree_roots:
    fail(f"Legacy <tree> view roots remain: {legacy_tree_roots}")

for model in sorted(required_models):
    missing = {"form", "list", "search"} - view_coverage.get(model, set())
    if missing:
        fail(f"UI/UX coverage missing for {model}: {sorted(missing)}")

for model in ("fleetone.tracker.unit", "fleetone.tracker.history", "fleetone.vehicle.tracker.device"):
    if model not in statusbar_models:
        fail(f"Required enterprise statusbar missing for {model}")

required_buttons = {
    "fleetone.tracker.unit": {"action_open_transfer_wizard", "action_open_vehicle", "action_open_history"},
    "fleetone.tracker.history": {"action_close_history", "action_apply_tracker_rate", "action_reopen_history", "action_cancel_history"},
    "fleetone.vehicle.tracker.device": {"action_set_active", "action_set_inactive", "action_retire", "action_open_assignments"},
    "fleetone.vehicle.tracker.assignment": {"action_remove", "action_open_vehicle", "action_open_device"},
}
for model, buttons in required_buttons.items():
    missing = buttons - view_buttons.get(model, set())
    if missing:
        fail(f"Required enterprise object buttons missing from {model} views: {sorted(missing)}")

fleet_view_text = (ROOT / "views/fleet_vehicle_views.xml").read_text(encoding="utf-8")
for token in (
    "oe_stat_button", "action_open_tracker_transfer_wizard",
    "fleetone_tracker_assignment_ids", "action_open_device", "action_remove",
):
    if token not in fleet_view_text:
        fail(f"Vehicle enterprise Tracker integration missing token: {token}")

# ---------------------------------------------------------------------------
# CSV / ACL / security/rule gates
# ---------------------------------------------------------------------------
acl_path = ROOT / "security/ir.model.access.csv"
try:
    with acl_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
except Exception as exc:
    fail(f"ACL CSV parse failed: {exc}")
    rows = []
acl_ids = [row.get("id", "") for row in rows]
if len(acl_ids) != len(set(acl_ids)):
    fail("Duplicate ACL IDs found.")
if len(rows) < 27:
    fail(f"Expected at least 27 ACL rows; found {len(rows)}")
for model in required_models:
    model_id = "model_" + model.replace(".", "_")
    if not any(row.get("model_id:id") == model_id and row.get("perm_read") == "1" for row in rows):
        fail(f"No read ACL found for {model}")

tracker_unit_user = next((r for r in rows if r.get("id") == "access_tracker_unit_user"), None)
if not tracker_unit_user or tracker_unit_user.get("perm_write") != "0":
    fail("Tracker User must not have direct Tracker Master write ACL.")
device_history_rows = [r for r in rows if r.get("model_id:id") == "model_fleetone_vehicle_tracker_history"]
if any(r.get("perm_create") == "1" or r.get("perm_write") == "1" or r.get("perm_unlink") == "1" for r in device_history_rows):
    fail("Device History ACL must be read-only; lifecycle workflows append via private evidence primitive.")

security_text = (ROOT / "security/tracker_security.xml").read_text(encoding="utf-8")
for xmlid in (
    "group_fleetone_tracker_viewer", "group_fleetone_tracker_user",
    "group_fleetone_tracker_manager", "group_fleetone_tracker_auditor",
    "group_fleetone_tracker_admin",
):
    if f'id="{xmlid}"' not in security_text:
        fail(f"Tracker security group missing: {xmlid}")

rules_text = (ROOT / "security/record_rules.xml").read_text(encoding="utf-8")
if rules_text.count("[('company_id', 'in', company_ids)]") < 7:
    fail("Allowed-company record rule coverage is incomplete.")


# ---------------------------------------------------------------------------
# Tests and enterprise documentation
# ---------------------------------------------------------------------------
test_method_count = 0
for path in sorted((ROOT / "tests").glob("test_*.py")) if (ROOT / "tests").is_dir() else []:
    text = path.read_text(encoding="utf-8")
    if "assertRaises(Exception)" in text:
        fail(f"Generic exception assertion weakens tests: {path.relative_to(ROOT)}")
    tree = ast.parse(text, filename=str(path.relative_to(ROOT)))
    test_method_count += sum(
        1 for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
    )
if test_method_count < 48:
    fail(f"Expected at least 48 meaningful test methods; found {test_method_count}")

required_docs = [
    "README.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "CODEX_REPORT.md",
    "docs/FLEETONE_TRACKER_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_TRACKER_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_TRACKER_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_TRACKER_MODEL_OWNERSHIP.md",
    "docs/FLEETONE_TRACKER_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_TRACKER_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_TRACKER_UI_UX_MATRIX.md",
    "docs/FLEETONE_TRACKER_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_TRACKER_CROSS_ADDON_MODEL_BACKLOG.md",
    "docs/FLEETONE_TRACKER_ORIGINAL_ACTIVE_CONTRACT.json",
    "docs/FLEETONE_TRACKER_PREDECESSOR_HANDOFF_CONTRACT.json",
]
for rel in required_docs:
    if not (ROOT / rel).is_file():
        fail(f"Required enterprise document missing: {rel}")

guardrail = (ROOT / "docs/FLEETONE_TRACKER_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8")
for gate in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15]:
    if gate == 0:
        token = "PROJECT IDENTITY PREFLIGHT — HARD GATE 0"
    else:
        token = f"HARD GATE {gate} —"
    if token not in guardrail:
        fail(f"Guardrail missing user-defined gate {gate}")
if re.search(r"^##\s+HARD GATE 11\b", guardrail, flags=re.M):
    fail("Hard Gate 11 must not be invented.")
for token in ("human-friendly", "Comments", "bounded", "not executed", "runtime"):
    if token.lower() not in guardrail.lower():
        fail(f"Guardrail governance concept missing: {token}")

ownership_text = (ROOT / "docs/FLEETONE_TRACKER_MODEL_OWNERSHIP.md").read_text(encoding="utf-8")
for token in ("fleetone_tool_inventory", "fleetone_tool", "fleetone_meter", "fleet.vehicle"):
    if token not in ownership_text:
        fail(f"Ownership document missing boundary: {token}")

report_text = (ROOT / "CODEX_REPORT.md").read_text(encoding="utf-8")
required_status = [
    "PROJECT_IDENTITY_PREFLIGHT: PASS",
    "HARD_GATE_0: PASS", "HARD_GATE_1: PASS", "HARD_GATE_2: PASS",
    "HARD_GATE_3: PASS", "HARD_GATE_4: PASS", "HARD_GATE_5: PASS",
    "HARD_GATE_6: PASS", "HARD_GATE_7: PASS", "HARD_GATE_8: PASS",
    "HARD_GATE_9: PASS", "HARD_GATE_10: PASS", "HARD_GATE_12: PASS",
    "HARD_GATE_13: PASS", "HARD_GATE_14: PASS", "HARD_GATE_15: PASS",
    "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE",
    "LEGACY_SQL_CONSTRAINTS_REMAINING: 0",
    "CODEX_EXECUTED: NO",
    "RUNTIME_EXECUTED: NO",
    "WINDOWS_ODOO_INSTALL_VALIDATED: NO",
    "ODOO_TESTS_EXECUTED: NO",
    "SOURCE_READY_FOR_RUNTIME: YES",
]
for line in required_status:
    if line not in report_text:
        fail(f"CODEX_REPORT missing canonical source status: {line}")
for forbidden_claim in ("RUNTIME_EXECUTED: YES", "WINDOWS_ODOO_INSTALL_VALIDATED: YES", "ODOO_TESTS_EXECUTED: YES", "MOVE_READY: YES"):
    if forbidden_claim in report_text:
        fail(f"Source package makes an unproven runtime claim: {forbidden_claim}")

# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------
if ERRORS:
    print("PROJECT_IDENTITY_PREFLIGHT: FAIL")
    for error in ERRORS:
        print(f"ERROR: {error}")
    print("SOURCE_STATIC_VALIDATION: FAIL")
    sys.exit(1)

print("PROJECT_IDENTITY_PREFLIGHT: PASS")
print("BACKUP_BASENAME_GATE: PASS")
print("MANIFEST_DEPENDENCY_GATE: PASS")
print("PYTHON_AST_GATE: PASS")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("XML_CSV_GATE: PASS")
print("ODOO19_SEARCH_VIEW_GATE: PASS")
print("MODEL_OWNERSHIP_GATE: PASS")
print("PREDECESSOR_HANDOFF_RECONCILIATION: PASS")
print("TOOL_TRACKER_NAMED_OWNER_GATE: PASS")
print("SECURITY_BACKEND_GATE: PASS")
print("UI_UX_GATE: PASS")
print("DOCUMENTATION_GUARDRAIL_GATE: PASS")
print(f"ORIGINAL_ACTIVE_FILES: {len(original.get('active_files') or [])}")
print(f"PERSISTENT_TRACKER_MODELS: {len(required_models)}")
print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
print(f"MODELS_CONSTRAINT_COUNT: {len(models_constraints)}")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print(f"XML_ID_COUNT: {len(xml_ids)}")
print(f"ACL_ID_COUNT: {len(rows)}")
print(f"TEST_METHOD_COUNT: {test_method_count}")
print("CORE247_DEPENDENCY: FORBIDDEN")
print("CODEX_EXECUTED: NO")
print("RUNTIME_EXECUTED: NO")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("ODOO_TESTS_EXECUTED: NO")
print("SOURCE_STATIC_VALIDATION: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

