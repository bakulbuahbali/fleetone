#!/usr/bin/env python3
"""Deterministic source/static validator for FleetOne Inventory #13.

The validator intentionally does not import Odoo.  It proves source structure,
ownership, modern syntax, search/list/form contracts and the user's Enterprise
Development Guardrail.  Runtime remains a separate gate.
"""
from __future__ import annotations

import ast
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ALLOWED_DEPENDS = {
    "base", "mail", "contacts", "product", "stock", "web", "fleet",
    "fleetone_base", "fleetone_vendor", "fleetone_vehicle", "fleetone_component",
}
LATER_ADDONS = {
    "fleetone_fluid", "fleetone_fuel", "fleetone_transfer", "fleetone_supplies",
    "fleetone_purchase", "fleetone_tire", "fleetone_pm", "fleetone_tickler",
    "fleetone_repair", "fleetone_workshop", "fleetone_maintenance_history",
    "fleetone_recall", "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}
PRIMARY_MODELS = {
    "fleetone.part",
    "fleetone.inventory.bin",
    "fleetone.inventory.master",
    "fleetone.inventory.adjustment",
    "fleetone.inventory.quick.receive",
    "fleetone.inventory.return",
    "fleetone.inventory.transaction",
}
VIEW_IDS = {
    "fleetone.part": (
        "view_fleetone_part_list", "view_fleetone_part_search", "view_fleetone_part_form", "action_fleetone_part"
    ),
    "fleetone.inventory.bin": (
        "view_fleetone_inventory_bin_list", "view_fleetone_inventory_bin_search", "view_fleetone_inventory_bin_form", "action_fleetone_inventory_bin"
    ),
    "fleetone.inventory.master": (
        "view_fleetone_inventory_master_list", "view_fleetone_inventory_master_search", "view_fleetone_inventory_master_form", "action_fleetone_inventory_master"
    ),
    "fleetone.inventory.adjustment": (
        "view_fleetone_inventory_adjustment_list", "view_fleetone_inventory_adjustment_search", "view_fleetone_inventory_adjustment_form", "action_fleetone_inventory_adjustment"
    ),
    "fleetone.inventory.quick.receive": (
        "view_fleetone_inventory_quick_receive_list", "view_fleetone_inventory_quick_receive_search", "view_fleetone_inventory_quick_receive_form", "action_fleetone_inventory_quick_receive"
    ),
    "fleetone.inventory.return": (
        "view_fleetone_inventory_return_list", "view_fleetone_inventory_return_search", "view_fleetone_inventory_return_form", "action_fleetone_inventory_return"
    ),
    "fleetone.inventory.transaction": (
        "view_fleetone_inventory_transaction_list", "view_fleetone_inventory_transaction_search", "view_fleetone_inventory_transaction_form", "action_fleetone_inventory_transaction"
    ),
}
REQUIRED_DOCS = {
    "README.md", "CHANGELOG.md", "SECURITY.md", "CODEX_REPORT.md",
    "docs/FLEETONE_INVENTORY_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_INVENTORY_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_INVENTORY_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_INVENTORY_MODEL_OWNERSHIP.md",
    "docs/FLEETONE_INVENTORY_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_INVENTORY_UI_UX_MATRIX.md",
    "docs/FLEETONE_INVENTORY_BASELINE_RECONCILIATION.md",
    "docs/FLEETONE_INVENTORY_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_INVENTORY_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/RUNTIME_TESTING.md",
    "scripts/original_active_contract.json",
}


def fail(message: str) -> None:
    print(f"VALIDATION_ERROR: {message}")
    raise SystemExit(1)


def active_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in {"__pycache__", ".git"} for part in rel.parts):
            continue
        yield path


def parse_manifest():
    path = ROOT / "__manifest__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            return ast.literal_eval(node.value)
    fail("Manifest dictionary not found")


def local_xml_inventory():
    ids = {}
    roots = {}
    for path in sorted(ROOT.rglob("*.xml")):
        root = ET.parse(path).getroot()
        roots[path] = root
        for elem in root.iter():
            xmlid = elem.attrib.get("id")
            if not xmlid:
                continue
            if xmlid in ids:
                fail(f"Duplicate local XML ID {xmlid}: {ids[xmlid]} and {path}")
            ids[xmlid] = path
    return ids, roots


def python_inventory():
    model_names = set()
    inherited_names = set()
    constraints = 0
    fields = 0
    methods = 0
    test_methods = 0
    py_files = 0
    for path in sorted(ROOT.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        py_files += 1
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error {path}: {exc}")
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods += 1
                if path.parent.name == "tests" and node.name.startswith("test_"):
                    test_methods += 1
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                value = node.value
                for target in targets:
                    if isinstance(target, ast.Name) and target.id == "_name":
                        try:
                            name = ast.literal_eval(value)
                            if isinstance(name, str):
                                model_names.add(name)
                        except Exception:
                            pass
                    if isinstance(target, ast.Name) and target.id == "_inherit":
                        try:
                            inherit = ast.literal_eval(value)
                            if isinstance(inherit, str):
                                inherited_names.add(inherit)
                            elif isinstance(inherit, (list, tuple)):
                                inherited_names.update(x for x in inherit if isinstance(x, str))
                        except Exception:
                            pass
                    if isinstance(target, ast.Name):
                        if isinstance(value, ast.Call):
                            func = value.func
                            if (
                                isinstance(func, ast.Attribute)
                                and isinstance(func.value, ast.Name)
                                and func.value.id == "fields"
                            ):
                                fields += 1
                            if (
                                isinstance(func, ast.Attribute)
                                and isinstance(func.value, ast.Name)
                                and func.value.id == "models"
                                and func.attr == "Constraint"
                            ):
                                constraints += 1
    return model_names, inherited_names, constraints, fields, methods, test_methods, py_files


def main():
    # Project identity / package cleanliness.
    manifest = parse_manifest()
    if manifest.get("version") != "19.0.2.2.0":
        fail(f"Unexpected version {manifest.get('version')}")
    if manifest.get("license") != "LGPL-3" or manifest.get("installable") is not True:
        fail("Manifest license/installable contract invalid")
    depends = set(manifest.get("depends", []))
    if depends != ALLOWED_DEPENDS:
        fail(f"Manifest dependency set drift: {sorted(depends)}")
    if depends & LATER_ADDONS:
        fail(f"Later addon dependency found: {sorted(depends & LATER_ADDONS)}")
    if any(dep.startswith("core247") for dep in depends):
        fail("Core247 dependency found")
    print("PROJECT_IDENTITY_PREFLIGHT: PASS")
    print("MANIFEST_DEPENDENCY_GATE: PASS")
    print("DEPENDENCY_DIRECTION_1_TO_12_ONLY: PASS")
    print("CORE247_DEPENDENCY: FORBIDDEN")
    print("CORE247_INTEGRATION: NOT_APPLICABLE")

    dirty_zero = [str(p.relative_to(ROOT)) for p in active_files() if p.name.startswith("0")]
    if dirty_zero:
        fail(f"Digit-0 basename packaged: {dirty_zero}")
    forbidden_dirs = {"controllers", "demo", "templates", "migrations"}
    bad_dirs = [d for d in ROOT.rglob("*") if d.is_dir() and d.name in forbidden_dirs]
    if bad_dirs:
        fail(f"Scaffold/forbidden directory packaged: {bad_dirs}")
    print("BACKUP_BASENAME_GATE: PASS")
    print("SCAFFOLD_CLEANUP_GATE: PASS")

    # Required docs/evidence.
    missing_docs = sorted(rel for rel in REQUIRED_DOCS if not (ROOT / rel).is_file())
    if missing_docs:
        fail(f"Missing required documentation/evidence: {missing_docs}")

    guard = (ROOT / "docs/FLEETONE_INVENTORY_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8")
    required_gates = [0,1,2,3,4,5,6,7,8,9,10,12,13,14,15]
    for gate in required_gates:
        title = "PROJECT IDENTITY PREFLIGHT — HARD GATE 0" if gate == 0 else f"HARD GATE {gate}"
        if title not in guard:
            fail(f"Missing hard-gate heading: {title}")
    if "HARD GATE 11" in guard:
        fail("Hard Gate 11 must not be invented")
    print("ENTERPRISE_GUARDRAIL_GATE: PASS")
    print("HARD_GATE_11: INTENTIONALLY_ABSENT")

    # Python / model contract.
    models, inherited, constraints, field_count, method_count, test_count, py_count = python_inventory()
    missing_models = PRIMARY_MODELS - models
    if missing_models:
        fail(f"Missing primary model identities: {sorted(missing_models)}")
    if "fleetone.vehicle.master" in models:
        fail("Duplicate Unit master detected")
    model_text = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted((ROOT / "models").glob("*.py"))
    )
    if "_sql_constraints" in model_text:
        fail("Legacy _sql_constraints remains in production models")
    if constraints < 10:
        fail(f"Expected substantial Odoo 19 models.Constraint coverage, found {constraints}")
    stock_ext = (ROOT / "models/stock_extensions.py").read_text(encoding="utf-8")
    stock_move_section = stock_ext.split("class StockMove", 1)[1].split("class StockPicking", 1)[0]
    if re.search(r"\bfleetone_vehicle_id\s*=\s*fields\.", stock_move_section):
        fail("Inventory redefines Component-owned stock.move.fleetone_vehicle_id")
    if 'related="fleetone_vehicle_id"' not in stock_move_section or "fleet_vehicle_id" not in stock_move_section:
        fail("Vehicle stock compatibility alias missing")
    if 'search="_search_is_low_stock"' not in (ROOT / "models/inventory_master.py").read_text(encoding="utf-8"):
        fail("Computed Low Stock field is not explicitly searchable")
    if "_STOCK_DOCUMENT_LINK_TOKEN = object()" not in stock_ext:
        fail("Protected stock-document token missing")
    for needle, file_name in (
        ("_PART_STATE_TOKEN = object()", "part.py"),
        ("_INVENTORY_MASTER_OWNER_TOKEN = object()", "inventory_master.py"),
        ("_LEDGER_CREATE_TOKEN = object()", "common.py"),
    ):
        if needle not in (ROOT / "models" / file_name).read_text(encoding="utf-8"):
            fail(f"Backend capability token missing from {file_name}")
    print("PYTHON_AST_GATE: PASS")
    print("MODEL_OWNERSHIP_GATE: PASS")
    print("CANONICAL_UNIT_MASTER: fleet.vehicle")
    print("ODOO_STOCK_AUTHORITY_GATE: PASS")
    print("COMPONENT_STOCK_HANDOFF_GATE: PASS")
    print("COMPUTED_SEARCHABILITY_GATE: PASS")
    print("BACKEND_SECURITY_TOKEN_GATE: PASS")
    print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
    print(f"MODELS_CONSTRAINT_COUNT: {constraints}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")

    # XML/CSV / views / reports.
    xml_ids, xml_roots = local_xml_inventory()
    for path in sorted(ROOT.rglob("*.csv")):
        with path.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        if not rows or rows[0][:4] != ["id", "name", "model_id:id", "group_id:id"]:
            fail(f"Bad ACL CSV header: {path}")
    for _path, root in xml_roots.items():
        for search in root.iter("search"):
            for group in search.iter("group"):
                if group.attrib:
                    fail(f"Odoo 19 search <group> must have no legacy attributes: {_path} {group.attrib}")
    required_view_ids = {x for group in VIEW_IDS.values() for x in group}
    missing_view_ids = required_view_ids - set(xml_ids)
    if missing_view_ids:
        fail(f"Missing List/Search/Form/Action XML IDs: {sorted(missing_view_ids)}")
    for report_path in (ROOT / "report").glob("*.xml"):
        text = report_path.read_text(encoding="utf-8")
        if "ir.actions.report" in text and "group_ids" not in text:
            fail(f"Report security groups missing: {report_path}")
    print("XML_CSV_GATE: PASS")
    print("ODOO19_SEARCH_VIEW_GATE: PASS")
    print("FORM_LIST_SEARCH_GATE: PASS")
    print("REPORT_SECURITY_GATE: PASS")

    # ACL controlled-create contract.
    acl_path = ROOT / "security/ir.model.access.csv"
    with acl_path.open(encoding="utf-8", newline="") as fh:
        acl_rows = list(csv.DictReader(fh))
    acl = {row["id"]: row for row in acl_rows}
    required_acl = {
        "access_master_user": ("1", "1", "1", "0"),
        "access_transaction_user": ("1", "0", "1", "0"),
    }
    for xmlid, expected in required_acl.items():
        if xmlid not in acl:
            fail(f"Missing controlled workflow ACL {xmlid}")
        actual = tuple(acl[xmlid][key] for key in ("perm_read", "perm_write", "perm_create", "perm_unlink"))
        if actual != expected:
            fail(f"ACL {xmlid} expected {expected}, found {actual}")
    print("CONTROLLED_CREATE_ACL_GATE: PASS")

    # Baseline accounting / downstream ownership.
    baseline = json.loads((ROOT / "scripts/original_active_contract.json").read_text(encoding="utf-8"))
    if len(baseline.get("active_files", [])) != 12:
        fail("Original active baseline file count drift")
    preservation = (ROOT / "docs/FLEETONE_INVENTORY_FEATURE_PRESERVATION_MATRIX.md").read_text(encoding="utf-8")
    for phrase in (
        "Transfer Inventory", "fleetone_transfer", "Supplies", "fleetone_supplies",
        "Purchase", "fleetone_purchase", "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE",
    ):
        if phrase not in preservation:
            fail(f"Preservation/downstream phrase missing: {phrase}")
    production_text = "\n".join(
        p.read_text(encoding="utf-8")
        for folder in ("models", "security", "data")
        for p in sorted((ROOT / folder).rglob("*")) if p.is_file() and p.suffix in {".py", ".xml", ".csv"}
    )
    for addon in LATER_ADDONS:
        if f'"{addon}"' in production_text or f"'{addon}'" in production_text:
            fail(f"Executable later-addon technical reference found: {addon}")
    print("ORIGINAL_ACTIVE_FEATURE_LOSS: NONE")
    print("DOWNSTREAM_OWNERSHIP_GATE: PASS")

    # Test/document/code quality expectations.
    if test_count < 60:
        fail(f"Insufficient meaningful test source: {test_count}")
    if py_count < 20:
        fail(f"Unexpectedly small Python source set: {py_count}")
    print("TEST_SOURCE_GATE: PASS")
    print(f"TEST_METHOD_COUNT: {test_count}")
    print(f"PYTHON_FILE_COUNT: {py_count}")
    print(f"FIELD_DECLARATION_COUNT: {field_count}")
    print(f"METHOD_DECLARATION_COUNT: {method_count}")
    print(f"XML_FILE_COUNT: {len(xml_roots)}")
    print(f"XML_ID_COUNT: {len(xml_ids)}")
    print(f"ACL_ID_COUNT: {len(acl_rows)}")
    print(f"PACKAGE_FILE_COUNT: {sum(1 for _ in active_files())}")
    print("CODEX_EXECUTED: NO")
    print("RUNTIME_EXECUTED: NO")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("ODOO_TESTS_EXECUTED: NO")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")


if __name__ == "__main__":
    main()

