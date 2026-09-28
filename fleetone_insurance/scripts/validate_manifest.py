#!/usr/bin/env python3
"""Deterministic source/static guardrail for FleetOne Insurance #33.

This validator intentionally checks source contracts only.  It never claims that
Odoo registry, database, security or report rendering has run successfully.
"""
from __future__ import annotations

import ast
import csv
import re
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
VERSION = "19.0.2.0.0"
ADDON = "fleetone_insurance"
EXPECTED_SEARCH_MODELS = {
    "fleetone.insurance.policy",
    "fleetone.insurance.coverage",
    "fleetone.insurance.policy.coverage",
    "fleetone.insurance.policy.vehicle",
    "fleetone.insurance.premium",
    "fleetone.insurance.endorsement",
    "fleetone.insurance.claim",
    "fleetone.insurance.claim.cost",
    "fleetone.insurance.claim.event",
}
EXPECTED_TRANSIENT = {
    "fleetone.insurance.policy.renew.wizard",
    "fleetone.insurance.claim.register.wizard",
    "fleetone.insurance.policy.endorse.wizard",
}
ORDER = [
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver", "fleetone_license_cert",
    "fleetone_license", "fleetone_documents", "fleetone_tracker", "fleetone_meter",
    "fleetone_inventory", "fleetone_fluid", "fleetone_fuel", "fleetone_transfer",
    "fleetone_supplies", "fleetone_purchase", "fleetone_tire", "fleetone_pm",
    "fleetone_tickler", "fleetone_repair", "fleetone_workshop", "fleetone_maintenance_history",
    "fleetone_recall", "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
]
INLINE_RELATION_MAP = {
    ("fleetone.insurance.policy", "coverage_ids"): "fleetone.insurance.policy.coverage",
    ("fleetone.insurance.policy", "vehicle_ids"): "fleetone.insurance.policy.vehicle",
    ("fleetone.insurance.policy", "premium_ids"): "fleetone.insurance.premium",
    ("fleetone.insurance.policy", "endorsement_ids"): "fleetone.insurance.endorsement",
    ("fleetone.insurance.policy", "claim_ids"): "fleetone.insurance.claim",
    ("fleetone.insurance.policy", "event_ids"): "fleetone.insurance.claim.event",
    ("fleetone.insurance.claim", "cost_ids"): "fleetone.insurance.claim.cost",
    ("fleetone.insurance.claim", "event_ids"): "fleetone.insurance.claim.event",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def parse_manifest():
    path = ROOT / "__manifest__.py"
    module = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    if not module.body or not isinstance(module.body[0], ast.Expr) or not isinstance(module.body[0].value, ast.Dict):
        fail("Manifest must be a literal dictionary expression")
    return ast.literal_eval(module.body[0].value)


def all_files():
    return [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]


def dotted_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted_name(node.value)
        return f"{left}.{node.attr}" if left else node.attr
    return ""


def inspect_python(py_files):
    model_fields = {}
    model_methods = {}
    persistent = set()
    transient = set()
    constraints = 0
    unsafe = []
    relation_identifiers = []

    for path in py_files:
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(path))
        if path.parent.name in {"models", "wizards"} and "_sql_constraints" in text:
            fail(f"Legacy _sql_constraints is forbidden: {path.relative_to(ROOT)}")

        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            bases = [dotted_name(base) for base in node.bases]
            orm = [b for b in bases if b in {"models.Model", "models.TransientModel", "models.AbstractModel"}]
            if orm and len(bases) > 1:
                unsafe.append((path, node.lineno, bases))

            names = []
            fields = set()
            methods = {i.name for i in node.body if isinstance(i, (ast.FunctionDef, ast.AsyncFunctionDef))}
            for item in node.body:
                if not isinstance(item, ast.Assign):
                    continue
                for target in item.targets:
                    if not isinstance(target, ast.Name):
                        continue
                    if target.id == "_name" and isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
                        names.append(item.value.value)
                    if isinstance(item.value, ast.Call):
                        call_name = dotted_name(item.value.func)
                        if call_name.startswith("fields."):
                            fields.add(target.id)
                            if call_name == "fields.Many2many" and len(item.value.args) >= 2:
                                rel = item.value.args[1]
                                if isinstance(rel, ast.Constant) and isinstance(rel.value, str):
                                    relation_identifiers.append((path, rel.value))
                        if call_name == "models.Constraint":
                            constraints += 1
                            if item.value.args and isinstance(item.value.args[0], ast.Constant):
                                sql = str(item.value.args[0].value)
                                # Index/constraint names are generated by Odoo, but explicitly supplied
                                # SQL text is still inventoried for guardrail evidence.
                                if len(target.id.encode()) > 63:
                                    fail(f"Constraint attribute name exceeds PostgreSQL identifier safety: {target.id}")
            for name in names:
                if name.startswith("fleetone.insurance"):
                    model_fields.setdefault(name, set()).update(fields)
                    model_methods.setdefault(name, set()).update(methods)
                    if any(base == "models.TransientModel" for base in bases):
                        transient.add(name)
                    else:
                        persistent.add(name)

    if unsafe:
        p, line, bases = unsafe[0]
        fail(f"Unsafe ORM multiple inheritance in {p.relative_to(ROOT)}:{line}: bases={bases}")
    for p, relation in relation_identifiers:
        if len(relation.encode()) > 63:
            fail(f"PostgreSQL M2M relation identifier >63 bytes in {p.relative_to(ROOT)}: {relation}")
    return model_fields, model_methods, persistent, transient, constraints, relation_identifiers


def tracker_bridge_contract():
    path = ROOT / "models" / "tracker_unit_inherit.py"
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    method = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_prepare_insurance_bridge_payload"), None)
    if not method:
        fail("Active Tracker Insurance bridge method was lost")
    keys = set()
    for node in ast.walk(method):
        if isinstance(node, ast.Dict):
            for key in node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str):
                    keys.add(key.value)
    required = {"tracker_unit_id", "vehicle_id", "company_id", "status", "current_location_id", "current_partner_id"}
    if keys != required:
        fail(f"Tracker Insurance bridge payload changed; expected exact six keys, got {sorted(keys)}")
    return keys


def validate_xml(xml_files, model_fields, model_methods):
    xml_ids = []
    search_models = set()
    object_buttons = 0
    inline_containers = 0
    inline_fields = 0
    inline_buttons = 0

    for path in xml_files:
        text = path.read_text(encoding="utf-8")
        if re.search(r"<tree(?:\s|>)", text):
            fail(f"Legacy <tree> view is forbidden in Odoo 19: {path.relative_to(ROOT)}")
        if re.search(r"\battrs\s*=", text):
            fail(f"Legacy attrs= view expression is forbidden: {path.relative_to(ROOT)}")
        if re.search(r"\bstates\s*=", text):
            fail(f"Legacy states= view expression is forbidden: {path.relative_to(ROOT)}")
        tree = etree.parse(str(path))
        root = tree.getroot()
        for node in root.xpath('//*[@id]'):
            xml_ids.append((node.get("id"), path))
        object_buttons += len(root.xpath("//button[@type='object']"))

        for record in root.xpath("//record[@model='ir.ui.view']"):
            model_nodes = record.xpath("./field[@name='model']")
            arch_nodes = record.xpath("./field[@name='arch']")
            if not model_nodes or not arch_nodes:
                continue
            model = (model_nodes[0].text or "").strip()
            arch = arch_nodes[0]
            if arch.xpath(".//search"):
                search_models.add(model)
                for group in arch.xpath(".//search//group"):
                    bad = sorted(set(group.attrib) & {"expand", "string", "name"})
                    if bad:
                        fail(f"Invalid Odoo 19 Search <group> attrs {bad}: {path.relative_to(ROOT)} model={model}")

            for relational in arch.xpath(".//field[list or form]"):
                inline_containers += 1
                child_model = INLINE_RELATION_MAP.get((model, relational.get("name")))
                fields = relational.xpath("./list//field | ./form//field")
                buttons = relational.xpath("./list//button[@type='object'] | ./form//button[@type='object']")
                inline_fields += len(fields)
                inline_buttons += len(buttons)
                if not child_model:
                    continue
                allowed_fields = set(model_fields.get(child_model, set())) | {"id", "display_name"}
                for child in fields:
                    field_name = child.get("name")
                    if field_name not in allowed_fields:
                        fail(f"Inline relational child field '{field_name}' missing on {child_model}: {path.relative_to(ROOT)}")
                allowed_methods = set(model_methods.get(child_model, set()))
                for button in buttons:
                    method = button.get("name")
                    if method and method not in allowed_methods:
                        fail(f"Inline relational object method '{method}' missing on {child_model}: {path.relative_to(ROOT)}")

    seen = {}
    for xmlid, path in xml_ids:
        if xmlid in seen:
            fail(f"Duplicate XML ID {xmlid}: {seen[xmlid].relative_to(ROOT)} and {path.relative_to(ROOT)}")
        seen[xmlid] = path
    missing_search = sorted(EXPECTED_SEARCH_MODELS - search_models)
    if missing_search:
        fail(f"Dedicated Search Views missing for owned models: {missing_search}")
    return len(xml_ids), search_models, object_buttons, inline_containers, inline_fields, inline_buttons


def main():
    files = all_files()
    digit = [p for p in files if p.name and p.name[0].isdigit()]
    if digit:
        fail(f"Digit-prefixed backup artifact is forbidden: {digit[0].relative_to(ROOT)}")

    manifest = parse_manifest()
    if manifest.get("version") != VERSION:
        fail(f"Manifest version mismatch: {manifest.get('version')}")
    for rel in manifest.get("data", []):
        if not (ROOT / rel).is_file():
            fail(f"Manifest data file missing: {rel}")
    depends = manifest.get("depends", [])
    later = [d for d in depends if d in ORDER and ORDER.index(d) > ORDER.index(ADDON)]
    if later:
        fail(f"Later FleetOne dependency forbidden for addon #33: {later}")
    if any(d.startswith("core247") for d in depends):
        fail("Core247 dependency is forbidden; FleetOne is standalone")

    py_files = sorted(ROOT.rglob("*.py"))
    xml_files = sorted(ROOT.rglob("*.xml"))
    csv_files = sorted(ROOT.rglob("*.csv"))
    model_fields, model_methods, persistent, transient, constraints, m2m = inspect_python(py_files)

    missing_persistent = sorted(EXPECTED_SEARCH_MODELS - persistent)
    if missing_persistent:
        fail(f"Owned persistent models missing: {missing_persistent}")
    missing_transient = sorted(EXPECTED_TRANSIENT - transient)
    if missing_transient:
        fail(f"Owned transient models missing: {missing_transient}")
    if constraints < 5:
        fail(f"Expected at least 5 models.Constraint declarations, found {constraints}")

    xml_count, searches, buttons, inline_containers, inline_fields, inline_buttons = validate_xml(xml_files, model_fields, model_methods)
    for path in csv_files:
        with path.open(newline="", encoding="utf-8") as fh:
            list(csv.reader(fh))

    test_methods = 0
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        test_methods += sum(isinstance(n, ast.FunctionDef) and n.name.startswith("test_") for n in ast.walk(tree))
    if test_methods < 40:
        fail(f"Prepared runtime test floor is 40; found {test_methods}")

    bridge_keys = tracker_bridge_contract()
    acl = (ROOT / "security" / "ir.model.access.csv").read_text(encoding="utf-8")
    if "access_fleetone_insurance_fleetone_insurance" not in acl:
        fail("Historical Insurance ACL XML ID was not preserved")

    required_docs = [
        "FLEETONE_INSURANCE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
        "FLEETONE_INSURANCE_FULL_STRUCTURAL_INVENTORY.md",
        "FLEETONE_INSURANCE_FEATURE_PRESERVATION_MATRIX.md",
        "FLEETONE_INSURANCE_UI_UX_MATRIX.md",
        "FLEETONE_INSURANCE_FLEETWISE_PARITY_MATRIX.md",
        "FLEETONE_INSURANCE_SECURITY_MATRIX.md",
        "FLEETONE_INSURANCE_DOWNSTREAM_CONTRACTS.md",
        "FLEETONE_INSURANCE_ENTERPRISE_COMPLETENESS_MATRIX.md",
        "FLEETONE_INSURANCE_RUNTIME_TESTING.md",
    ]
    missing_docs = [d for d in required_docs if not (ROOT / "docs" / d).is_file()]
    if missing_docs:
        fail(f"Hard Gate documentation missing: {missing_docs}")

    print("FLEETONE_INSURANCE_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {VERSION}")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"FULL_FILE_INVENTORY: PASS ({len(files)} files)")
    print(f"PYTHON_AST_PARSE: PASS ({len(py_files)} files)")
    print(f"XML_PARSE: PASS ({len(xml_files)} files)")
    print(f"CSV_PARSE: PASS ({len(csv_files)} files)")
    print(f"OWNED_PERSISTENT_MODELS: {len(persistent)}")
    print(f"OWNED_TRANSIENT_MODELS: {len(transient)}")
    print(f"ODOO19_CONSTRAINTS_CHECKED: {constraints}")
    print(f"MANY2MANY_RELATIONS_CHECKED: {len(m2m)}")
    print("POSTGRES_IDENTIFIER_LIMIT_BYTES: 63")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0")
    print(f"SEARCH_VIEW_MODELS: {len(searches)}")
    print(f"OBJECT_BUTTONS: {buttons}")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_containers}")
    print(f"INLINE_RELATION_FIELDS_CHECKED: {inline_fields}")
    print(f"INLINE_RELATION_BUTTONS_CHECKED: {inline_buttons}")
    print(f"XML_IDS: {xml_count}")
    print(f"TEST_METHOD_COUNT: {test_methods}")
    print("BACKUP_BASENAME_FILES: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print(f"TRACKER_INSURANCE_BRIDGE_PAYLOAD_KEYS_PRESERVED: {len(bridge_keys)}/6")
    print("HISTORICAL_INSURANCE_ACL_ID_PRESERVED: YES")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("ODOO_TESTS_EXECUTED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")


if __name__ == "__main__":
    main()

