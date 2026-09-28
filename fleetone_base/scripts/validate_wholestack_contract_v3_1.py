#!/usr/bin/env python3
"""FleetOne whole-stack static contract gate v3.1.

Closes v3.0's false failures for Odoo-generated ir.model XMLIDs.
Example: Python _name="fleetone.department" creates
fleetone_base.model_fleetone_department even when no XML <record> exists.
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
    if x.is_dir() and x.name.startswith("fleetone_")
    and not x.name.startswith("0")
)
REF_ATTRS = {
    "action", "parent", "groups", "ref", "view_id", "search_view_id",
    "form_view_id", "tree_view_id", "kanban_view_id", "calendar_view_id",
    "graph_view_id", "pivot_view_id", "cohort_view_id", "gantt_view_id",
    "activity_view_id",
}
TOKEN_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")


def manifest(addon):
    p = addon / "__manifest__.py"
    return ast.literal_eval(p.read_text(encoding="utf-8-sig")) if p.exists() else {}


def effective_xml(addon):
    m = manifest(addon)
    seen, result = set(), []
    for rel in list(m.get("data", [])) + list(m.get("demo", [])):
        p = (addon / Path(rel)).resolve()
        if p.suffix.lower() == ".xml" and p.is_file() and p not in seen:
            seen.add(p)
            result.append(p)
    return result


def python_files(addon):
    return sorted(
        p for p in addon.rglob("*.py")
        if "__pycache__" not in p.parts
        and not any(part.startswith("0") for part in p.parts)
    )


def split_ref(value):
    value = value.strip()
    if "." not in value:
        return None, value
    a, b = value.split(".", 1)
    return (a, b) if a and b and TOKEN_RE.match(value) else (None, value)


def refs(root):
    for e in root.iter():
        for attr, value in e.attrib.items():
            if attr not in REF_ATTRS:
                continue
            tokens = re.split(r"[,\s]+", value.strip()) if attr == "groups" else [value.strip()]
            for token in tokens:
                if "." in token and TOKEN_RE.match(token):
                    yield token, f"attribute {attr}"


def model_xmlids(addon):
    """Index Odoo's generated ir.model XMLIDs from Python _name declarations."""
    result, errors = {}, []
    for p in python_files(addon):
        try:
            tree = ast.parse(p.read_text(encoding="utf-8-sig"), filename=str(p))
        except SyntaxError as exc:
            errors.append(f"Python syntax error {p}: {exc}")
            continue
        for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
            for n in cls.body:
                if not isinstance(n, ast.Assign):
                    continue
                if not isinstance(n.value, ast.Constant) or not isinstance(n.value.value, str):
                    continue
                if any(isinstance(t, ast.Name) and t.id == "_name" for t in n.targets):
                    model = n.value.value
                    xid = f"{addon.name}.model_{model.replace('.', '_')}"
                    result[xid] = (p, model)
    return result, errors


def main():
    errors, manifests = [], {}
    xmlids = defaultdict(list)
    generated = {}
    menus, files = [], []

    for addon in ADDONS:
        try:
            m = manifest(addon)
        except Exception as exc:
            errors.append(f"Manifest parse error {addon.name}: {exc}")
            continue
        manifests[addon.name] = m
        for p in effective_xml(addon):
            files.append((addon.name, p))
            try:
                root = ET.parse(p).getroot()
            except ET.ParseError as exc:
                errors.append(f"XML parse error {p}: {exc}")
                continue
            for e in root.iter():
                if e.attrib.get("id"):
                    xmlids[f"{addon.name}.{e.attrib['id']}"].append((p, e.tag))
                if e.tag == "menuitem":
                    menus.append((addon.name, p, dict(e.attrib)))

    for addon in ADDONS:
        g, parse_errors = model_xmlids(addon)
        generated.update(g)
        errors.extend(parse_errors)

    for xid, locations in sorted(xmlids.items()):
        if len(locations) > 1:
            errors.append(
                f"duplicate XML ID {xid}: " +
                "; ".join(f"{p}<{tag}>" for p, tag in locations)
            )

    known = set(manifests)
    def exists(xid):
        return xid in xmlids or xid in generated

    local_count = external_count = generated_count = menu_count = 0

    for consumer, p in files:
        try:
            root = ET.parse(p).getroot()
        except ET.ParseError:
            continue
        declared = set(manifests.get(consumer, {}).get("depends", []))
        for value, reason in refs(root):
            provider, xid = split_ref(value)
            if not provider:
                continue
            fqid = f"{provider}.{xid}"
            if provider in known:
                local_count += 1
                if fqid in generated:
                    generated_count += 1
                elif fqid not in xmlids:
                    errors.append(f"unresolved local XMLID {fqid} in {p} ({reason})")
            else:
                external_count += 1
                if provider not in declared:
                    errors.append(
                        f"undeclared external XMLID {fqid} in {p} ({reason}); "
                        f"provider '{provider}' is not in {consumer} depends"
                    )

    for consumer, p, attrs in menus:
        declared = set(manifests.get(consumer, {}).get("depends", []))
        for attr in ("action", "parent"):
            value = attrs.get(attr)
            if not value or "." not in value:
                continue
            provider, xid = split_ref(value)
            if not provider:
                continue
            menu_count += 1
            fqid = f"{provider}.{xid}"
            if provider in known:
                if not exists(fqid):
                    errors.append(f"unresolved local menu {attr} {fqid} in {p}")
            elif provider not in declared:
                errors.append(
                    f"undeclared external menu {attr} {fqid} in {p}; "
                    f"provider '{provider}' missing from {consumer} depends"
                )

    # Canonical navigation contract, with legacy filename fallback.
    nav = ROOT / "fleetone_base" / "views" / "fleetone_navigation_contract.xml"
    legacy = ROOT / "fleetone_base" / "views" / "fleetone_menus.xml"
    if nav.exists():
        text = nav.read_text(encoding="utf-8-sig")
        expected = {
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
        for key, label in expected.items():
            if f'id="menu_fleetone_domain_{key}"' not in text:
                errors.append(f"canonical domain XMLID missing: menu_fleetone_domain_{key}")
            if f'name="{label}"' not in text:
                errors.append(f"canonical domain label missing: {label}")
    elif not legacy.exists():
        errors.append("canonical FleetOne navigation XML missing")

    for addon in ADDONS:
        for p in addon.rglob("*.xml"):
            if any(part.startswith("0") for part in p.parts):
                continue
            try:
                text = p.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                continue
            if re.search(r"<field\s+name=["']groups_id["']", text):
                errors.append(f"Odoo 19 forbidden ir.ui.menu field groups_id: {p}")
            if re.search(r"<menuitem\b[^>]*\bgroups_id\s*=", text):
                errors.append(f"Odoo 19 forbidden menu attribute groups_id: {p}")

    print("WHOLE-STACK STATIC GATE: " + ("FAIL" if errors else "PASS"))
    print(f"ADDONS_SCANNED: {len(ADDONS)}")
    print(f"XML_FILES_SCANNED: {len(files)}")
    print(f"EXPLICIT_XML_IDS_INDEXED: {len(xmlids)}")
    print(f"ODOO_GENERATED_MODEL_XMLIDS_INDEXED: {len(generated)}")
    print(f"LOCAL_XMLID_REFERENCES_CHECKED: {local_count}")
    print(f"ODOO_GENERATED_MODEL_XMLID_REFERENCES: {generated_count}")
    print(f"EXTERNAL_XMLID_REFERENCES_CHECKED: {external_count}")
    print(f"MENU_REFERENCE_CHECKED: {menu_count}")

    if errors:
        for e in errors:
            print(" -", e)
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
