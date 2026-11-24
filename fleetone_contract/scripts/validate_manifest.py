
#!/usr/bin/env python3
"""Deterministic source/static guardrail for FleetOne Contract #32."""

from __future__ import annotations

import ast
import csv
import re
import sys
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
VERSION = "19.0.2.0.1"
EXPECTED_SEARCH_MODELS = {
    "fleetone.contract",
    "fleetone.contract.type",
    "fleetone.contract.stage",
    "fleetone.contract.line",
    "fleetone.contract.vehicle",
    "fleetone.contract.event",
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


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def parse_manifest():
    path = ROOT / "__manifest__.py"
    module = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    expr = module.body[0]
    if not isinstance(expr, ast.Expr) or not isinstance(expr.value, ast.Dict):
        fail("Manifest must be a literal dictionary expression")
    return ast.literal_eval(expr.value)


def all_files():
    return [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]


def python_models_and_methods(py_files):
    model_fields = {}
    model_methods = {}
    owned_persistent = set()
    owned_transient = set()
    constraints = 0
    m2m_relations = []
    unsafe = []
    for path in py_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                base_names = []
                for base in node.bases:
                    if isinstance(base, ast.Attribute) and isinstance(base.value, ast.Name):
                        base_names.append(f"{base.value.id}.{base.attr}")
                    elif isinstance(base, ast.Name):
                        base_names.append(base.id)
                orm_bases = [x for x in base_names if x in {"models.Model", "models.TransientModel", "models.AbstractModel"}]
                if orm_bases and len(base_names) > 1:
                    unsafe.append((path, node.lineno, base_names))
                names = []
                fields = set()
                methods = set()
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        methods.add(item.name)
                    if isinstance(item, ast.Assign):
                        for target in item.targets:
                            if isinstance(target, ast.Name) and target.id == "_name" and isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
                                names.append(item.value.value)
                            if isinstance(target, ast.Name):
                                if isinstance(item.value, ast.Call) and isinstance(item.value.func, ast.Attribute) and isinstance(item.value.func.value, ast.Name) and item.value.func.value.id == "fields":
                                    fields.add(target.id)
                                if isinstance(item.value, ast.Call) and isinstance(item.value.func, ast.Attribute) and isinstance(item.value.func.value, ast.Name) and item.value.func.value.id == "models" and item.value.func.attr == "Constraint":
                                    constraints += 1
                for name in names:
                    if name.startswith("fleetone.contract"):
                        model_fields.setdefault(name, set()).update(fields)
                        model_methods.setdefault(name, set()).update(methods)
                        if "wizard" in name:
                            owned_transient.add(name)
                        else:
                            owned_persistent.add(name)
        text = path.read_text(encoding="utf-8")
        runtime_code = path.parent.name in {"models", "wizards"}
        if runtime_code and "_sql_constraints" in text:
            fail(f"Legacy _sql_constraints is forbidden: {path.relative_to(ROOT)}")
        if runtime_code:
            for match in re.finditer(r'fields\.Many2many\(\s*["\'][^"\']+["\']\s*,\s*["\']([^"\']+)["\']', text, re.S):
                m2m_relations.append((path, match.group(1)))
    if unsafe:
        path, line, bases = unsafe[0]
        fail(f"Unsafe ORM multiple inheritance in {path.relative_to(ROOT)}:{line}: bases={bases}")
    for path, relation in m2m_relations:
        if len(relation.encode()) > 63:
            fail(f"PostgreSQL M2M relation identifier >63 bytes in {path.relative_to(ROOT)}: {relation}")
    return model_fields, model_methods, owned_persistent, owned_transient, constraints, m2m_relations


def tracker_contract_assertions():
    path = ROOT / "models" / "tracker_history_inherit_contract.py"
    text = path.read_text(encoding="utf-8")
    required_fields = {
        "contract_bridge_enabled", "contract_bridge_state", "contract_reference",
        "actual_revenue_amount", "revenue_variance_amount", "contract_bridge_note",
    }
    missing_fields = [f for f in required_fields if not re.search(rf"\b{re.escape(f)}\s*=\s*fields\.", text)]
    if missing_fields:
        fail(f"Tracker Contract bridge fields lost: {missing_fields}")
    required_methods = {
        "_compute_revenue_variance_amount", "_prepare_contract_bridge_payload",
        "action_prepare_contract_bridge", "_check_actual_revenue_amount",
    }
    tree = ast.parse(text)
    methods = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    missing_methods = sorted(required_methods - methods)
    if missing_methods:
        fail(f"Tracker Contract bridge methods lost: {missing_methods}")
    required_keys = {
        "history_id", "history_code", "company_id", "tracker_unit_id", "location_id",
        "location_code", "location_name", "location_partner_id", "tracker_rate_id",
        "tracker_rate_code", "tracker_rate_name", "should_have_earned",
        "actual_revenue_amount", "revenue_variance_amount", "earnings_computation_state",
    }
    method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_prepare_contract_bridge_payload")
    keys = set()
    for node in ast.walk(method):
        if isinstance(node, ast.Dict):
            for key in node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str):
                    keys.add(key.value)
    missing_keys = sorted(required_keys - keys)
    if missing_keys:
        fail(f"Tracker Contract payload keys lost: {missing_keys}")
    return len(required_fields), len(required_methods), len(required_keys)


def validate_xml(xml_files, model_fields):
    xml_ids = []
    search_models = set()
    object_buttons = 0
    inline_containers = 0
    inline_fields = 0
    for path in xml_files:
        tree = etree.parse(str(path))
        root = tree.getroot()
        for el in root.xpath('//*[@id]'):
            xml_ids.append((el.get("id"), path))
        text = path.read_text(encoding="utf-8")
        if "<tree" in text:
            fail(f"Legacy <tree> view is forbidden in Odoo 19: {path.relative_to(ROOT)}")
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
            relation_map = {
                ("fleetone.contract", "line_ids"): "fleetone.contract.line",
                ("fleetone.contract", "vehicle_ids"): "fleetone.contract.vehicle",
                ("fleetone.contract", "event_ids"): "fleetone.contract.event",
            }
            for relational in arch.xpath(".//field[list or form]"):
                inline_containers += 1
                child_fields = relational.xpath("./list//field | ./form//field")
                inline_fields += len(child_fields)
                child_model = relation_map.get((model, relational.get("name")))
                if child_model:
                    allowed = set(model_fields.get(child_model, set())) | {"id", "display_name"}
                    for child in child_fields:
                        child_name = child.get("name")
                        if child_name not in allowed:
                            fail(
                                f"Inline relational view field '{child_name}' does not exist on owned child model "
                                f"'{child_model}': {path.relative_to(ROOT)}"
                            )
    seen = {}
    for xmlid, path in xml_ids:
        if xmlid in seen:
            fail(f"Duplicate XML ID {xmlid}: {seen[xmlid].relative_to(ROOT)} and {path.relative_to(ROOT)}")
        seen[xmlid] = path
    missing_search = sorted(EXPECTED_SEARCH_MODELS - search_models)
    if missing_search:
        fail(f"Dedicated Search Views missing for owned models: {missing_search}")
    return len(xml_ids), search_models, object_buttons, inline_containers, inline_fields


def main():
    files = all_files()
    digit = [p for p in files if p.name and p.name[0].isdigit()]
    if digit:
        fail(f"Digit-prefixed backup artifact is forbidden: {digit[0].relative_to(ROOT)}")

    manifest = parse_manifest()
    if manifest.get("version") != VERSION:
        fail(f"Manifest version mismatch: {manifest.get('version')}")
    for data_file in manifest.get("data", []):
        if not (ROOT / data_file).is_file():
            fail(f"Manifest data file missing: {data_file}")
    depends = manifest.get("depends", [])
    later = [d for d in depends if d in ORDER and ORDER.index(d) > ORDER.index("fleetone_contract")]
    if later:
        fail(f"Later FleetOne dependency forbidden for addon #32: {later}")
    if any(d.startswith("core247") for d in depends):
        fail("Core247 dependency is forbidden; FleetOne is standalone")

    py_files = sorted(ROOT.rglob("*.py"))
    xml_files = sorted(ROOT.rglob("*.xml"))
    csv_files = sorted(ROOT.rglob("*.csv"))
    fields_map, methods_map, persistent, transient, constraints, m2m = python_models_and_methods(py_files)

    expected_persistent = EXPECTED_SEARCH_MODELS
    missing_models = sorted(expected_persistent - persistent)
    if missing_models:
        fail(f"Owned persistent models missing: {missing_models}")
    expected_transient = {
        "fleetone.contract.close.wizard", "fleetone.contract.renew.wizard",
        "fleetone.contract.mass.assign.wizard",
    }
    missing_transient = sorted(expected_transient - transient)
    if missing_transient:
        fail(f"Owned transient models missing: {missing_transient}")
    if constraints < 5:
        fail(f"Expected enterprise constraints >=5, found {constraints}")

    xml_id_count, search_models, buttons, inline_containers, inline_fields = validate_xml(xml_files, fields_map)

    for path in csv_files:
        with path.open(newline="", encoding="utf-8") as fh:
            list(csv.reader(fh))

    test_methods = 0
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        test_methods += sum(1 for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_"))
    if test_methods < 30:
        fail(f"Prepared runtime test floor is 30; found {test_methods}")

    bridge_fields, bridge_methods, bridge_keys = tracker_contract_assertions()

    print("FLEETONE_CONTRACT_SOURCE_STATIC_VALIDATION")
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
    print(f"SEARCH_VIEW_MODELS: {len(search_models)}")
    print(f"OBJECT_BUTTONS: {buttons}")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_containers}")
    print(f"INLINE_RELATION_FIELDS_CHECKED: {inline_fields}")
    print(f"XML_IDS: {xml_id_count}")
    print(f"TEST_METHOD_COUNT: {test_methods}")
    print("BACKUP_BASENAME_FILES: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print(f"TRACKER_BRIDGE_FIELDS_PRESERVED: {bridge_fields}/6")
    print(f"TRACKER_BRIDGE_METHODS_PRESERVED: {bridge_methods}/4")
    print(f"TRACKER_BRIDGE_PAYLOAD_KEYS_PRESERVED: {bridge_keys}/15")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")


if __name__ == "__main__":
    main()

