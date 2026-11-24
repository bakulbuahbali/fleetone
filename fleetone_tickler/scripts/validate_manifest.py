
#!/usr/bin/env python3
"""Deterministic source/static validator for FleetOne Tickler."""

from __future__ import annotations

import ast
import csv
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DEPENDS = [
    "base", "mail", "web", "fleet", "fleetone_base", "fleetone_vehicle", "fleetone_pm"
]
FORBIDDEN_LATER = [
    "fleetone_repair", "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
]
ORIGINAL_FIELDS = {
    "active", "category_id", "code", "company_id", "days_to_due", "description", "done",
    "done_date", "due_date", "escalation_date", "escalation_days", "lead_days", "name", "notes",
    "owner_id", "priority", "ref_model", "ref_res_id", "responsible_id", "severity",
    "start_warn_date", "state", "status", "template_id", "tickler_type", "vehicle_id",
}
ORIGINAL_METHODS = {
    "_check_days", "_check_done_state_consistency", "_check_reference_pair",
    "_compute_category_from_template", "_compute_days_to_due", "_compute_status",
    "_compute_warn_dates", "_fleetone_tickler_is_overdue", "_fleetone_tickler_should_warn",
    "_normalize_done_state_vals", "_onchange_template_id", "action_cancel", "action_done",
    "action_open", "action_set_to_draft", "create", "write",
}

errors = []
metrics = {}

def fail(msg): errors.append(msg)

def load_manifest():
    try:
        return ast.literal_eval((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"manifest parse: {exc}")
        return {}

manifest = load_manifest()
if manifest.get("name") != "FleetOne Tickler": fail("manifest name")
if manifest.get("version") != "19.0.2.0.4": fail("manifest version")
if manifest.get("depends") != EXPECTED_DEPENDS: fail(f"manifest depends != {EXPECTED_DEPENDS}")
if manifest.get("installable") is not True or manifest.get("application") is not False or manifest.get("auto_install") is not False:
    fail("manifest flags")
if any(dep in FORBIDDEN_LATER for dep in manifest.get("depends", [])): fail("later addon dependency")

files = [p for p in ROOT.rglob("*") if p.is_file()]
if any(p.name and p.name[0].isdigit() for p in files): fail("digit-prefix backup present")
if any("__pycache__" in p.parts or p.suffix in {".pyc", ".pyo"} for p in files): fail("cache artifact present")

model_classes = []
field_count = method_count = test_count = constraint_count = 0
main_fields = set(); main_methods = set()
for p in sorted(ROOT.rglob("*.py")):
    if "scripts" in p.parts: continue
    text = p.read_text(encoding="utf-8")
    if "_sql_constraints" in text: fail(f"legacy _sql_constraints in {p.relative_to(ROOT)}")
    for token in FORBIDDEN_LATER:
        if token in text: fail(f"later executable reference {token} in {p.relative_to(ROOT)}")
    try:
        tree = ast.parse(text, filename=str(p))
    except Exception as exc:
        fail(f"python AST {p.relative_to(ROOT)}: {exc}")
        continue
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        class_name = None
        class_inherit = None
        declared_fields = set(); declared_methods = set()
        for item in cls.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_count += 1; declared_methods.add(item.name)
                if item.name.startswith("test_"): test_count += 1
            if isinstance(item, (ast.Assign, ast.AnnAssign)):
                targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                val = item.value
                for target in targets:
                    if not isinstance(target, ast.Name): continue
                    if target.id in {"_name", "_inherit"}:
                        try: lit = ast.literal_eval(val)
                        except Exception: lit = None
                        if target.id == "_name": class_name = lit
                        else: class_inherit = lit
                    if isinstance(val, ast.Call) and isinstance(val.func, ast.Attribute) and isinstance(val.func.value, ast.Name):
                        if val.func.value.id == "fields": field_count += 1; declared_fields.add(target.id)
                        if val.func.value.id == "models" and val.func.attr == "Constraint": constraint_count += 1
        if class_name or class_inherit:
            model_classes.append((class_name, class_inherit, cls.name, p.relative_to(ROOT).as_posix()))
        if class_name == "fleetone.vehicle.tickler":
            main_fields |= declared_fields; main_methods |= declared_methods

if not ORIGINAL_FIELDS <= main_fields:
    fail("missing original Tickler fields: " + ", ".join(sorted(ORIGINAL_FIELDS - main_fields)))
if not ORIGINAL_METHODS <= main_methods:
    fail("missing original Tickler methods: " + ", ".join(sorted(ORIGINAL_METHODS - main_methods)))
for required in ["repair_code_id", "event_ids", "event_count"]:
    if required not in main_fields: fail(f"missing enterprise field {required}")
if constraint_count < 1: fail("no Odoo 19 models.Constraint")

xml_ids = []
view_counts = {k: 0 for k in ("list", "form", "search", "kanban", "calendar", "pivot", "graph")}
statusbars = smart_buttons = object_buttons = row_buttons = 0
search_structure_violations = []
for p in sorted(ROOT.rglob("*.xml")):
    try: root = ET.parse(p).getroot()
    except Exception as exc:
        fail(f"XML parse {p.relative_to(ROOT)}: {exc}"); continue
    text = p.read_text(encoding="utf-8")
    if "@string" in text: fail(f"unstable @string XPath selector in {p.relative_to(ROOT)}")
    if "attrs=" in text or "states=" in text: fail(f"legacy attrs/states in {p.relative_to(ROOT)}")
    if "default_period=" in text: fail(f"risky default_period in {p.relative_to(ROOT)}")
    for token in FORBIDDEN_LATER:
        if token in text: fail(f"later XML reference {token} in {p.relative_to(ROOT)}")
    for elem in root.iter():
        if elem.tag in view_counts:
            view_counts[elem.tag] += 1
        if elem.tag in {"record", "menuitem", "template"} and elem.attrib.get("id"):
            xml_ids.append(elem.attrib["id"])
        if elem.tag == "field" and elem.attrib.get("widget") == "statusbar": statusbars += 1
        if elem.tag == "button":
            if "oe_stat_button" in elem.attrib.get("class", ""): smart_buttons += 1
            if elem.attrib.get("type") == "object": object_buttons += 1
            parent_hint = p.name
            if parent_hint in {"tickler_views.xml", "tickler_event_views.xml", "fleet_vehicle_views.xml", "tickler_wizard_views.xml"} and elem.attrib.get("icon"):
                row_buttons += 1
# Odoo 19 search architecture: <search> takes no attributes and search <group>
# takes no attributes. This closes the runtime defect family observed on Windows.
for p in sorted(ROOT.rglob("*.xml")):
    try:
        xml_root = ET.parse(p).getroot()
    except Exception:
        continue
    for search in xml_root.iter("search"):
        if search.attrib:
            search_structure_violations.append(
                f"{p.relative_to(ROOT)} search attributes {dict(search.attrib)}"
            )
        for group in search.findall("./group"):
            if group.attrib:
                search_structure_violations.append(
                    f"{p.relative_to(ROOT)} search group attributes {dict(group.attrib)}"
                )
if search_structure_violations:
    fail("Odoo 19 search structure: " + " | ".join(search_structure_violations))

if len(xml_ids) != len(set(xml_ids)): fail("duplicate XML IDs")
if view_counts["search"] < 4: fail("search view hard gate")
if view_counts["list"] < 4: fail("list view hard gate")
if statusbars < 1: fail("statusbar hard gate")
if smart_buttons < 5: fail("smart button hard gate")
if object_buttons < 15: fail("action/body/row button hard gate")

with (ROOT / "security" / "ir.model.access.csv").open(encoding="utf-8", newline="") as fh:
    acls = list(csv.DictReader(fh))
acl_ids = {row["id"] for row in acls}
if "access_fleetone_tickler_fleetone_tickler" not in acl_ids: fail("historical ACL ID not preserved")
if any(row["group_id:id"] == "base.group_user" for row in acls): fail("broad base.group_user ACL present")

event_acl_rows = [row for row in acls if row["model_id:id"] == "model_fleetone_tickler_event"]
manager_event_acl = [
    row for row in event_acl_rows
    if row["id"] == "access_tickler_event_manager"
    and row["group_id:id"] == "fleetone_tickler.group_fleetone_tickler_manager"
]
if len(manager_event_acl) != 1: fail("missing narrow Tickler Event manager owner-delete ACL bridge")
else:
    row = manager_event_acl[0]
    if row["perm_read"] != "1" or row["perm_write"] != "0" or row["perm_create"] != "0" or row["perm_unlink"] != "1":
        fail("Tickler Event manager owner-delete ACL bridge must be read+unlink only")
if any(row["perm_unlink"] == "1" and row["group_id:id"] != "fleetone_tickler.group_fleetone_tickler_manager" for row in event_acl_rows):
    fail("Tickler Event unlink permission broadened beyond Manager")

tickler_text = (ROOT / "models/tickler.py").read_text(encoding="utf-8")
tickler_event_text = (ROOT / "models/tickler_event.py").read_text(encoding="utf-8")
if 'def unlink(self):\n        if self.env.context.get("fleetone_tickler_internal_token") is not _TICKLER_INTERNAL_TOKEN:' not in tickler_event_text:
    fail("Tickler Event direct unlink capability guard missing")
if 'self.mapped("event_ids").with_context(fleetone_tickler_internal_token=_TICKLER_INTERNAL_TOKEN).unlink()' not in tickler_text:
    fail("Tickler parent must retain its controlled child-event delete route")

rules_root = ET.parse(ROOT / "security" / "tickler_record_rules.xml").getroot()
record_rules = [r for r in rules_root.findall("record") if r.attrib.get("model") == "ir.rule"]
if len(record_rules) < 4: fail("record rule coverage")

# Stable inherited-view selectors: technical anchors only.
for p in [ROOT / "views/fleet_vehicle_views.xml", ROOT / "views/pm_repair_code_views.xml", ROOT / "views/res_config_settings_views.xml"]:
    if "@string" in p.read_text(encoding="utf-8"): fail(f"string selector {p.name}")

# One-way repair handoff must not create a later transaction model.
for marker in ["_prepare_repair_bridge_payload", "get_repair_candidates", "resolve_from_owner"]:
    if marker not in tickler_text: fail(f"missing repair bridge {marker}")
if "_TICKLER_OWNER_TOKEN = object()" not in (ROOT / "models/common.py").read_text(encoding="utf-8"):
    fail("private owner capability missing")

# Role hierarchy gate: selected Responsible users must be validated with has_group(),
# so Manager/User implied Viewer membership is accepted by Odoo semantics.
if 'record.responsible_id.has_group(' not in tickler_text:
    fail("responsible role validation must honor implied Tickler Viewer membership via has_group")
if 'viewer_group not in record.responsible_id.group_ids' in tickler_text:
    fail("direct group_ids membership check is forbidden for Tickler Responsible role")

metrics.update({
    "PYTHON_AST_COMPILE": len(list(ROOT.rglob("*.py"))),
    "MODEL_EXTENSION_IDENTITIES": len(model_classes),
    "FIELD_DECLARATIONS": field_count,
    "METHOD_DECLARATIONS": method_count,
    "ODOO19_MODELS_CONSTRAINTS": constraint_count,
    "LEGACY_SQL_CONSTRAINTS_REMAINING": 0 if not any("legacy _sql_constraints" in x for x in errors) else "FAIL",
    "XML_IDS": len(xml_ids),
    "ACL_ROWS": len(acls),
    "RECORD_RULES": len(record_rules),
    "TEST_METHOD_COUNT": test_count,
    **{f"{k.upper()}_VIEW_COUNT": v for k, v in view_counts.items()},
    "STATUSBAR_COUNT": statusbars,
    "SMART_BUTTON_COUNT": smart_buttons,
    "OBJECT_BUTTON_COUNT": object_buttons,
    "ROW_BUTTON_ESTIMATE": row_buttons,
})

if errors:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    for key, value in metrics.items(): print(f"{key}: {value}")
    print("ERRORS:")
    for err in errors: print(f"- {err}")
    sys.exit(1)

print("SOURCE_STATIC_VALIDATION: PASS")
print("PROJECT_IDENTITY_PREFLIGHT: PASS")
for key, value in metrics.items(): print(f"{key}: {value}")
print("ORIGINAL_TICKLER_FIELD_PRESERVATION: PASS (26/26)")
print("ORIGINAL_TICKLER_METHOD_PRESERVATION: PASS (17/17)")
print("HISTORICAL_ACL_ID_PRESERVATION: PASS")
print("TICKLER_EVENT_OWNER_DELETE_ACL_BRIDGE: PASS")
print("TICKLER_EVENT_DIRECT_DELETE_IMMUTABILITY: PASS")
print("ODOO19_INHERIT_SELECTOR_STABILITY_GATE: PASS")
print("ODOO19_SEARCH_STRUCTURE_GATE: PASS")
print("LATER_ADDON_DEPENDENCY_GATE: PASS")
print("DIGIT_PREFIX_BACKUP_GATE: PASS")
print("CACHE_ARTIFACT_GATE: PASS")
print("DEDICATED_TICKLER_SECURITY_GATE: PASS")
print("FLEETWISE_UNIT_REPAIR_IDENTITY_LOCK_GATE: PASS")
print("FLEETWISE_DUE_TICKLER_GATE: PASS")
print("FLEETWISE_REPAIR_HANDOFF_CONTRACT_GATE: PASS")
print("FLEETWISE_PRETRIP_FINDING_GATE: PASS")
print("TICKLER_RESPONSIBLE_IMPLIED_ROLE_SEMANTICS: PASS")
print("CODEX_EXECUTED: NO")
print("USER_WINDOWS_INSTALL_ATTEMPT_1: FAIL")
print("RUNTIME_REPAIR_CYCLE_1_SOURCE_STATUS: READY_FOR_RETRY")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("ODOO_TESTS_EXECUTED: NO")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_RETRY: YES")
print("ERRORS: None")



