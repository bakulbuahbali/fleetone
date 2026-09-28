#!/usr/bin/env python3
"""Static source gate for fleetone_maintenance_history.

This deliberately does not pretend to replace an Odoo registry/install test.
"""

from __future__ import annotations

import ast
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "__manifest__.py"

EXPECTED_MODELS = {
    "fleetone.maintenance.history",
    "fleetone.maintenance.history.job",
    "fleetone.maintenance.history.labor",
    "fleetone.maintenance.history.part",
    "fleetone.maintenance.history.saved.filter",
    "fleetone.maintenance.history.filter.wizard",
    "fleetone.maintenance.history.bulk.print.wizard",
}

REQUIRED_SEARCH_VIEW_MODELS = {
    "fleetone.maintenance.history",
    "fleetone.maintenance.history.job",
    "fleetone.maintenance.history.labor",
    "fleetone.maintenance.history.part",
    "fleetone.maintenance.history.saved.filter",
}

PG_IDENTIFIER_MAX_BYTES = 63
ODOO19_FORBIDDEN_SEARCH_GROUP_ATTRS = {"expand", "string", "name"}

LATER_ADDONS = {
    "fleetone_recall", "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract",
    "fleetone_insurance", "fleetone_compliance", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def load_manifest() -> dict:
    try:
        value = ast.literal_eval(MANIFEST.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"manifest cannot be parsed: {exc}")
    if not isinstance(value, dict):
        fail("manifest is not a dict")
    return value


def _literal_string(node):
    try:
        value = ast.literal_eval(node)
    except Exception:
        return None
    return value if isinstance(value, str) else None


def _orm_table_name(model_name: str) -> str:
    return model_name.replace(".", "_")


def _many2many_relation_name(call: ast.Call, owner_model: str | None):
    """Return (relation_name, explicit) for a literal Many2many declaration.

    Odoo auto-generates a relation table from the two model table names when
    `relation` is omitted. PostgreSQL identifiers are limited to 63 bytes, so
    long FleetOne model names must use an explicit short relation name.
    """
    if not call.args:
        return None, False
    comodel = _literal_string(call.args[0])
    if not comodel:
        return None, False

    relation = None
    if len(call.args) >= 2:
        relation = _literal_string(call.args[1])
    for keyword in call.keywords:
        if keyword.arg == "relation":
            relation = _literal_string(keyword.value)
            break
    if relation:
        return relation, True
    if not owner_model:
        return None, False

    tables = sorted((_orm_table_name(owner_model), _orm_table_name(comodel)))
    return f"{tables[0]}_{tables[1]}_rel", False


def python_gate() -> tuple[set[str], int]:
    model_names: set[str] = set()
    many2many_checked = 0
    for path in ROOT.rglob("*.py"):
        if path.name.startswith("0"):
            fail(f"backup basename leaked into corrected addon: {path.relative_to(ROOT)}")
        source = path.read_text(encoding="utf-8")
        legacy_sql_marker = "_sql" + "_constraints"
        if legacy_sql_marker in source:
            fail(f"legacy SQL-constraint declaration found in {path.relative_to(ROOT)}")
        forbidden_arch_marker = "core" + "247"
        if path.resolve() != Path(__file__).resolve() and forbidden_arch_marker in source.lower():
            fail(f"forbidden external-project reference found in {path.relative_to(ROOT)}")
        try:
            tree = ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")
        for class_node in (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)):
            base_names = {ast.unparse(base) for base in class_node.bases}
            orm_bases = {"models.Model", "models.TransientModel", "models.AbstractModel"}
            if base_names & orm_bases and len(class_node.bases) != 1:
                fail(
                    "Odoo ORM class mixes a non-ORM Python base and can break "
                    f"registry __bases__ setup: {path.relative_to(ROOT)}:"
                    f"{class_node.lineno} {class_node.name} bases={sorted(base_names)}"
                )

            owner_model = None
            for statement in class_node.body:
                if not isinstance(statement, (ast.Assign, ast.AnnAssign)):
                    continue
                targets = statement.targets if isinstance(statement, ast.Assign) else [statement.target]
                for target in targets:
                    if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                        candidate = _literal_string(statement.value)
                        if candidate:
                            if target.id == "_name" or owner_model is None:
                                owner_model = candidate

            for node in ast.walk(class_node):
                if not isinstance(node, ast.Call):
                    continue
                if not (
                    isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "fields"
                    and node.func.attr == "Many2many"
                ):
                    continue
                relation_name, explicit = _many2many_relation_name(node, owner_model)
                if not relation_name:
                    continue
                many2many_checked += 1
                relation_bytes = len(relation_name.encode("utf-8"))
                if relation_bytes > PG_IDENTIFIER_MAX_BYTES:
                    source_kind = "explicit" if explicit else "auto-generated"
                    fail(
                        f"Many2many {source_kind} relation table exceeds PostgreSQL "
                        f"{PG_IDENTIFIER_MAX_BYTES}-byte identifier limit: "
                        f"{path.relative_to(ROOT)}:{node.lineno} {relation_name!r} "
                        f"({relation_bytes} bytes). Use an explicit short relation name."
                    )

        for node in ast.walk(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    if isinstance(target, ast.Name) and target.id == "_name":
                        try:
                            name = ast.literal_eval(node.value)
                        except Exception:
                            continue
                        if isinstance(name, str) and name.startswith("fleetone.maintenance.history"):
                            model_names.add(name)
    missing = EXPECTED_MODELS - model_names
    if missing:
        fail(f"expected models missing: {sorted(missing)}")
    return model_names, many2many_checked


def xml_gate() -> tuple[set[str], int]:
    search_models: set[str] = set()
    search_groups_checked = 0
    for path in ROOT.rglob("*.xml"):
        if path.name.startswith("0"):
            fail(f"backup basename leaked into corrected addon: {path.relative_to(ROOT)}")
        try:
            tree = ET.parse(path)
        except ET.ParseError as exc:
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
        for record in tree.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model = None
            arch = None
            for field in record.findall("field"):
                if field.get("name") == "model":
                    model = (field.text or "").strip()
                elif field.get("name") == "arch":
                    arch = field
            search = arch.find("search") if arch is not None else None
            if model and search is not None:
                search_models.add(model)
                for group in search.iter("group"):
                    search_groups_checked += 1
                    forbidden = sorted(set(group.attrib) & ODOO19_FORBIDDEN_SEARCH_GROUP_ATTRS)
                    if forbidden:
                        fail(
                            "Odoo 19 search-view <group> uses legacy/invalid attribute(s) "
                            f"{forbidden}: {path.relative_to(ROOT)} view_model={model}. "
                            "Use a plain <group> and keep Group By behavior on child filters."
                        )
    missing = REQUIRED_SEARCH_VIEW_MODELS - search_models
    if missing:
        fail(f"mandatory search views missing for: {sorted(missing)}")
    return search_models, search_groups_checked


def manifest_gate(manifest: dict) -> None:
    if manifest.get("version") != "19.0.2.0.3":
        fail("unexpected module version")
    depends = set(manifest.get("depends", []))
    if "fleetone_repair" not in depends or "fleetone_workshop" not in depends:
        fail("direct Repair and Workshop dependencies are required")
    bad = depends & LATER_ADDONS
    if bad:
        fail(f"dependency points to later FleetOne addon(s): {sorted(bad)}")
    forbidden_arch_marker = "core" + "247"
    if any(dep.startswith(forbidden_arch_marker) for dep in depends):
        fail("external project dependency is forbidden")
    for rel in manifest.get("data", []) + manifest.get("demo", []):
        if not (ROOT / rel).is_file():
            fail(f"manifest references missing file: {rel}")


def csv_gate() -> None:
    path = ROOT / "security" / "ir.model.access.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) < 7:
        fail("ACL matrix is unexpectedly small")
    protected = {
        "model_fleetone_maintenance_history",
        "model_fleetone_maintenance_history_job",
        "model_fleetone_maintenance_history_labor",
        "model_fleetone_maintenance_history_part",
    }
    for row in rows:
        if row["model_id:id"] in protected:
            if any(row[key] != "0" for key in ("perm_write", "perm_create", "perm_unlink")):
                fail(f"protected history model gained mutation ACL: {row['id']}")


def docs_gate() -> None:
    required = [
        "docs/FLEETONE_MAINTENANCE_HISTORY_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
        "docs/FLEETONE_MAINTENANCE_HISTORY_ENTERPRISE_COMPLETENESS_MATRIX.md",
        "docs/FLEETONE_MAINTENANCE_HISTORY_FULL_STRUCTURAL_INVENTORY.md",
        "docs/FLEETONE_MAINTENANCE_HISTORY_UI_UX_MATRIX.md",
        "docs/FLEETONE_MAINTENANCE_HISTORY_FLEETWISE_PARITY.md",
        "docs/FLEETONE_MAINTENANCE_HISTORY_FEATURE_PRESERVATION_MATRIX.md",
        "docs/FLEETONE_MAINTENANCE_HISTORY_PREDECESSOR_INTEGRATION.md",
    ]
    for rel in required:
        if not (ROOT / rel).is_file():
            fail(f"required enterprise evidence missing: {rel}")


def main() -> None:
    manifest = load_manifest()
    manifest_gate(manifest)
    models, many2many_checked = python_gate()
    search_models, search_groups_checked = xml_gate()
    csv_gate()
    docs_gate()
    print(f"SOURCE_STATIC_VALIDATION: PASS")
    print(f"MODELS_DISCOVERED: {len(models)}")
    print(f"SEARCH_VIEW_MODELS: {len(search_models)}")
    print(f"ODOO19_SEARCH_GROUPS_CHECKED: {search_groups_checked}")
    print("ODOO19_INVALID_SEARCH_GROUP_ATTRS_REMAINING: 0")
    print(f"MANY2MANY_RELATIONS_CHECKED: {many2many_checked}")
    print(f"POSTGRES_IDENTIFIER_LIMIT_BYTES: {PG_IDENTIFIER_MAX_BYTES}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")


if __name__ == "__main__":
    main()

