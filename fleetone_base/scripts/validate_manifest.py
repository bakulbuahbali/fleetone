#!/usr/bin/env python3
"""Deterministic source-only validator for FleetOne Base.

This intentionally does not import Odoo and does not claim runtime validity.
It protects the original-active preservation contract and Odoo 19 source rules
before the addon is installed on Windows.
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
ERRORS: list[str] = []

TEN_MASTERS = [
    "fleetone.class.code",
    "fleetone.cost.code",
    "fleetone.department",
    "fleetone.highway.tax.code",
    "fleetone.location",
    "fleetone.pm.group",
    "fleetone.price.level",
    "fleetone.tax.code",
    "fleetone.terms.code",
    "fleetone.unit.status",
]

REQUIRED_DOCS = [
    "README.md",
    "SECURITY.md",
    "CODEX_REPORT.md",
    "docs/FLEETONE_BASE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_BASE_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_BASE_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_BASE_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_BASE_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_BASE_UI_UX_MATRIX.md",
    "docs/FLEETONE_BASE_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_BASE_CHANGE_LOG.md",
    "docs/RUNTIME_TESTING.md",
]


def fail(message: str) -> None:
    ERRORS.append(message)


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        fail(f"UTF-8 BOM forbidden: {path.relative_to(ROOT)}")
    if b"\r\n" in raw:
        fail(f"CRLF forbidden; use LF: {path.relative_to(ROOT)}")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"Non UTF-8 text: {path.relative_to(ROOT)}: {exc}")
        return raw.decode("utf-8", errors="replace")


def production_text_files() -> list[Path]:
    paths = []
    for rel_root in ("models", "wizards", "controllers", "views", "security", "data", "demo"):
        base = ROOT / rel_root
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".py", ".xml", ".csv"}:
                paths.append(path)
    for name in ("__init__.py", "__manifest__.py"):
        path = ROOT / name
        if path.exists():
            paths.append(path)
    return sorted(set(paths))


def model_inventory() -> dict[str, dict[str, set[str]]]:
    result: dict[str, dict[str, set[str]]] = {}
    for path in sorted((ROOT / "models").rglob("*.py")) + sorted((ROOT / "wizards").rglob("*.py")):
        tree = ast.parse(read_text(path), filename=str(path))
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            model_name = None
            inherits: list[str] = []
            for item in node.body:
                if not isinstance(item, (ast.Assign, ast.AnnAssign)):
                    continue
                targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                for target in targets:
                    if not isinstance(target, ast.Name) or target.id not in {"_name", "_inherit"}:
                        continue
                    try:
                        value = ast.literal_eval(item.value)
                    except Exception:
                        continue
                    if target.id == "_name" and isinstance(value, str):
                        model_name = value
                    elif target.id == "_inherit":
                        if isinstance(value, str):
                            inherits = [value]
                        elif isinstance(value, (list, tuple)):
                            inherits = [x for x in value if isinstance(x, str)]
            keys = [model_name] if model_name else inherits
            for key in keys:
                if not key:
                    continue
                entry = result.setdefault(key, {"fields": set(), "methods": set(), "classes": set()})
                entry["classes"].add(node.name)
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        entry["methods"].add(item.name)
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
                                    entry["fields"].add(target.id)
    return result


def xml_ids_and_views() -> tuple[set[str], dict[str, set[str]]]:
    xml_ids: set[str] = set()
    views: dict[str, set[str]] = {}
    for path in ROOT.rglob("*.xml"):
        text = read_text(path)
        if text and not text.startswith("<?xml"):
            fail(f"XML declaration must be at byte zero: {path.relative_to(ROOT)}")
        try:
            doc = ET.fromstring(text)
        except ET.ParseError as exc:
            fail(f"XML parse error: {path.relative_to(ROOT)}: {exc}")
            continue
        for elem in doc.iter():
            xid = elem.get("id") if elem.tag in {"record", "menuitem", "template"} else None
            if xid:
                if xid in xml_ids:
                    fail(f"Duplicate XML ID inside addon: {xid}")
                xml_ids.add(xid)
        for rec in doc.iter("record"):
            if rec.get("model") != "ir.ui.view":
                continue
            model = ""
            arch = None
            for field in rec.findall("field"):
                if field.get("name") == "model":
                    model = (field.text or "").strip()
                elif field.get("name") == "arch":
                    arch = field
            if not model or arch is None:
                continue
            children = list(arch)
            if children and children[0].tag in {"form", "list", "search", "kanban", "pivot", "graph", "calendar"}:
                views.setdefault(model, set()).add(children[0].tag)
    return xml_ids, views


def validate_manifest() -> dict:
    path = ROOT / "__manifest__.py"
    try:
        manifest = ast.literal_eval(read_text(path))
    except Exception as exc:
        fail(f"Manifest parse error: {exc}")
        return {}
    if not isinstance(manifest, dict):
        fail("Manifest must be a Python dict.")
        return {}
    if manifest.get("name") != "FleetOne Base":
        fail(f"Unexpected manifest name: {manifest.get('name')!r}")
    if manifest.get("version") != "19.0.2.0.0":
        fail(f"Unexpected version: {manifest.get('version')!r}")
    if not manifest.get("installable") or not manifest.get("application"):
        fail("FleetOne Base must be installable and application=True.")
    deps = manifest.get("depends") or []
    if not isinstance(deps, list):
        fail("Manifest depends must be a list.")
        deps = []
    bad_deps = [d for d in deps if isinstance(d, str) and (d.startswith("fleetone_") or d.startswith("core247"))]
    if bad_deps:
        fail(f"Standalone Base cannot depend on FleetOne/Core247 addons: {bad_deps}")
    normal_data = manifest.get("data") or []
    if "data/fleetone_demo.xml" in normal_data:
        fail("Demo records must not be loaded as production data.")
    for key in ("data", "demo"):
        entries = manifest.get(key) or []
        if not isinstance(entries, list):
            fail(f"Manifest {key} must be a list.")
            continue
        for rel in entries:
            if Path(str(rel)).name.startswith("0"):
                fail(f"0-prefix backup referenced by manifest: {rel}")
            if not (ROOT / str(rel)).is_file():
                fail(f"Manifest path missing: {rel}")
    return manifest


def validate_cleanliness() -> None:
    for path in ROOT.rglob("*"):
        if path.name.startswith("0"):
            fail(f"0-prefix backup artifact is forbidden: {path.relative_to(ROOT)}")
        if path.name in {".git", "__pycache__"}:
            fail(f"Repository/cache artifact is forbidden: {path.relative_to(ROOT)}")
        if path.is_file() and path.suffix.lower() in {".pyc", ".pyo", ".log", ".tmp"}:
            fail(f"Generated artifact is forbidden: {path.relative_to(ROOT)}")
        if path.is_file() and path.parent == ROOT and path.suffix == ".ssh":
            fail(f"Root prompt/launcher must not ship inside addon: {path.name}")

    legacy_sql = "_sql_" + "constraints"
    for path in production_text_files():
        text = read_text(path)
        rel = path.relative_to(ROOT)
        if legacy_sql in text:
            fail(f"Legacy SQL constraint declaration remains: {rel}")
        if ":contentReference" in text:
            fail(f"Generated citation artifact remains: {rel}")
        if "core247" in text.lower():
            fail(f"Core247 coupling remains in production source: {rel}")
        if path.suffix == ".xml":
            if re.search(r"<tree\b", text):
                fail(f"Obsolete tree tag remains: {rel}")
            if "tree,form" in text:
                fail(f"Obsolete tree,form view mode remains: {rel}")
            if re.search(r"<group\b[^>]*\bname=[\"']groupby[\"']", text):
                fail(f"Invalid named search group remains: {rel}")
            if "${" in text:
                fail(f"Legacy mail-template expression remains: {rel}")


def validate_python_and_csv() -> None:
    constraint_count = 0
    for path in ROOT.rglob("*.py"):
        text = read_text(path)
        try:
            ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python parse error: {path.relative_to(ROOT)}: {exc}")
        if path.is_relative_to(ROOT / "models"):
            constraint_count += text.count("models.Constraint(")
    if constraint_count < 4:
        fail(f"Expected Odoo 19 models.Constraint protections; found only {constraint_count}.")

    for path in ROOT.rglob("*.csv"):
        text = read_text(path)
        rows = list(csv.reader(io.StringIO(text)))
        if not rows:
            fail(f"CSV empty: {path.relative_to(ROOT)}")
            continue
        if path.name == "ir.model.access.csv":
            expected = ["id", "name", "model_id:id", "group_id:id", "perm_read", "perm_write", "perm_create", "perm_unlink"]
            if rows[0] != expected:
                fail(f"ACL CSV header mismatch: {rows[0]!r}")
            ids = [row[0] for row in rows[1:] if row]
            if len(ids) != len(set(ids)):
                fail("Duplicate ACL external ID.")


def validate_contracts() -> None:
    inventory = model_inventory()
    xml_ids, views = xml_ids_and_views()
    for model in TEN_MASTERS:
        if model not in inventory:
            fail(f"Missing Base master model: {model}")
        need = {"form", "list", "search"}
        have = views.get(model, set())
        if not need.issubset(have):
            fail(f"Hard Gate UI coverage missing for {model}: need {sorted(need - have)}")

    required_models = {
        "fleet.vehicle",
        "res.partner",
        "res.company",
        "res.config.settings",
        "fleetone.audit.log",
        "fleetone.global.wizard",
        "fleetone.master.merge.wizard",
        "fleetone.highway.tax.monthly.rate",
    }
    for model in required_models:
        if model not in inventory:
            fail(f"Required model/extension missing: {model}")

    required_xml = {
        "menu_fleetone_root",
        "res_config_settings_view_form_fleetone",
        "fleet_vehicle_view_form_inherit_fleetone_base",
        "fleet_vehicle_view_tree_inherit_fleetone_base",
        "fleet_vehicle_view_search_inherit_fleetone_base",
        "view_partner_form_inherit_fleetone_base",
        "view_company_form_inherit_fleetone",
        "view_fleetone_highway_tax_code_form",
    }
    missing = required_xml - xml_ids
    if missing:
        fail(f"Required XML IDs missing: {sorted(missing)}")

    for rel in REQUIRED_DOCS:
        if not (ROOT / rel).is_file():
            fail(f"Required enterprise evidence missing: {rel}")

    tests = list((ROOT / "tests").glob("test_*.py")) if (ROOT / "tests").is_dir() else []
    if len(tests) < 4:
        fail("Meaningful test source missing; expected at least four test modules.")


def validate_status_report() -> None:
    report_path = ROOT / "CODEX_REPORT.md"
    if not report_path.exists():
        return
    report = read_text(report_path)
    expected = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15]
    for number in expected:
        if f"HARD_GATE_{number}: PASS" not in report:
            fail(f"CODEX_REPORT missing HARD_GATE_{number}: PASS")
    if "HARD_GATE_11:" in report:
        fail("Hard Gate 11 must not be invented.")
    required_markers = [
        "PROJECT_IDENTITY_PREFLIGHT: PASS",
        "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE",
        "LEGACY_SQL_CONSTRAINTS_REMAINING: 0",
        "CORE247_DEPENDENCY: FORBIDDEN",
        "CORE247_INTEGRATION: NOT_APPLICABLE",
        "RUNTIME_EXECUTED: NO",
        "WINDOWS_ODOO_INSTALL_VALIDATED: NO",
        "SOURCE_STATIC_VALIDATION: PASS",
        "SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES",
    ]
    for marker in required_markers:
        if marker not in report:
            fail(f"CODEX_REPORT missing marker: {marker}")
    for bad in ("RUNTIME_VALIDATED: YES", "MOVE_READY: YES", "PRODUCTION_RUNTIME_READY: YES"):
        if bad in report:
            fail(f"False runtime/finality claim forbidden: {bad}")


def main() -> int:
    validate_cleanliness()
    validate_manifest()
    validate_python_and_csv()
    validate_contracts()
    validate_status_report()
    if ERRORS:
        print("FLEETONE_BASE_SOURCE_VALIDATION: FAIL")
        for error in ERRORS:
            print(f"- {error}")
        return 1
    print("FLEETONE_BASE_SOURCE_VALIDATION: PASS")
    print("STANDALONE_CORE247_DEPENDENCY_GATE: PASS")
    print("ODOO19_SOURCE_SYNTAX_GATE: PASS")
    print("MASTER_FORM_LIST_SEARCH_GATE: PASS")
    print("ENTERPRISE_EVIDENCE_GATE: PASS")
    print("RUNTIME_EXECUTED: NO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
