#!/usr/bin/env python3
"""Deterministic source/static validation for FleetOne Component.

This validator deliberately does not claim Odoo runtime success. It checks the
source contracts that can be proven without starting Odoo/PostgreSQL.
"""

from __future__ import annotations

import ast
import csv
import io
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "docs" / "original_active_contract.json"

REQUIRED_DEPENDS = {
    "base", "mail", "fleet", "product", "uom", "stock", "maintenance",
    "fleetone_base", "fleetone_security", "fleetone_cost", "fleetone_vehicle",
}
FORBIDDEN_LATER_DEPENDS = {
    "fleetone_driver", "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory", "fleetone_fluid",
    "fleetone_fuel", "fleetone_transfer", "fleetone_supplies", "fleetone_purchase",
    "fleetone_tire", "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time", "fleetone_violation",
    "fleetone_tool_inventory", "fleetone_tool", "fleetone_contract", "fleetone_insurance",
    "fleetone_compliance", "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}
BROWSED_MODELS = {
    "fleetone.component.category", "fleetone.component.brand", "fleetone.component.model",
    "fleetone.component.template", "fleetone.component.registry", "fleetone.component.event",
    "fleetone.component.warranty", "fleetone.component.meter", "fleetone.component.attachment",
}
REQUIRED_MODELS = BROWSED_MODELS | {
    "fleet.vehicle", "stock.move", "maintenance.request", "res.config.settings",
    "fleetone.vehicle.component", "fleetone.vehicle.component.type",
    "fleetone.component.install.wizard", "fleetone.component.remove.wizard",
    "fleetone.component.replace.wizard",
}
REQUIRED_METHODS = {
    "fleetone.component.registry": {
        "action_set_in_stock", "_action_install_component", "_action_remove_component",
        "_action_replace_component", "action_mark_scrapped", "action_open_install_wizard",
        "action_open_remove_wizard", "action_open_replace_wizard", "action_view_events",
        "action_view_attachments", "action_view_meters", "action_new_meter_reading",
    },
    "fleetone.component.event": {"_apply_event_to_registry", "action_view_registry", "action_open_event"},
    "fleetone.component.meter": {"get_latest_value", "get_latest_reading", "action_open_reading"},
    "fleet.vehicle": {
        "action_view_installed_components", "action_view_all_related_components",
        "action_view_component_events", "action_view_component_meters", "action_view_component_attachments",
    },
}
REQUIRED_XML_IDS = {
    "menu_fleetone_component_root", "component_registry_menu_act", "component_event_menu_act",
    "component_meter_menu_act", "component_attachment_menu_act", "component_warranty_menu_act",
    "view_fleetone_component_registry_form", "view_fleetone_component_registry_list",
    "view_fleetone_component_registry_search", "action_fleetone_component_registry",
    "fleetone_component_fleet_vehicle_view_form_inherit",
    "view_component_install_wizard_form", "view_component_remove_wizard_form",
    "view_component_replace_wizard_form", "res_config_settings_view_form_fleetone_component",
}
FORBIDDEN_CODE_TOKENS = {
    "fleetone.repair.order", "fleetone.workshop.order", "fleetone.pm.schedule",
    "fleetone.tickler", "fleetone.recall", "fleetone.transfer", "fleetone.contract",
    "fleetone.cost.sheet", "fleetone.vehicle.master", "core247_",
}


def active_files(root: Path):
    return sorted(p for p in root.rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts))


def parse_manifest():
    path = ROOT / "__manifest__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    value = ast.literal_eval(tree.body[0].value)
    if not isinstance(value, dict):
        raise ValueError("Manifest is not a dictionary")
    return value


def python_inventory(errors):
    models = {}
    constraint_count = 0
    test_method_count = 0
    for path in active_files(ROOT):
        if path.suffix != ".py":
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if not rel.startswith("scripts/") and "_sql_constraints" in text:
            errors.append(f"legacy _sql_constraints remains: {rel}")
        if rel.startswith("models/"):
            for token in FORBIDDEN_CODE_TOKENS:
                if token in text:
                    errors.append(f"forbidden speculative/parallel model token {token!r}: {rel}")
        try:
            tree = ast.parse(text, filename=str(path))
        except Exception as exc:
            errors.append(f"Python parse error {rel}: {exc}")
            continue
        for node in tree.body:
            if not isinstance(node, ast.ClassDef):
                continue
            model_name = None
            inherits = []
            fields = set()
            methods = set()
            constraints = set()
            for stmt in node.body:
                if isinstance(stmt, ast.Assign):
                    for target in stmt.targets:
                        if not isinstance(target, ast.Name):
                            continue
                        if target.id == "_name" and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                            model_name = stmt.value.value
                        elif target.id == "_inherit":
                            val = stmt.value
                            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                                inherits = [val.value]
                            elif isinstance(val, (ast.List, ast.Tuple)):
                                inherits = [x.value for x in val.elts if isinstance(x, ast.Constant) and isinstance(x.value, str)]
                        if isinstance(stmt.value, ast.Call) and isinstance(stmt.value.func, ast.Attribute) and isinstance(stmt.value.func.value, ast.Name):
                            if stmt.value.func.value.id == "fields":
                                fields.add(target.id)
                            if stmt.value.func.value.id == "models" and stmt.value.func.attr == "Constraint":
                                constraints.add(target.id)
                                constraint_count += 1
                elif isinstance(stmt, ast.FunctionDef):
                    methods.add(stmt.name)
                    if rel.startswith("tests/") and stmt.name.startswith("test_"):
                        test_method_count += 1
            identity = model_name or (inherits[0] if len(inherits) == 1 else None)
            if identity:
                entry = models.setdefault(identity, {"fields": set(), "methods": set(), "constraints": set()})
                entry["fields"].update(fields)
                entry["methods"].update(methods)
                entry["constraints"].update(constraints)
    return models, constraint_count, test_method_count


def parse_xml(errors):
    xml_ids = []
    loaded_ids = []
    views = {model: set() for model in BROWSED_MODELS}
    manifest = parse_manifest()
    loaded_paths = set(manifest.get("data", [])) | set(manifest.get("demo", []))
    for path in active_files(ROOT):
        if path.suffix != ".xml":
            continue
        rel = path.relative_to(ROOT).as_posix()
        raw = path.read_text(encoding="utf-8")
        if raw.startswith("\ufeff") or raw.startswith("\n") or raw.startswith("\r"):
            errors.append(f"XML must start at byte zero without BOM/blank line: {rel}")
        if " attrs=" in raw or " states=" in raw or "<tree" in raw or "</tree>" in raw:
            errors.append(f"obsolete view syntax in {rel}")
        try:
            root = ET.fromstring(raw)
        except Exception as exc:
            errors.append(f"XML parse error {rel}: {exc}")
            continue
        # Odoo 19 search-view compatibility:
        # search-view <group> is a logical filter separator and must not
        # retain the old expand/string/name presentation attributes.
        for search_node in root.iter("search"):
            for group_node in search_node.iter("group"):
                if group_node.attrib:
                    errors.append(
                        f"Odoo 19 search <group> must not have attributes: "
                        f"{rel}: {dict(group_node.attrib)}"
                    )
        ids = [el.get("id") for el in root.iter() if el.get("id")]
        xml_ids.extend(ids)
        if rel in loaded_paths:
            loaded_ids.extend((rid, rel) for rid in ids)
        for rec in root.findall(".//record"):
            if rec.get("model") != "ir.ui.view":
                continue
            model_field = rec.find("field[@name='model']")
            arch_field = rec.find("field[@name='arch']")
            if model_field is None or arch_field is None:
                continue
            model = (model_field.text or "").strip()
            if model not in views:
                continue
            arch_children = list(arch_field)
            if arch_children:
                tag = arch_children[0].tag
                if tag in {"form", "list", "search"}:
                    views[model].add(tag)
    seen = {}
    for rid, rel in loaded_ids:
        if rid in seen:
            errors.append(f"duplicate loaded XML ID {rid}: {seen[rid]} and {rel}")
        else:
            seen[rid] = rel
    return set(xml_ids), views


def acl_ids(errors):
    ids = set()
    for path in active_files(ROOT):
        if path.suffix != ".csv":
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if text.startswith("\ufeff") or text.startswith("\n") or text.startswith("\r"):
            errors.append(f"CSV must start at byte zero without BOM/blank line: {rel}")
        try:
            rows = csv.DictReader(io.StringIO(text))
            for row in rows:
                if row.get("id"):
                    ids.add(row["id"])
                if row.get("group_id:id") == "base.group_user" and row.get("model_id:id", "").startswith("model_fleetone_component"):
                    errors.append(f"Component ACL may not grant generic base.group_user directly: {rel}:{row.get('id')}")
        except Exception as exc:
            errors.append(f"CSV parse error {rel}: {exc}")
    return ids


def main():
    errors = []
    for path in active_files(ROOT):
        rel = path.relative_to(ROOT)
        if any(part.startswith("0") for part in rel.parts):
            errors.append(f"backup basename/path starts with 0: {rel.as_posix()}")
        if path.name.endswith(".ssh"):
            errors.append(f"prompt/runtime shell artifact is not part of corrected addon: {rel.as_posix()}")
        if path.suffix in {".py", ".xml", ".csv", ".md", ".json"}:
            data = path.read_bytes()
            if data.startswith(b"\xef\xbb\xbf"):
                errors.append(f"UTF-8 BOM found: {rel.as_posix()}")
            if b"\r\n" in data:
                errors.append(f"CRLF found: {rel.as_posix()}")

    try:
        manifest = parse_manifest()
    except Exception as exc:
        errors.append(f"Manifest parse error: {exc}")
        manifest = {}

    depends = set(manifest.get("depends", []))
    if manifest.get("version") != "19.0.3.0.2":
        errors.append("manifest version must be 19.0.3.0.2")
    missing_depends = REQUIRED_DEPENDS - depends
    if missing_depends:
        errors.append(f"missing required dependencies: {sorted(missing_depends)}")
    forbidden_depends = FORBIDDEN_LATER_DEPENDS & depends
    if forbidden_depends:
        errors.append(f"reverse/later FleetOne dependencies: {sorted(forbidden_depends)}")
    if any(str(dep).startswith("core247") for dep in depends):
        errors.append("Core247 dependency is forbidden in standalone FleetOne")
    if manifest.get("installable") is not True or manifest.get("auto_install") is not False:
        errors.append("manifest installable/auto_install flags are not explicit enterprise values")

    loaded = list(manifest.get("data", [])) + list(manifest.get("demo", []))
    for rel in loaded:
        if not (ROOT / rel).is_file():
            errors.append(f"manifest path missing: {rel}")
    if "data/component_dogfooding_data.xml" in loaded:
        errors.append("dogfooding/sample business records must not load in production or demo from data/")

    models, constraint_count, test_method_count = python_inventory(errors)
    for model_name in REQUIRED_MODELS:
        if model_name not in models:
            errors.append(f"required model/extension missing: {model_name}")
    for model_name, methods in REQUIRED_METHODS.items():
        missing = methods - models.get(model_name, {}).get("methods", set())
        if missing:
            errors.append(f"required methods missing for {model_name}: {sorted(missing)}")
    if constraint_count < 8:
        errors.append(f"expected Odoo 19 models.Constraint coverage >= 8; found {constraint_count}")
    if test_method_count < 24:
        errors.append(f"meaningful Odoo test methods expected >= 24; found {test_method_count}")

    xml_ids, views = parse_xml(errors)
    missing_ids = REQUIRED_XML_IDS - xml_ids
    if missing_ids:
        errors.append(f"required XML IDs missing: {sorted(missing_ids)}")
    for model_name, types in views.items():
        missing = {"form", "list", "search"} - types
        if missing:
            errors.append(f"UI matrix incomplete for {model_name}: missing {sorted(missing)}")

    current_acl_ids = acl_ids(errors)
    if CONTRACT_PATH.is_file():
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        for model_name, original in contract["models"].items():
            current = models.get(model_name)
            if not current:
                errors.append(f"original model identity missing: {model_name}")
                continue
            missing_fields = set(original["fields"]) - current["fields"]
            missing_methods = set(original["methods"]) - current["methods"]
            if missing_fields:
                errors.append(f"original fields missing for {model_name}: {sorted(missing_fields)}")
            if missing_methods:
                errors.append(f"original methods missing for {model_name}: {sorted(missing_methods)}")
        missing_xml = set(contract["xml_ids"]) - xml_ids
        if missing_xml:
            errors.append(f"original XML IDs missing: {sorted(missing_xml)}")
        missing_acl = set(contract["acl_ids"]) - current_acl_ids
        if missing_acl:
            errors.append(f"original ACL IDs missing: {sorted(missing_acl)}")
    else:
        errors.append("original active contract evidence JSON missing")

    guardrail = ROOT / "docs" / "FLEETONE_COMPONENT_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md"
    if guardrail.is_file():
        text = guardrail.read_text(encoding="utf-8")
        for gate in ["HARD GATE 0", *[f"HARD GATE {i}" for i in range(1, 11)], *[f"HARD GATE {i}" for i in range(12, 16)]]:
            if gate not in text:
                errors.append(f"guardrail missing {gate}")
        if "Hard Gate 11 is intentionally not invented" not in text:
            errors.append("guardrail must preserve user's numbering gap at Gate 11")
    else:
        errors.append("Enterprise Development Guardrail missing")

    print("PROJECT_IDENTITY_PREFLIGHT:", "PASS" if not errors else "FAIL")
    print("BACKUP_BASENAME_GATE:", "PASS" if not any("starts with 0" in e for e in errors) else "FAIL")
    print("MANIFEST_DEPENDENCY_GATE:", "PASS" if not any("depend" in e.lower() for e in errors) else "FAIL")
    print("PYTHON_AST_GATE:", "PASS" if not any("Python parse" in e for e in errors) else "FAIL")
    print("ODOO19_MODELS_CONSTRAINT_GATE:", "PASS" if not any("_sql_constraints" in e or "models.Constraint" in e for e in errors) else "FAIL")
    print("XML_CSV_GATE:", "PASS" if not any("XML" in e or "CSV" in e for e in errors) else "FAIL")
    print("ODOO19_SEARCH_VIEW_GATE:", "PASS" if not any("search <group>" in e for e in errors) else "FAIL")
    print("ORIGINAL_ACTIVE_FEATURE_LOSS:", "NONE" if not any("original" in e.lower() for e in errors) else "DETECTED")
    print("TEST_METHOD_COUNT:", test_method_count)
    print("MODELS_CONSTRAINT_COUNT:", constraint_count)
    print("LEGACY_SQL_CONSTRAINTS_REMAINING:", 0 if not any("_sql_constraints" in e for e in errors) else "ERROR")
    if errors:
        print("\nVALIDATION ERRORS:")
        for error in errors:
            print("-", error)
        print("SOURCE_STATIC_VALIDATION: FAIL")
        print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: NO")
        return 1
    print("SOURCE_STATIC_VALIDATION: PASS")
    print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())




