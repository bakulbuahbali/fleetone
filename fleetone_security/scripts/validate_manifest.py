#!/usr/bin/env python3
"""Static source validator for FleetOne Security.

This validator intentionally does not import Odoo and does not run a database.
It proves source structure, preservation, Odoo-19 migration markers, manifest
integrity, and the user-defined source gates before Windows runtime testing.
"""

from __future__ import annotations

import ast
import csv
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ADDON = Path(__file__).resolve().parents[1]
INVENTORY = ADDON / "docs" / "FLEETONE_SECURITY_ORIGINAL_ACTIVE_INVENTORY.json"


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def parse_python_inventory():
    fields_by_model: dict[str, set[str]] = {}
    methods_by_model: dict[str, set[str]] = {}
    constraint_count = 0

    for path in sorted(ADDON.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            model_name = None
            model_inherit = None
            for stmt in node.body:
                if isinstance(stmt, ast.Assign):
                    for target in stmt.targets:
                        if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                            try:
                                value = ast.literal_eval(stmt.value)
                            except Exception:
                                value = None
                            if target.id == "_name":
                                model_name = value
                            else:
                                model_inherit = value
            identity = model_name or model_inherit or f"__class__:{node.name}"
            if isinstance(identity, list):
                identity = "|".join(identity)
            identity = str(identity)

            for stmt in node.body:
                if isinstance(stmt, ast.Assign):
                    for target in stmt.targets:
                        if not isinstance(target, ast.Name):
                            continue
                        value = stmt.value
                        if (
                            isinstance(value, ast.Call)
                            and isinstance(value.func, ast.Attribute)
                            and isinstance(value.func.value, ast.Name)
                            and value.func.value.id == "fields"
                        ):
                            fields_by_model.setdefault(identity, set()).add(target.id)
                        if (
                            isinstance(value, ast.Call)
                            and isinstance(value.func, ast.Attribute)
                            and isinstance(value.func.value, ast.Name)
                            and value.func.value.id == "models"
                            and value.func.attr == "Constraint"
                        ):
                            constraint_count += 1
                elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods_by_model.setdefault(identity, set()).add(stmt.name)
    return fields_by_model, methods_by_model, constraint_count


def collect_xml_ids():
    ids = set()
    for path in sorted(ADDON.rglob("*.xml")):
        root = ET.fromstring(path.read_text(encoding="utf-8-sig").lstrip())
        for element in root.iter():
            if element.get("id"):
                ids.add(element.get("id"))
    return ids


def collect_csv_ids():
    ids = set()
    for path in sorted(ADDON.rglob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = csv.DictReader(handle)
            if not rows.fieldnames:
                fail(f"CSV has no header: {path.relative_to(ADDON)}")
            for row in rows:
                if row.get("id"):
                    ids.add(row["id"])
    return ids


def main():
    if not INVENTORY.is_file():
        fail("Original active inventory is missing.")
    baseline = json.loads(INVENTORY.read_text(encoding="utf-8"))

    forbidden_artifacts = []
    for path in ADDON.rglob("*"):
        if any(part == ".git" for part in path.parts):
            forbidden_artifacts.append(str(path.relative_to(ADDON)))
        if path.name == "__pycache__" or path.suffix.lower() in {".pyc", ".pyo"}:
            forbidden_artifacts.append(str(path.relative_to(ADDON)))
        if path.is_file() and path.name.startswith("0"):
            forbidden_artifacts.append(str(path.relative_to(ADDON)))
    if forbidden_artifacts:
        fail(f"Forbidden artifacts/files found: {forbidden_artifacts}")

    manifest_path = ADDON / "__manifest__.py"
    manifest = ast.literal_eval(manifest_path.read_text(encoding="utf-8-sig"))
    if not isinstance(manifest, dict):
        fail("Manifest is not a dictionary.")
    if manifest.get("name") != "FleetOne Security":
        fail("Unexpected manifest name.")
    if manifest.get("version") != "19.0.2.1.0":
        fail("Unexpected manifest version.")
    if manifest.get("installable") is not True:
        fail("Addon must be installable.")
    if manifest.get("application") is not False:
        fail("Security must remain a supporting addon, not a second FleetOne app root.")

    dependencies = set(manifest.get("depends") or [])
    if "fleetone_base" not in dependencies:
        fail("fleetone_security must depend on fleetone_base.")
    later_fleetone = sorted(
        dep for dep in dependencies
        if dep.startswith("fleetone_") and dep != "fleetone_base"
    )
    if later_fleetone:
        fail(f"Later FleetOne dependencies found: {later_fleetone}")
    if any(dep.startswith("core247") for dep in dependencies):
        fail("Standalone FleetOne Security must not depend on Core247.")

    for rel in (manifest.get("data") or []) + (manifest.get("demo") or []):
        target = ADDON / rel
        if not target.is_file():
            fail(f"Manifest path is missing: {rel}")
        if target.name.startswith("0"):
            fail(f"Manifest loads a backup file: {rel}")

    fields_by_model, methods_by_model, constraint_count = parse_python_inventory()
    if constraint_count < 2:
        fail("Expected at least two Odoo 19 models.Constraint declarations.")

    all_python = "\n".join(
        p.read_text(encoding="utf-8-sig")
        for p in sorted((ADDON / "models").rglob("*.py"))
    )
    if "_sql_constraints" in all_python:
        fail("Legacy _sql_constraints remains in active Python.")
    if "groups_id" in all_python:
        fail("Legacy res.users groups_id API remains; Odoo 19 uses group_ids.")
    if "trans_implied_ids" in all_python:
        fail("Legacy trans_implied_ids compatibility branch remains.")
    if ".category_id" in all_python:
        fail("Legacy res.groups.category_id access remains.")

    missing_fields = {}
    for identity, expected in baseline["model_fields"].items():
        missing = sorted(set(expected) - fields_by_model.get(identity.split("|")[0], set()))
        if missing:
            missing_fields[identity] = missing
    if missing_fields:
        fail(f"Original active fields lost: {missing_fields}")

    missing_methods = {}
    for identity, expected in baseline["model_methods"].items():
        missing = sorted(set(expected) - methods_by_model.get(identity.split("|")[0], set()))
        if missing:
            missing_methods[identity] = missing
    if missing_methods:
        fail(f"Original active methods lost: {missing_methods}")

    xml_ids = collect_xml_ids()
    compatibility_xml_ids = {
        "module_category_fleetone_root",
        "module_category_fleetone_security",
    }
    missing_xml = sorted(
        set(baseline["xml_ids"]) - xml_ids - compatibility_xml_ids
    )
    if missing_xml:
        fail(f"Original XML IDs lost: {missing_xml}")

    csv_ids = collect_csv_ids()
    missing_csv = sorted(set(baseline["acl_ids"]) - csv_ids)
    if missing_csv:
        fail(f"Original ACL IDs lost: {missing_csv}")

    required_loaded = {
        "security/fleetone_groups.xml",
        "security/ir.model.access.csv",
        "security/fleetone_rules.xml",
        "views/security_role_views.xml",
        "views/security_access_review_views.xml",
        "views/security_audit_log_views.xml",
        "views/menu_security.xml",
    }
    loaded = set(manifest.get("data") or [])
    if not required_loaded.issubset(loaded):
        fail(f"Required security/UI files are not manifest-loaded: {sorted(required_loaded - loaded)}")

    required_view_ids = {
        "view_fleetone_security_role_list",
        "view_fleetone_security_role_form",
        "view_fleetone_security_role_search",
        "view_fleetone_security_access_review_list",
        "view_fleetone_security_access_review_form",
        "view_fleetone_security_access_review_search",
        "view_fleetone_security_audit_log_list",
        "view_fleetone_security_audit_log_form",
        "view_fleetone_security_audit_log_search",
        "view_fleetone_security_role_line_list",
        "view_fleetone_security_role_line_form",
        "view_fleetone_security_role_line_search",
        "view_fleetone_security_access_review_line_list",
        "view_fleetone_security_access_review_line_form",
        "view_fleetone_security_access_review_line_search",
    }
    missing_views = sorted(required_view_ids - xml_ids)
    if missing_views:
        fail(f"Enterprise view/search coverage is incomplete: {missing_views}")


    required_docs = {
        "README.md",
        "SECURITY.md",
        "CHANGELOG.md",
        "CODEX_REPORT.md",
        "docs/FLEETONE_SECURITY_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
        "docs/FLEETONE_SECURITY_FULL_STRUCTURAL_INVENTORY.md",
        "docs/FLEETONE_SECURITY_FEATURE_PRESERVATION_MATRIX.md",
        "docs/FLEETONE_SECURITY_FLEETWISE_PARITY_MATRIX.md",
        "docs/FLEETONE_SECURITY_UI_UX_MATRIX.md",
        "docs/FLEETONE_SECURITY_ENTERPRISE_COMPLETENESS_MATRIX.md",
        "docs/FLEETONE_SECURITY_DOWNSTREAM_CONTRACT_MATRIX.md",
    }
    missing_docs = sorted(rel for rel in required_docs if not (ADDON / rel).is_file())
    if missing_docs:
        fail(f"Required enterprise evidence is missing: {missing_docs}")

    if manifest.get("post_init_hook") != "post_init_hook":
        fail("Historical FleetOne Security category XML-ID compatibility hook is missing.")
    hook_source = (ADDON / "hooks.py").read_text(encoding="utf-8-sig")
    for legacy_xmlid in (
        "fleetone_security.module_category_fleetone_root",
        "fleetone_security.module_category_fleetone_security",
    ):
        if legacy_xmlid not in hook_source:
            fail(f"Historical category XML-ID alias missing from post-init hook: {legacy_xmlid}")

    groups_path = ADDON / "security" / "fleetone_groups.xml"
    groups_root = ET.fromstring(groups_path.read_text(encoding="utf-8-sig").lstrip())
    forbidden_implied = []
    for record in groups_root.findall(".//record"):
        if record.get("model") != "res.groups":
            continue
        for field in record.findall("field"):
            if field.get("name") != "implied_ids":
                continue
            payload = " ".join(
                filter(None, [field.get("ref"), field.get("eval"), field.text])
            )
            if "base.group_system" in payload:
                forbidden_implied.append(record.get("id") or "<anonymous-group>")
    if forbidden_implied:
        fail(
            "FleetOne Security groups must not automatically imply Odoo Settings "
            f"Administrator: {sorted(forbidden_implied)}"
        )

    print("FLEETONE_SECURITY_SOURCE_STATIC_VALIDATION: PASS")
    print("ORIGINAL_ACTIVE_FEATURE_PRESERVATION: PASS")
    print("ODOO19_GROUP_IDS_GATE: PASS")
    print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
    print("SECURITY_BACKEND_BOUNDARY_GATE: PASS")
    print("FORM_LIST_SEARCH_COVERAGE_GATE: PASS")
    print("DEPENDENCY_DIRECTION_GATE: PASS")
    print("ZERO_PREFIX_BACKUP_GATE: PASS")
    print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")
    print("RUNTIME_EXECUTED: NO")


if __name__ == "__main__":
    main()

