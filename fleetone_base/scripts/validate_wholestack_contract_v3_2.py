#!/usr/bin/env python3
"""FleetOne whole-stack static contract gate v3.2.

v3.2 is a syntax-safe correction of v3.1.
It also treats Odoo-generated ir.model XMLIDs as valid local model IDs.
"""
from __future__ import annotations

import ast
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADDONS = sorted(
    x for x in ROOT.iterdir()
    if x.is_dir()
    and x.name.startswith("fleetone_")
    and not x.name.startswith("0")
)

REF_ATTRS = {
    "action", "parent", "groups", "ref", "view_id", "search_view_id",
    "form_view_id", "tree_view_id", "kanban_view_id", "calendar_view_id",
    "graph_view_id", "pivot_view_id", "cohort_view_id", "gantt_view_id",
}
TOKEN_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")


def read_manifest(addon: Path) -> dict:
    path = addon / "__manifest__.py"
    if not path.exists():
        return {}
    return ast.literal_eval(path.read_text(encoding="utf-8-sig"))


def effective_xml_files(addon: Path):
    manifest = read_manifest(addon)
    seen = set()
    result = []

    for rel in list(manifest.get("data", [])) + list(manifest.get("demo", [])):
        path = (addon / Path(rel)).resolve()
        if path.suffix.lower() == ".xml" and path.is_file() and path not in seen:
            seen.add(path)
            result.append(path)

    return result


def python_files(addon: Path):
    return sorted(
        p for p in addon.rglob("*.py")
        if "__pycache__" not in p.parts
        and not any(part.startswith("0") for part in p.parts)
    )


def split_xmlid(value: str):
    value = value.strip()
    if "." not in value:
        return None, value

    module, xmlid = value.split(".", 1)
    if not module or not xmlid or not TOKEN_RE.match(value):
        return None, value

    return module, xmlid


def iter_xmlid_references(root: ET.Element):
    for elem in root.iter():
        for attr, value in elem.attrib.items():
            if attr not in REF_ATTRS:
                continue

            if attr == "groups":
                tokens = re.split(r"[,\s]+", value.strip())
            else:
                tokens = [value.strip()]

            for token in tokens:
                if "." in token and TOKEN_RE.match(token):
                    yield token, f"attribute {attr}"


def discover_odoo_model_xmlids(addon: Path):
    """Odoo-generated ir.model XMLIDs from Python _name declarations."""
    generated = {}
    errors = []

    for path in python_files(addon):
        try:
            tree = ast.parse(
                path.read_text(encoding="utf-8-sig"),
                filename=str(path),
            )
        except SyntaxError as exc:
            errors.append(f"Python syntax error {path}: {exc}")
            continue

        for cls in tree.body:
            if not isinstance(cls, ast.ClassDef):
                continue

            for node in cls.body:
                if not isinstance(node, ast.Assign):
                    continue

                if not isinstance(node.value, ast.Constant):
                    continue

                if not isinstance(node.value.value, str):
                    continue

                has_name_assignment = any(
                    isinstance(target, ast.Name)
                    and target.id == "_name"
                    for target in node.targets
                )

                if not has_name_assignment:
                    continue

                model_name = node.value.value
                generated_xmlid = (
                    f"{addon.name}.model_{model_name.replace('.', '_')}"
                )
                generated[generated_xmlid] = (path, model_name)

    return generated, errors


def main():
    errors = []
    manifests = {}
    explicit_xmlids = defaultdict(list)
    generated_model_xmlids = {}
    menus = []
    effective_files = []

    # ---------------------------------------------------------------
    # 1. Read manifests and effective XML.
    # ---------------------------------------------------------------
    for addon in ADDONS:
        try:
            manifest = read_manifest(addon)
        except Exception as exc:
            errors.append(f"Manifest parse error {addon.name}: {exc}")
            continue

        if not manifest:
            errors.append(f"Missing/empty manifest: {addon.name}")
            continue

        manifests[addon.name] = manifest

        for path in effective_xml_files(addon):
            effective_files.append((addon.name, path))

            try:
                root = ET.parse(path).getroot()
            except ET.ParseError as exc:
                errors.append(f"XML parse error {path}: {exc}")
                continue

            for elem in root.iter():
                raw_id = elem.attrib.get("id")
                if raw_id:
                    explicit_xmlids[f"{addon.name}.{raw_id}"].append(
                        (path, elem.tag)
                    )

                if elem.tag == "menuitem":
                    menus.append(
                        (addon.name, path, dict(elem.attrib))
                    )

    # ---------------------------------------------------------------
    # 2. Discover Odoo-generated ir.model XMLIDs.
    # ---------------------------------------------------------------
    for addon in ADDONS:
        generated, parse_errors = discover_odoo_model_xmlids(addon)
        generated_model_xmlids.update(generated)
        errors.extend(parse_errors)

    # ---------------------------------------------------------------
    # 3. Duplicate explicit XMLIDs.
    # ---------------------------------------------------------------
    for xmlid, locations in sorted(explicit_xmlids.items()):
        if len(locations) > 1:
            errors.append(
                f"duplicate XML ID {xmlid}: "
                + "; ".join(
                    f"{path}<{tag}>"
                    for path, tag in locations
                )
            )

    known_modules = set(manifests)

    def xmlid_exists(xmlid: str) -> bool:
        return (
            xmlid in explicit_xmlids
            or xmlid in generated_model_xmlids
        )

    local_refs = 0
    generated_refs = 0
    external_refs = 0
    menu_refs = 0

    # ---------------------------------------------------------------
    # 4. Dependency-aware XMLID resolution.
    # ---------------------------------------------------------------
    for consumer, path in effective_files:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue

        declared_dependencies = set(
            manifests.get(consumer, {}).get("depends", [])
        )

        for value, reason in iter_xmlid_references(root):
            provider, xmlid = split_xmlid(value)

            if not provider:
                continue

            qualified = f"{provider}.{xmlid}"

            if provider in known_modules:
                local_refs += 1

                if qualified in generated_model_xmlids:
                    generated_refs += 1
                elif qualified not in explicit_xmlids:
                    errors.append(
                        f"unresolved local XMLID {qualified} "
                        f"in {path} ({reason})"
                    )
            else:
                external_refs += 1

                if provider not in declared_dependencies:
                    errors.append(
                        f"undeclared external XMLID {qualified} "
                        f"in {path} ({reason}); "
                        f"provider '{provider}' is not in "
                        f"{consumer} depends"
                    )

    # ---------------------------------------------------------------
    # 5. Menu parent/action resolution.
    # ---------------------------------------------------------------
    for consumer, path, attrs in menus:
        declared_dependencies = set(
            manifests.get(consumer, {}).get("depends", [])
        )

        for attr in ("action", "parent"):
            value = attrs.get(attr)

            if not value or "." not in value:
                continue

            provider, xmlid = split_xmlid(value)

            if not provider:
                continue

            menu_refs += 1
            qualified = f"{provider}.{xmlid}"

            if provider in known_modules:
                if not xmlid_exists(qualified):
                    errors.append(
                        f"unresolved local menu {attr} "
                        f"{qualified} in {path}"
                    )
            elif provider not in declared_dependencies:
                errors.append(
                    f"undeclared external menu {attr} "
                    f"{qualified} in {path}; "
                    f"provider '{provider}' missing from "
                    f"{consumer} depends"
                )

    # ---------------------------------------------------------------
    # 6. Canonical FleetOne navigation.
    # ---------------------------------------------------------------
    canonical_navigation = (
        ROOT
        / "fleetone_base"
        / "views"
        / "fleetone_navigation_contract.xml"
    )

    legacy_navigation = (
        ROOT
        / "fleetone_base"
        / "views"
        / "fleetone_menus.xml"
    )

    if canonical_navigation.exists():
        navigation_text = canonical_navigation.read_text(
            encoding="utf-8-sig"
        )

        expected_domains = {
            "master": "FleetOne Master",
            "maintenance": "Repair & Maintenance",
            "fluid": "Tire & Fluid",
            "operations": "Fleet Operations",
            "cost": "Cost & Expense",
            "compliance": "Compliance & Insurance",
            "tools": "Tools & Inventory",
            "analytics": "Fleet Analytics",
            "admin": "Administration & Integration",
        }

        for key, label in expected_domains.items():
            expected_id = f"menu_fleetone_domain_{key}"

            if f'id="{expected_id}"' not in navigation_text:
                errors.append(
                    f"canonical domain XMLID missing: {expected_id}"
                )

            if f'name="{label}"' not in navigation_text:
                errors.append(
                    f"canonical domain label missing: {label}"
                )

    elif not legacy_navigation.exists():
        errors.append(
            "canonical FleetOne navigation XML missing"
        )

    # ---------------------------------------------------------------
    # 7. Odoo 19 menu groups_id guard.
    #
    # IMPORTANT: use single-quoted Python strings here so the regex
    # itself cannot break Python parsing.
    # ---------------------------------------------------------------
    forbidden_field_pattern = re.compile(
        r'<field\s+name=["\']groups_id["\']'
    )

    forbidden_menu_attribute_pattern = re.compile(
        r'<menuitem\b[^>]*\bgroups_id\s*='
    )

    for addon in ADDONS:
        for path in addon.rglob("*.xml"):
            if any(part.startswith("0") for part in path.parts):
                continue

            try:
                text = path.read_text(
                    encoding="utf-8-sig"
                )
            except UnicodeDecodeError:
                continue

            if forbidden_field_pattern.search(text):
                errors.append(
                    "Odoo 19 forbidden ir.ui.menu field "
                    f"groups_id: {path}"
                )

            if forbidden_menu_attribute_pattern.search(text):
                errors.append(
                    "Odoo 19 forbidden menu attribute "
                    f"groups_id: {path}"
                )

    # ---------------------------------------------------------------
    # 8. Deterministic report.
    # ---------------------------------------------------------------
    status = "FAIL" if errors else "PASS"

    print(f"WHOLE-STACK STATIC GATE: {status}")
    print(f"ADDONS_SCANNED: {len(ADDONS)}")
    print(f"XML_FILES_SCANNED: {len(effective_files)}")
    print(
        "EXPLICIT_XML_IDS_INDEXED: "
        f"{len(explicit_xmlids)}"
    )
    print(
        "ODOO_GENERATED_MODEL_XMLIDS_INDEXED: "
        f"{len(generated_model_xmlids)}"
    )
    print(
        "LOCAL_XMLID_REFERENCES_CHECKED: "
        f"{local_refs}"
    )
    print(
        "ODOO_GENERATED_MODEL_XMLID_REFERENCES: "
        f"{generated_refs}"
    )
    print(
        "EXTERNAL_XMLID_REFERENCES_CHECKED: "
        f"{external_refs}"
    )
    print(
        "MENU_REFERENCE_CHECKED: "
        f"{menu_refs}"
    )

    if errors:
        for error in errors:
            print(f" - {error}")

        print("SOURCE_STATIC_VALIDATION: FAIL")
        print("RUNTIME_EXECUTED: NO")
        return 1

    print("LOCAL XML ID CONTRACT: PASS")
    print("ODOO-GENERATED MODEL XML ID CONTRACT: PASS")
    print("EXTERNAL DEPENDENCY CONTRACT: PASS")
    print("MENU ACTION/PARENT CONTRACT: PASS")
    print("ODOO 19 MENU CONTRACT: PASS")
    print("DUPLICATE XML ID CONTRACT: PASS")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print("RUNTIME_EXECUTED: NO")
    print("READY_FOR_WINDOWS_RUNTIME_GATE: YES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
