#!/usr/bin/env python3
"""FleetOne whole-stack static contract gate v3.3.

Purpose
-------
Validate the actual FleetOne source tree as one static contract without
treating validator scripts or invented navigation labels as production code.

Corrections from v3.2
---------------------
1. Validator scripts under any scripts/ directory are excluded from the
   production Python syntax gate. An old/broken validator must not make the
   FleetOne application source fail.
2. The previous hard-coded canonical navigation LABEL gate is removed.
   Navigation is validated from the XML actually present in the source:
   menu XMLIDs, parent/action references, duplicate IDs, and dependency
   direction.
3. Odoo-generated ir.model XMLIDs are still recognized.
4. Backup files/directories beginning with a digit remain excluded.
"""
from __future__ import annotations

import ast
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

BACKUP_RE = re.compile(r"^\d")
TOKEN_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")

REF_ATTRS = {
    "action", "parent", "groups", "ref", "view_id", "search_view_id",
    "form_view_id", "tree_view_id", "kanban_view_id", "calendar_view_id",
    "graph_view_id", "pivot_view_id", "cohort_view_id", "gantt_view_id",
}

# Only attributes whose values are actually XMLID references are inspected.
# "groups" may contain several XMLIDs separated by comma/whitespace.
XMLID_ATTRS = {
    "action", "parent", "groups", "ref", "view_id", "search_view_id",
    "form_view_id", "tree_view_id", "kanban_view_id", "calendar_view_id",
    "graph_view_id", "pivot_view_id", "cohort_view_id", "gantt_view_id",
}


def is_backup_path(path: Path) -> bool:
    """True for digit-prefixed backup artifacts anywhere below an addon."""
    return any(BACKUP_RE.match(part) for part in path.parts)


def is_validator_path(path: Path) -> bool:
    """True for validation tooling, not application source."""
    parts = {part.lower() for part in path.parts}
    return "scripts" in parts or "_phase" in parts or ".codex" in parts


def addon_dirs():
    return sorted(
        p for p in ROOT.iterdir()
        if p.is_dir()
        and p.name.startswith("fleetone_")
        and not BACKUP_RE.match(p.name)
    )


ADDONS = addon_dirs()


def read_manifest(addon: Path) -> dict:
    path = addon / "__manifest__.py"
    if not path.is_file():
        return {}
    return ast.literal_eval(path.read_text(encoding="utf-8-sig"))


def production_python_files(addon: Path):
    result = []
    for path in addon.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        if is_backup_path(path):
            continue
        if is_validator_path(path):
            continue
        result.append(path)
    return sorted(result)


def effective_xml_files(addon: Path):
    """Manifest-declared XML plus security CSV exclusion.

    Only XML explicitly loaded by the addon manifest is part of the
    effective application contract. This avoids making stale/unloaded
    artifacts a false gate.
    """
    manifest = read_manifest(addon)
    seen = set()
    result = []

    for rel in list(manifest.get("data", [])) + list(manifest.get("demo", [])):
        path = (addon / Path(rel)).resolve()
        if (
            path.suffix.lower() == ".xml"
            and path.is_file()
            and not is_backup_path(path)
            and not is_validator_path(path)
            and path not in seen
        ):
            seen.add(path)
            result.append(path)

    return result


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
            if attr not in XMLID_ATTRS:
                continue

            tokens = (
                re.split(r"[,\s]+", value.strip())
                if attr == "groups"
                else [value.strip()]
            )

            for token in tokens:
                if "." in token and TOKEN_RE.match(token):
                    yield token, f"attribute {attr}", elem.tag


def discover_odoo_model_xmlids(addon: Path):
    """Discover Odoo's automatic model XMLIDs from _name declarations."""
    generated = {}
    errors = []

    for path in production_python_files(addon):
        try:
            tree = ast.parse(
                path.read_text(encoding="utf-8-sig"),
                filename=str(path),
            )
        except SyntaxError as exc:
            errors.append(
                f"Python syntax error {path}: {exc}"
            )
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
    effective_files = []
    menus = []

    # ---------------------------------------------------------------
    # 1. Manifest + effective XML inventory
    # ---------------------------------------------------------------
    for addon in ADDONS:
        try:
            manifest = read_manifest(addon)
        except Exception as exc:
            errors.append(
                f"Manifest parse error {addon.name}: {exc}"
            )
            continue

        if not manifest:
            errors.append(
                f"Missing/empty manifest: {addon.name}"
            )
            continue

        manifests[addon.name] = manifest

        for path in effective_xml_files(addon):
            effective_files.append((addon.name, path))

            try:
                root = ET.parse(path).getroot()
            except ET.ParseError as exc:
                errors.append(
                    f"XML parse error {path}: {exc}"
                )
                continue

            for elem in root.iter():
                raw_id = elem.attrib.get("id")
                if raw_id:
                    explicit_xmlids[
                        f"{addon.name}.{raw_id}"
                    ].append((path, elem.tag))

                if elem.tag == "menuitem":
                    menus.append(
                        (addon.name, path, dict(elem.attrib))
                    )

    # ---------------------------------------------------------------
    # 2. Production Python syntax
    #
    # Deliberately excludes validator scripts. The validator is tooling;
    # it is not an Odoo application module and must not contaminate the
    # application's source gate.
    # ---------------------------------------------------------------
    python_files_checked = 0

    for addon in ADDONS:
        for path in production_python_files(addon):
            python_files_checked += 1
            try:
                source = path.read_text(encoding="utf-8-sig")
                ast.parse(source, filename=str(path))
                compile(source, str(path), "exec")
            except (SyntaxError, ValueError, TypeError) as exc:
                errors.append(
                    f"Python syntax/compile error {path}: {exc}"
                )

    # ---------------------------------------------------------------
    # 3. Generated model XMLIDs
    # ---------------------------------------------------------------
    for addon in ADDONS:
        generated, parse_errors = discover_odoo_model_xmlids(addon)
        generated_model_xmlids.update(generated)
        errors.extend(parse_errors)

    # ---------------------------------------------------------------
    # 4. Duplicate explicit XMLIDs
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
    # 5. XMLID dependency contract
    # ---------------------------------------------------------------
    for consumer, path in effective_files:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue

        declared_dependencies = set(
            manifests.get(consumer, {}).get("depends", [])
        )

        for value, reason, _tag in iter_xmlid_references(root):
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
    # 6. Actual menu contract
    #
    # No invented labels. We validate what the source really declares:
    #   - menu has an id
    #   - local parent/action exists
    #   - external provider is declared in depends
    # ---------------------------------------------------------------
    for consumer, path, attrs in menus:
        menu_id = attrs.get("id")
        if not menu_id:
            errors.append(
                f"menuitem without XML ID in {path}"
            )

        declared_dependencies = set(
            manifests.get(consumer, {}).get("depends", [])
        )

        for attr in ("action", "parent"):
            value = attrs.get(attr)
            if not value or "." not in value:
                continue

            menu_refs += 1
            provider, xmlid = split_xmlid(value)
            if not provider:
                continue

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
    # 7. Odoo 19 groups_id prohibition
    # ---------------------------------------------------------------
    forbidden_field_pattern = re.compile(
        r'<field\s+name=["\']groups_id["\']'
    )
    forbidden_menu_attribute_pattern = re.compile(
        r'<menuitem\b[^>]*\bgroups_id\s*='
    )

    for addon in ADDONS:
        for path in addon.rglob("*.xml"):
            if (
                is_backup_path(path)
                or is_validator_path(path)
                or not path.is_file()
            ):
                continue

            try:
                text = path.read_text(encoding="utf-8-sig")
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
    # 8. Report
    # ---------------------------------------------------------------
    status = "FAIL" if errors else "PASS"

    print(f"WHOLE-STACK STATIC GATE: {status}")
    print(f"ADDONS_SCANNED: {len(ADDONS)}")
    print(f"PRODUCTION_PYTHON_FILES_CHECKED: {python_files_checked}")
    print(f"XML_FILES_SCANNED: {len(effective_files)}")
    print(f"EXPLICIT_XML_IDS_INDEXED: {len(explicit_xmlids)}")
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
    print("VALIDATOR_ARTIFACTS_EXCLUDED_FROM_PRODUCTION_GATE: YES")
    print("INVENTED_CANONICAL_NAVIGATION_LABEL_GATE: NO")

    if errors:
        for error in errors:
            print(f" - {error}")

        print("SOURCE_STATIC_VALIDATION: FAIL")
        print("RUNTIME_EXECUTED: NO")
        return 1

    print("PRODUCTION PYTHON SYNTAX CONTRACT: PASS")
    print("LOCAL XML ID CONTRACT: PASS")
    print("ODOO-GENERATED MODEL XML ID CONTRACT: PASS")
    print("EXTERNAL DEPENDENCY CONTRACT: PASS")
    print("ACTUAL MENU ACTION/PARENT CONTRACT: PASS")
    print("ODOO 19 MENU CONTRACT: PASS")
    print("DUPLICATE XML ID CONTRACT: PASS")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print("RUNTIME_EXECUTED: NO")
    print("READY_FOR_WINDOWS_RUNTIME_GATE: YES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
