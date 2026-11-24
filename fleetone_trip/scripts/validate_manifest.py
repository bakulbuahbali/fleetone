



#!/usr/bin/env python3
"""Deterministic source guardrail for FleetOne Trip #27.

This validator intentionally does not import Odoo. It catches source classes of
failure before a real Odoo registry/view load, including the inline-relational
child-model field mismatch that was previously exposed during Assignment #26.
"""
from __future__ import annotations

import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "__manifest__.py"
POSTGRES_LIMIT = 63
LATER_ADDONS = {
    "fleetone_payroll_time", "fleetone_violation", "fleetone_tool_inventory",
    "fleetone_tool", "fleetone_contract", "fleetone_insurance",
    "fleetone_compliance", "fleetone_alerts", "fleetone_reporting",
    "fleetone_dashboard", "fleetone_integration", "fleetone_mobile",
    "fleetone_ai_predictive",
}
REQUIRED_SEARCH_MODELS = {
    "fleetone.trip", "fleetone.trip.route", "fleetone.trip.tag",
    "fleetone.trip.stop", "fleetone.trip.line", "fleetone.trip.expense",
    "fleetone.trip.inspection.template", "fleetone.trip.inspection",
    "fleetone.trip.event",
}
REQUIRED_DOCS = {
    "docs/FLEETONE_TRIP_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_TRIP_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_TRIP_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_TRIP_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_TRIP_UI_UX_MATRIX.md",
    "docs/FLEETONE_TRIP_SECURITY_MATRIX.md",
    "docs/FLEETONE_TRIP_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_TRIP_RUNTIME_TESTING.md",
}
TECH_FIELDS = {
    "id", "display_name", "create_uid", "create_date", "write_uid", "write_date",
    "__last_update",
}

failures: list[str] = []

def fail(msg: str) -> None:
    failures.append(msg)


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted(node.value)
        return f"{left}.{node.attr}" if left else node.attr
    return ""


def literal_str(node):
    try:
        value = ast.literal_eval(node)
    except Exception:
        return None
    return value if isinstance(value, str) else None


def model_table(model: str) -> str:
    return model.replace(".", "_")

# ---------------------------------------------------------------------------
# Files / manifest
# ---------------------------------------------------------------------------
all_files = [p for p in ROOT.rglob("*") if p.is_file()]
for p in all_files:
    if p.name and p.name[0].isdigit():
        fail(f"Digit-prefixed backup artifact is forbidden: {p.relative_to(ROOT)}")
    if p.suffix in {".pyc", ".pyo"} or "__pycache__" in p.parts:
        fail(f"Python cache artifact is forbidden: {p.relative_to(ROOT)}")

try:
    manifest = ast.literal_eval(ast.parse(MANIFEST.read_text(encoding="utf-8")).body[0].value)
except Exception as exc:
    fail(f"Manifest cannot be parsed as a literal dict: {exc}")
    manifest = {}

if manifest.get("version") != "19.0.2.4.0":
    fail(f"Unexpected manifest version: {manifest.get('version')!r}")
if not manifest.get("installable"):
    fail("Manifest must be installable")
deps = set(manifest.get("depends", []))
bad_later = sorted(deps & LATER_ADDONS)
if bad_later:
    fail(f"Later FleetOne dependency forbidden for addon #27: {bad_later}")
if any(str(d).startswith("core247") for d in deps):
    fail("Core247 dependency is forbidden in standalone FleetOne")
for rel in manifest.get("data", []):
    if not (ROOT / rel).is_file():
        fail(f"Manifest data file is missing: {rel}")

# ---------------------------------------------------------------------------
# Python model inventory and ORM safety
# ---------------------------------------------------------------------------
py_files = sorted(p for p in ROOT.rglob("*.py") if "scripts" not in p.parts)
model_fields: dict[str, set[str]] = defaultdict(set)
model_relations: dict[str, dict[str, str]] = defaultdict(dict)
model_methods: dict[str, set[str]] = defaultdict(set)
owned_models: set[str] = set()
transient_models: set[str] = set()
constraint_count = 0
identifier_count = 0
m2m_relations: list[str] = []
unsafe_mro_count = 0
legacy_sql_count = 0

for p in py_files:
    text = p.read_text(encoding="utf-8")
    if "_sql_constraints" in text:
        legacy_sql_count += text.count("_sql_constraints")
        fail(f"Legacy _sql_constraints is forbidden: {p.relative_to(ROOT)}")
    try:
        tree = ast.parse(text, filename=str(p))
    except SyntaxError as exc:
        fail(f"Python syntax error in {p.relative_to(ROOT)}:{exc.lineno}: {exc.msg}")
        continue
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        bases = [dotted(b) for b in cls.bases]
        orm_bases = [b for b in bases if b in {"models.Model", "models.TransientModel", "models.AbstractModel"}]
        if orm_bases and len(bases) > 1:
            unsafe_mro_count += 1
            fail(f"Unsafe ORM multiple inheritance in {p.relative_to(ROOT)}:{cls.lineno}: bases={bases}")
        name = None
        inherit = None
        for stmt in cls.body:
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                        value = literal_str(stmt.value)
                        if target.id == "_name": name = value
                        else: inherit = value
        effective = name or inherit
        if not effective:
            continue
        if name:
            if name in owned_models:
                fail(f"Duplicate owned model declaration: {name}")
            owned_models.add(name)
            if "models.TransientModel" in bases:
                transient_models.add(name)
            table = model_table(name)
            identifier_count += 1
            if len(table.encode()) > POSTGRES_LIMIT:
                fail(f"Auto table identifier exceeds {POSTGRES_LIMIT} bytes: {table}")
        for stmt in cls.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                model_methods[effective].add(stmt.name)
            if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name):
                continue
            attr = stmt.targets[0].id
            call = stmt.value
            if isinstance(call, ast.Call):
                fname = dotted(call.func)
                if fname.startswith("fields."):
                    model_fields[effective].add(attr)
                    if fname in {"fields.One2many", "fields.Many2one", "fields.Many2many"} and call.args:
                        comodel = literal_str(call.args[0])
                        if comodel:
                            model_relations[effective][attr] = comodel
                    if fname == "fields.Many2many":
                        relation = None
                        if len(call.args) > 1:
                            relation = literal_str(call.args[1])
                        for kw in call.keywords:
                            if kw.arg == "relation": relation = literal_str(kw.value)
                        if not relation:
                            fail(f"Many2many relation must be explicit for HG11: {p.relative_to(ROOT)}:{stmt.lineno} {effective}.{attr}")
                        else:
                            m2m_relations.append(relation)
                            identifier_count += 1
                            if len(relation.encode()) > POSTGRES_LIMIT:
                                fail(f"Many2many relation exceeds {POSTGRES_LIMIT} bytes: {relation}")
                        for kw in call.keywords:
                            if kw.arg in {"column1", "column2"}:
                                col = literal_str(kw.value)
                                if col:
                                    identifier_count += 1
                                    if len(col.encode()) > POSTGRES_LIMIT:
                                        fail(f"Many2many column exceeds {POSTGRES_LIMIT} bytes: {col}")
                elif fname == "models.Constraint":
                    constraint_count += 1
                    identifier_count += 1
                    if len(attr.encode()) > POSTGRES_LIMIT:
                        fail(f"Constraint attribute identifier exceeds {POSTGRES_LIMIT} bytes: {attr}")

if len(m2m_relations) != len(set(m2m_relations)):
    fail("Duplicate explicit Many2many relation name detected")

# ---------------------------------------------------------------------------
# XML syntax, IDs, Odoo19 grammar, search coverage, semantic inline fields
# ---------------------------------------------------------------------------
xml_files = sorted(ROOT.rglob("*.xml"))
xml_ids: list[str] = []
search_models: set[str] = set()
search_groups = 0
inline_containers = 0
inline_fields = 0
invalid_inline = 0
invalid_search_group_attrs = 0

for p in xml_files:
    try:
        tree = ET.parse(p)
    except ET.ParseError as exc:
        fail(f"XML parse error in {p.relative_to(ROOT)}: {exc}")
        continue
    root = tree.getroot()
    for el in root.iter():
        if "id" in el.attrib and el.tag in {"record", "menuitem", "template"}:
            xml_ids.append(el.attrib["id"])
        if el.tag == "tree":
            fail(f"Legacy <tree> view tag is forbidden in Odoo 19: {p.relative_to(ROOT)}")
        if "attrs" in el.attrib or "states" in el.attrib:
            fail(f"Legacy attrs/states modifier is forbidden in Odoo 19: {p.relative_to(ROOT)} tag={el.tag}")
    for rec in root.findall(".//record"):
        if rec.attrib.get("model") != "ir.ui.view":
            continue
        model_node = rec.find("./field[@name='model']")
        arch_node = rec.find("./field[@name='arch']")
        if model_node is None or arch_node is None or not model_node.text:
            continue
        view_model = model_node.text.strip()
        arch_children = list(arch_node)
        if not arch_children:
            continue
        arch = arch_children[0]
        if arch.tag == "search":
            search_models.add(view_model)
            for group in arch.iter("group"):
                search_groups += 1
                bad = sorted(set(group.attrib) & {"string", "name", "expand"})
                if bad:
                    invalid_search_group_attrs += 1
                    fail(f"Odoo 19 search-view <group> uses legacy/invalid attribute(s) {bad}: {p.relative_to(ROOT)} model={view_model}. Use plain <group>.")
        # direct fields and inline relational subviews
        for parent_field in arch.iter("field"):
            fname = parent_field.attrib.get("name")
            child_model = model_relations.get(view_model, {}).get(fname)
            if not child_model:
                continue
            nested_views = [c for c in list(parent_field) if c.tag in {"list", "form", "kanban"}]
            for nested in nested_views:
                inline_containers += 1
                available = model_fields.get(child_model, set()) | TECH_FIELDS
                for child_field in nested.iter("field"):
                    cname = child_field.attrib.get("name")
                    if not cname:
                        continue
                    inline_fields += 1
                    if cname not in available:
                        invalid_inline += 1
                        fail(f"Inline relational view field '{cname}' does not exist on owned child model '{child_model}': {p.relative_to(ROOT)}")
                # buttons inside inline views belong to child model
                for button in nested.iter("button"):
                    if button.attrib.get("type") != "object":
                        continue
                    method = button.attrib.get("name")
                    if method and child_model in owned_models and method not in model_methods.get(child_model, set()):
                        fail(f"Inline object button method '{method}' missing on child model '{child_model}': {p.relative_to(ROOT)}")
        # Semantic field/method contract for our owned and extension model code.
        # Nested relational views switch context to their child comodel. This
        # catches unknown parent fields as well as the Assignment-style child
        # field mismatch before Odoo compiles the view.
        def validate_arch_node(node, current_model):
            available = model_fields.get(current_model, set()) | TECH_FIELDS
            for child in list(node):
                if child.tag == "field":
                    cname = child.attrib.get("name")
                    if current_model in model_fields and cname and cname not in available:
                        fail(f"View field '{cname}' does not exist on source-known model '{current_model}': {p.relative_to(ROOT)}")
                    relation_model = model_relations.get(current_model, {}).get(cname)
                    nested = [c for c in list(child) if c.tag in {"list", "form", "kanban"}]
                    if relation_model and nested:
                        for nested_view in nested:
                            validate_arch_node(nested_view, relation_model)
                        # Other children under a relational field are view grammar, not parent fields.
                        continue
                if child.tag == "button" and child.attrib.get("type") == "object":
                    method = child.attrib.get("name")
                    if current_model in model_methods and method and method not in model_methods.get(current_model, set()):
                        fail(f"Object button method '{method}' missing on source-known model '{current_model}': {p.relative_to(ROOT)}")
                validate_arch_node(child, current_model)
        validate_arch_node(arch, view_model)

        # object buttons in top-level owned views
        if view_model in owned_models:
            # Ignore buttons under inline relational containers; checked above.
            nested_button_ids = set()
            for pf in arch.iter("field"):
                if model_relations.get(view_model, {}).get(pf.attrib.get("name")):
                    for child in list(pf):
                        for b in child.iter("button"):
                            nested_button_ids.add(id(b))
            for button in arch.iter("button"):
                if id(button) in nested_button_ids or button.attrib.get("type") != "object":
                    continue
                method = button.attrib.get("name")
                if method and method not in model_methods.get(view_model, set()):
                    fail(f"Object button method '{method}' missing on model '{view_model}': {p.relative_to(ROOT)}")

for xid, count in Counter(xml_ids).items():
    if count > 1:
        fail(f"Duplicate XML ID in addon: {xid} ({count} occurrences)")
missing_search = sorted(REQUIRED_SEARCH_MODELS - search_models)
if missing_search:
    fail(f"Required dedicated search views missing for models: {missing_search}")

# ---------------------------------------------------------------------------
# CSV / preservation / dependency text gates
# ---------------------------------------------------------------------------
csv_files = sorted(ROOT.rglob("*.csv"))
for p in csv_files:
    try:
        rows = list(csv.reader(p.open(encoding="utf-8", newline="")))
    except Exception as exc:
        fail(f"CSV parse error in {p.relative_to(ROOT)}: {exc}")
        continue
    if not rows or rows[0][:4] != ["id", "name", "model_id:id", "group_id:id"]:
        fail(f"Unexpected ACL CSV header: {p.relative_to(ROOT)}")

acl = (ROOT / "security/ir.model.access.csv").read_text(encoding="utf-8")
if "access_fleetone_trip_fleetone_trip" not in acl:
    fail("Historical Trip ACL XML ID was not preserved")
tracker = (ROOT / "models/tracker_unit_inherit.py").read_text(encoding="utf-8")
if not re.search(r"def\s+_prepare_trip_bridge_payload\s*\(", tracker):
    fail("Active Tracker Trip bridge method was not preserved")
for marker in [
    '"current_location_type": self.current_location_type',
    '"current_location_code": self.current_location_code',
    '"current_location_name": self.current_location_name',
]:
    if marker not in tracker:
        fail(f"Tracker Trip bridge payload contract missing: {marker}")

# Avoid forward executable references even if they are not manifest dependencies.
scan_dirs = ["models", "wizards", "views", "security", "data", "report"]
for dirname in scan_dirs:
    for p in (ROOT / dirname).rglob("*"):
        if not p.is_file() or p.suffix not in {".py", ".xml", ".csv"}:
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for later in LATER_ADDONS:
            if later in text:
                fail(f"Executable forward reference to later addon '{later}' forbidden: {p.relative_to(ROOT)}")

for rel in REQUIRED_DOCS:
    if not (ROOT / rel).is_file():
        fail(f"Required Hard Gate documentation missing: {rel}")
if (ROOT / "controllers").exists():
    fail("Public/tutorial controllers directory must not ship in corrected Trip addon")

# Prepared runtime tests are a coverage floor, not a completeness claim.
test_methods = 0
for p in (ROOT / "tests").glob("test_*.py") if (ROOT / "tests").exists() else []:
    try:
        tree = ast.parse(p.read_text(encoding="utf-8"))
        test_methods += sum(isinstance(n, ast.FunctionDef) and n.name.startswith("test_") for n in ast.walk(tree))
    except Exception as exc:
        fail(f"Test Python parse error {p.relative_to(ROOT)}: {exc}")
if test_methods < 20:
    fail(f"Prepared runtime acceptance test floor not met: {test_methods} < 20")

# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------
if failures:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    for item in failures:
        print(f"FAIL: {item}")
    sys.exit(1)

print("SOURCE_STATIC_VALIDATION: PASS")
print(f"VERSION: {manifest.get('version')}")
print(f"PYTHON_FILES_CHECKED: {len(py_files)}")
print(f"XML_FILES_CHECKED: {len(xml_files)}")
print(f"CSV_FILES_CHECKED: {len(csv_files)}")
print(f"OWNED_MODELS: {len(owned_models)}")
print(f"OWNED_TRANSIENT_MODELS: {len(transient_models)}")
print(f"SEARCH_VIEW_MODELS: {len(search_models)}")
print(f"ODOO19_SEARCH_GROUPS_CHECKED: {search_groups}")
print(f"ODOO19_INVALID_SEARCH_GROUP_ATTRS_REMAINING: {invalid_search_group_attrs}")
print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_containers}")
print(f"INLINE_RELATION_FIELDS_CHECKED: {inline_fields}")
print(f"INLINE_RELATION_INVALID_FIELDS_REMAINING: {invalid_inline}")
print(f"MANY2MANY_RELATIONS_CHECKED: {len(m2m_relations)}")
print(f"ODOO19_CONSTRAINTS_CHECKED: {constraint_count}")
print(f"DATABASE_IDENTIFIERS_CHECKED: {identifier_count}")
print(f"POSTGRES_IDENTIFIER_LIMIT_BYTES: {POSTGRES_LIMIT}")
print(f"LEGACY_SQL_CONSTRAINTS_REMAINING: {legacy_sql_count}")
print(f"UNSAFE_ORM_MULTIPLE_BASES_REMAINING: {unsafe_mro_count}")
print(f"XML_IDS: {len(xml_ids)}")
print(f"TEST_METHOD_COUNT: {test_methods}")
print("BACKUP_BASENAME_FILES: 0")
print("LATER_ADDON_DEPENDENCIES: 0")
print("CORE247_DEPENDENCY: 0")
print("TRACKER_TRIP_BRIDGE_PRESERVED: YES")
print("HISTORICAL_TRIP_ACL_ID_PRESERVED: YES")
print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
print("MOVE_READY: NOT_YET_CLAIMED")




