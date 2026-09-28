#!/usr/bin/env python3
"""FleetOne whole-stack static contract gate v3.

Generic XMLID resolver:
- FleetOne-local XMLIDs must exist in the effective XML graph.
- External XMLIDs must come from a module declared in the consumer manifest.
- No one-off exception is made for fleet.fleet_vehicle_action.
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
    if x.is_dir() and x.name.startswith("fleetone_") and not x.name.startswith("0")
)

REF_ATTRS = {
    "action", "parent", "groups", "ref", "view_id", "search_view_id",
    "form_view_id", "tree_view_id", "kanban_view_id", "calendar_view_id",
    "graph_view_id", "pivot_view_id", "cohort_view_id", "gantt_view_id",
    "activity_view_id",
}
TOKEN_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")


def read_manifest(addon):
    path = addon / "__manifest__.py"
    if not path.exists():
        return {}
    return ast.literal_eval(path.read_text(encoding="utf-8-sig"))


def loaded_xml_files(addon):
    manifest = read_manifest(addon)
    seen = set()
    result = []
    for rel in list(manifest.get("data", [])) + list(manifest.get("demo", [])):
        path = addon / Path(rel)
        if path.suffix.lower() == ".xml" and path.is_file():
            path = path.resolve()
            if path not in seen:
                seen.add(path)
                result.append(path)
    return result


def split_xmlid(value):
    value = value.strip()
    if "." not in value:
        return None, value
    module, xmlid = value.split(".", 1)
    if not module or not xmlid or not TOKEN_RE.match(value):
        return None, value
    return module, xmlid


def references(root):
    for elem in root.iter():
        for attr, value in elem.attrib.items():
            if attr not in REF_ATTRS:
                continue
            value = value.strip()
            tokens = re.split(r"[,\s]+", value) if attr == "groups" else [value]
            for token in tokens:
                if "." in token and TOKEN_RE.match(token):
                    yield token, f"attribute {attr}"


def main():
    errors = []
    manifests = {}
    xmlids = defaultdict(list)
    menus = []
    files = []

    for addon in ADDONS:
        try:
            manifest = read_manifest(addon)
        except Exception as exc:
            errors.append(f"Manifest parse error {addon.name}: {exc}")
            continue
        manifests[addon.name] = manifest
        for path in loaded_xml_files(addon):
            files.append((addon.name, path))
            try:
                root = ET.parse(path).getroot()
            except ET.ParseError as exc:
                errors.append(f"XML parse error {path}: {exc}")
                continue

            for elem in root.iter():
                raw_id = elem.attrib.get("id")
                if raw_id:
                    xmlids[f"{addon.name}.{raw_id}"].append((path, elem.tag))
                if elem.tag == "menuitem":
                    menus.append((addon.name, path, dict(elem.attrib)))

    # Duplicate effective XMLIDs.
    for fqid, locations in sorted(xmlids.items()):
        if len(locations) > 1:
            errors.append(
                "duplicate XML ID "
                + fqid
                + ": "
                + "; ".join(f"{p}<{tag}>" for p, tag in locations)
            )

    known_modules = set(manifests)
    local_checked = 0
    external_checked = 0
    undeclared = []

    # Generic dependency-aware XMLID resolver.
    for consumer, path in files:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        declared = set(manifests.get(consumer, {}).get("depends", []))

        for value, reason in references(root):
            provider, xmlid = split_xmlid(value)
            if not provider:
                continue
            fqid = f"{provider}.{xmlid}"

            if provider in known_modules:
                local_checked += 1
                if fqid not in xmlids:
                    errors.append(
                        f"unresolved local XMLID {fqid} in {path} ({reason})"
                    )
            else:
                external_checked += 1
                if provider not in declared:
                    undeclared.append((consumer, path, fqid, reason))
                    errors.append(
                        f"undeclared external XMLID {fqid} in {path} "
                        f"({reason}); provider '{provider}' is not in "
                        f"{consumer} depends"
                    )

    # Explicit menu contract. It uses the same generic resolver; there is
    # intentionally no exception for fleet.fleet_vehicle_action.
    menu_checked = 0
    for consumer, path, attrs in menus:
        declared = set(manifests.get(consumer, {}).get("depends", []))
        for attr in ("action", "parent"):
            value = attrs.get(attr)
            if not value or "." not in value:
                continue
            provider, xmlid = split_xmlid(value)
            if not provider:
                continue
            menu_checked += 1
            fqid = f"{provider}.{xmlid}"
            if provider in known_modules:
                if fqid not in xmlids:
                    errors.append(
                        f"unresolved local menu {attr} {fqid} in {path}"
                    )
            elif provider not in declared:
                errors.append(
                    f"undeclared external menu {attr} {fqid} in {path}; "
                    f"provider '{provider}' missing from {consumer} depends"
                )

    base_menu = ROOT / "fleetone_base" / "views" / "fleetone_menus.xml"
    if not base_menu.exists():
        errors.append(f"missing base menu source: {base_menu}")
    else:
        text = base_menu.read_text(encoding="utf-8-sig")
        if 'id="menu_fleetone_root"' not in text:
            errors.append("missing FleetOne root menu XMLID menu_fleetone_root")

    print("WHOLE-STACK STATIC GATE: " + ("FAIL" if errors else "PASS"))
    print(f"ADDONS_SCANNED: {len(ADDONS)}")
    print(f"XML_FILES_SCANNED: {len(files)}")
    print(f"XML_IDS_INDEXED: {len(xmlids)}")
    print(f"LOCAL_XMLID_REFERENCES_CHECKED: {local_checked}")
    print(f"EXTERNAL_XMLID_REFERENCES_CHECKED: {external_checked}")
    print(f"EXTERNAL_UNDECLARED_REFERENCES: {len(undeclared)}")
    print(f"MENU_REFERENCE_CHECKED: {menu_checked}")

    if external_checked:
        print("EXTERNAL DEPENDENCY CONTRACT:")
        seen = set()
        for consumer, path in files:
            try:
                root = ET.parse(path).getroot()
            except ET.ParseError:
                continue
            declared = set(manifests.get(consumer, {}).get("depends", []))
            for value, _ in references(root):
                provider, xmlid = split_xmlid(value)
                if provider and provider not in known_modules:
                    key = (consumer, f"{provider}.{xmlid}")
                    if key not in seen:
                        seen.add(key)
                        print(
                            f" - {key[1]}: "
                            f"{'DECLARED' if provider in declared else 'UNDECLARED'} "
                            f"(consumer={consumer}, provider={provider})"
                        )

    if errors:
        for error in errors:
            print(f" - {error}")
        return 1

    print("LOCAL XML ID CONTRACT: PASS")
    print("EXTERNAL DEPENDENCY CONTRACT: PASS")
    print("MENU ACTION/PARENT CONTRACT: PASS")
    print("DUPLICATE XML ID CONTRACT: PASS")
    print("RUNTIME_EXECUTED: NO")
    print("SOURCE_STATIC_VALIDATION: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
