#!/usr/bin/env python3
"""FleetOne whole-stack static contract gate."""
from __future__ import annotations
import ast, sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADDONS = sorted(
    p for p in ROOT.iterdir()
    if p.is_dir() and p.name.startswith("fleetone_") and not p.name.startswith("0")
)

EXPECTED = {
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

def read_manifest(addon):
    path = addon / "__manifest__.py"
    if not path.exists():
        return {}
    return ast.literal_eval(path.read_text(encoding="utf-8"))

def loaded_xml_files(addon):
    manifest = read_manifest(addon)
    result = []
    for rel in list(manifest.get("data", [])) + list(manifest.get("demo", [])):
        p = addon / Path(rel)
        if p.suffix == ".xml" and p.is_file():
            result.append(p)
    return result

def main():
    errors = []
    xmlids = defaultdict(list)
    actions = {}
    menus = []
    effective_xml = []

    for addon in ADDONS:
        try:
            manifest = read_manifest(addon)
        except Exception as exc:
            errors.append(f"Manifest parse error {addon.name}: {exc}")
            continue

        for rel in list(manifest.get("data", [])) + list(manifest.get("demo", [])):
            if not (addon / rel).is_file():
                errors.append(f"Manifest path missing: {addon.name}/{rel}")

        for xml in loaded_xml_files(addon):
            effective_xml.append((addon, xml))
            try:
                root = ET.parse(xml).getroot()
            except Exception as exc:
                errors.append(f"XML parse error {xml}: {exc}")
                continue

            for e in root.iter():
                xid = e.attrib.get("id")
                if xid:
                    xmlids[f"{addon.name}.{xid}"].append(str(xml))

                model = e.attrib.get("model", "")
                if e.tag == "record" and model.startswith("ir.actions."):
                    actions[f"{addon.name}.{xid}"] = model

                if e.tag == "menuitem":
                    menus.append((addon.name, e, str(xml)))

    for xid, paths in xmlids.items():
        if len(paths) > 1:
            errors.append(f"duplicate loaded XML ID {xid}: {paths}")

    nav = ROOT / "fleetone_base/views/fleetone_navigation_contract.xml"
    if not nav.exists():
        errors.append("canonical navigation XML missing")
    else:
        try:
            nav_root = ET.parse(nav).getroot()
            found = {
                e.attrib.get("id"): e.attrib.get("name")
                for e in nav_root.iter()
                if e.tag == "menuitem" and e.attrib.get("id")
            }
            for key, label in EXPECTED.items():
                xid = f"menu_fleetone_domain_{key}"
                if found.get(xid) != label:
                    errors.append(
                        f"canonical domain missing/mismatch: {label} "
                        f"(id={xid!r}, found={found.get(xid)!r})"
                    )
        except Exception as exc:
            errors.append(f"canonical navigation XML parse error: {exc}")

    canonical = {
        f"fleetone_base.menu_fleetone_domain_{key}" for key in EXPECTED
    }

    for addon, e, src in menus:
        action = e.attrib.get("action")
        parent = e.attrib.get("parent")

        if parent:
            key = parent if "." in parent else f"{addon}.{parent}"
            if key not in xmlids and key not in canonical:
                errors.append(f"unresolved menu parent {parent} in {src}")

        if action:
            key = action if "." in action else f"{addon}.{action}"
            if key not in actions:
                errors.append(f"unresolved menu action {action} in {src}")

    for addon, xml in effective_xml:
        try:
            root = ET.parse(xml).getroot()
        except Exception:
            continue
        for e in root.iter():
            if e.tag == "menuitem" and "groups_id" in e.attrib:
                errors.append(f"Odoo 19 forbidden menu attribute groups_id: {xml}")

    if errors:
        print("WHOLE-STACK STATIC GATE: FAIL")
        for e in errors:
            print(" -", e)
        return 1

    print("WHOLE-STACK STATIC GATE: PASS")
    print("A Navigation Tree: 9 canonical domains")
    print("B Effective manifest XML graph: PASS")
    print("C XML ID / parent / menu-action reference scan: PASS")
    print("D Odoo 19 menu contract: PASS")
    print("Windows Odoo runtime acceptance: NOT RUN")
    return 0

if __name__ == "__main__":
    sys.exit(main())
