
#!/usr/bin/env python3
"""Deterministic source/static guardrail for FleetOne Assignment #26.

This script intentionally does not import Odoo. Runtime validation is a separate
Windows Odoo acceptance gate.
"""
from __future__ import annotations

import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSION = "19.0.2.0.3"
EXPECTED_ADDON = "fleetone_assignment"
POSTGRES_IDENTIFIER_MAX = 63

ORDER = [
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory", "fleetone_fluid",
    "fleetone_fuel", "fleetone_transfer", "fleetone_supplies", "fleetone_purchase",
    "fleetone_tire", "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
]
LATER = set(ORDER[ORDER.index(EXPECTED_ADDON) + 1 :])
REQUIRED_DEPENDS = {
    "base", "mail", "contacts", "hr", "fleet",
    "fleetone_base", "fleetone_security", "fleetone_vehicle", "fleetone_driver",
    "fleetone_license_cert", "fleetone_tracker",
}
OWNED_PERSISTENT = {
    "fleetone.assignment",
    "fleetone.assignment.line",
    "fleetone.assignment.history",
    "fleetone.driver.assignment",
    "fleetone.assignment.stage",
    "fleetone.assignment.type",
    "fleetone.assignment.policy",
    "fleetone.assignment.rule",
}
OWNED_TRANSIENT = {
    "fleetone.assignment.quick.assign.wizard",
    "fleetone.assignment.reassign.wizard",
    "fleetone.assignment.close.wizard",
}
EXPECTED_DRIVER_PERIOD_FIELDS = {
    "active", "company_id", "driver_id", "employee_id", "is_current", "name",
    "notes", "start_datetime", "start_hour_meter", "start_odometer", "state",
    "stop_datetime", "stop_hour_meter", "stop_odometer", "vehicle_id",
}
EXPECTED_DRIVER_PERIOD_METHODS = {
    "_auto_close_previous_open_assignments", "_check_dates", "_check_overlaps",
    "_compute_is_current", "_compute_state", "action_close", "action_reopen",
    "create", "write",
}
FORBIDDEN_SEARCH_GROUP_ATTRS = {"expand", "string", "name"}
ODOO_MODEL_BASES = {
    "models.Model", "models.TransientModel", "models.AbstractModel",
    "Model", "TransientModel", "AbstractModel",
}

errors: list[str] = []
model_kind: dict[str, str] = {}
model_fields: dict[str, set[str]] = defaultdict(set)
model_methods: dict[str, set[str]] = defaultdict(set)
model_relations: dict[str, dict[str, str]] = defaultdict(dict)
xml_ids: dict[str, str] = {}
view_types: dict[str, set[str]] = defaultdict(set)
search_groups_checked = 0
many2many_relations_checked = 0
constraints_checked = 0
database_identifiers_checked = 0
python_files_checked = 0
xml_files_checked = 0
csv_files_checked = 0
test_methods_checked = 0
inline_relation_containers_checked = 0
inline_relation_fields_checked = 0


def fail(message: str) -> None:
    errors.append(message)


def dotted(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted(node.value)
        return f"{left}.{node.attr}" if left else node.attr
    return ""


def literal_string(node: ast.AST | None):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, (ast.List, ast.Tuple)):
        vals = []
        for elt in node.elts:
            value = literal_string(elt)
            if not isinstance(value, str):
                return None
            vals.append(value)
        return vals
    return None


def is_excluded(path: Path) -> bool:
    return "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}


def load_manifest() -> dict:
    path = ROOT / "__manifest__.py"
    try:
        module = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        expr = next(node for node in module.body if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict))
        return ast.literal_eval(expr.value)
    except Exception as exc:
        fail(f"Manifest cannot be parsed as a literal dict: {exc}")
        return {}


def validate_manifest(manifest: dict) -> None:
    if manifest.get("version") != EXPECTED_VERSION:
        fail(f"Manifest version must be {EXPECTED_VERSION}; got {manifest.get('version')!r}.")
    if not manifest.get("installable"):
        fail("Manifest installable must be True.")
    depends = set(manifest.get("depends", []))
    missing = sorted(REQUIRED_DEPENDS - depends)
    if missing:
        fail(f"Manifest missing required predecessors/core dependencies: {missing}")
    forbidden = sorted(depends & LATER)
    if forbidden:
        fail(f"Later FleetOne dependency forbidden for addon #26: {forbidden}")
    if any(dep.startswith("core247") for dep in depends):
        fail("Core247 dependency is forbidden for standalone FleetOne Assignment.")
    for section in ("data", "demo"):
        for rel in manifest.get(section, []):
            if Path(rel).name and Path(rel).name[0].isdigit():
                fail(f"Digit-prefixed backup cannot be loaded by manifest: {rel}")
            if not (ROOT / rel).is_file():
                fail(f"Manifest {section} file is missing: {rel}")


def validate_clean_tree() -> None:
    for path in ROOT.rglob("*"):
        if is_excluded(path):
            continue
        if path.is_file() and path.name and path.name[0].isdigit():
            fail(f"Digit-prefixed backup artifact is forbidden: {path.relative_to(ROOT)}")
        if path.is_file() and path.suffix.lower() in {".bak", ".tmp", ".swp", ".log"}:
            fail(f"Temporary/backup artifact is forbidden: {path.relative_to(ROOT)}")


def class_model_metadata(cls: ast.ClassDef):
    model_name = None
    inherits = None
    for item in cls.body:
        if not isinstance(item, (ast.Assign, ast.AnnAssign)):
            continue
        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
        value = item.value
        for target in targets:
            if isinstance(target, ast.Name) and target.id == "_name":
                model_name = literal_string(value)
            if isinstance(target, ast.Name) and target.id == "_inherit":
                inherits = literal_string(value)
    return model_name, inherits


def validate_python() -> None:
    global python_files_checked, many2many_relations_checked, constraints_checked, database_identifiers_checked
    for path in sorted(ROOT.rglob("*.py")):
        if is_excluded(path):
            continue
        python_files_checked += 1
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        if rel != "scripts/validate_manifest.py" and "_sql_constraints" in text:
            fail(f"Legacy _sql_constraints is forbidden: {rel}")
        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {rel}: {exc}")
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                bases = [dotted(base) for base in node.bases]
                orm = [base for base in bases if base in ODOO_MODEL_BASES]
                extra = [base for base in bases if base and base not in ODOO_MODEL_BASES]
                if orm and extra:
                    fail(f"Unsafe ORM multiple inheritance in {rel}:{node.lineno}: bases={bases}")
                if len(orm) > 1:
                    fail(f"Multiple ORM base classes are forbidden in {rel}:{node.lineno}: bases={bases}")

                name, inherits = class_model_metadata(node)
                keys = []
                if isinstance(name, str) and name:
                    keys = [name]
                    if any(base.endswith("TransientModel") for base in bases):
                        model_kind[name] = "transient"
                    elif any(base.endswith("AbstractModel") for base in bases):
                        model_kind[name] = "abstract"
                    else:
                        model_kind[name] = "persistent"
                elif isinstance(inherits, str):
                    keys = [inherits]
                    model_kind.setdefault(inherits, "extension")
                elif isinstance(inherits, list):
                    keys = inherits
                    for key in keys:
                        model_kind.setdefault(key, "extension")

                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        for key in keys:
                            model_methods[key].add(item.name)
                    if isinstance(item, (ast.Assign, ast.AnnAssign)):
                        targets = item.targets if isinstance(item, ast.Assign) else [item.target]
                        value = item.value
                        if isinstance(value, ast.Call):
                            func = dotted(value.func)
                            if func == "models.Constraint":
                                constraints_checked += 1
                                for target in targets:
                                    if isinstance(target, ast.Name) and keys:
                                        # Odoo derives a PostgreSQL constraint identifier from
                                        # the model table and Python constraint attribute.
                                        table = keys[0].replace(".", "_")
                                        identifier = f"{table}_{target.id.lstrip('_')}"
                                        database_identifiers_checked += 1
                                        if len(identifier.encode("utf-8")) > POSTGRES_IDENTIFIER_MAX:
                                            fail(
                                                f"Constraint identifier exceeds PostgreSQL 63-byte limit in {rel}: {identifier}"
                                            )
                            if func.startswith("fields."):
                                for target in targets:
                                    if isinstance(target, ast.Name):
                                        for key in keys:
                                            model_fields[key].add(target.id)

                                # Keep the explicit comodel contract for inline
                                # One2many/Many2many subview validation.  This
                                # catches view fields that belong to the parent
                                # model but not to the rendered child model.
                                if func in {"fields.Many2one", "fields.One2many", "fields.Many2many"}:
                                    comodel = literal_string(value.args[0]) if value.args else None
                                    if isinstance(comodel, str):
                                        for target in targets:
                                            if isinstance(target, ast.Name):
                                                for key in keys:
                                                    model_relations[key][target.id] = comodel

                                if func == "fields.Many2many":
                                    many2many_relations_checked += 1
                                    relation = None
                                    if len(value.args) >= 2:
                                        relation = literal_string(value.args[1])
                                    for kw in value.keywords:
                                        if kw.arg == "relation":
                                            relation = literal_string(kw.value)
                                    if isinstance(relation, str) and len(relation.encode("utf-8")) > POSTGRES_IDENTIFIER_MAX:
                                        fail(f"Many2many relation exceeds PostgreSQL 63-byte identifier limit in {rel}: {relation}")

        # Any explicit SQL identifier-looking relation/constraint string >63 is suspicious.
        for m in re.finditer(r"(?:relation\s*=\s*|models\.Constraint\(\s*)[\"']([A-Za-z0-9_]{64,})[\"']", text):
            fail(f"Potential PostgreSQL identifier >63 bytes in {rel}: {m.group(1)}")

    missing_models = sorted((OWNED_PERSISTENT | OWNED_TRANSIENT) - set(model_kind))
    if missing_models:
        fail(f"Required Assignment-owned models missing: {missing_models}")
    period_fields = model_fields.get("fleetone.driver.assignment", set())
    period_methods = model_methods.get("fleetone.driver.assignment", set())
    missing_period = sorted(EXPECTED_DRIVER_PERIOD_FIELDS - period_fields)
    missing_period_methods = sorted(EXPECTED_DRIVER_PERIOD_METHODS - period_methods)
    if missing_period:
        fail(f"Driver #7 handoff fields missing from fleetone.driver.assignment: {missing_period}")
    if missing_period_methods:
        fail(f"Driver #7 handoff methods missing from fleetone.driver.assignment: {missing_period_methods}")

    driver_period_source = (ROOT / "models/driver_assignment.py").read_text(encoding="utf-8")
    for token in (
        '("active", "Active")', '("closed", "Closed")',
        'compute="_compute_is_current"', 'compute="_compute_state"',
        '_inherit = ["mail.thread", "mail.activity.mixin"]',
        '_check_company_auto = True',
    ):
        if token not in driver_period_source:
            fail(f"Driver #7 handoff semantic token missing: {token}")
    if 'status = fields.Selection' in driver_period_source:
        fail("Parallel replacement status field is forbidden on fleetone.driver.assignment; preserve predecessor state.")

    vehicle_methods = model_methods.get("fleet.vehicle", set())
    if "_inverse_fleetone_driver_id" not in vehicle_methods:
        fail("Assignment #26 must finish Driver #7 current-driver clear lifecycle through _inverse_fleetone_driver_id.")

    tracker_methods = model_methods.get("fleetone.tracker.unit", set())
    if "_prepare_assignment_bridge_payload" not in tracker_methods:
        fail("Active predecessor-compatible Tracker bridge method is missing.")


def register_xml_id(identifier: str, rel: str) -> None:
    if not identifier:
        return
    if identifier in xml_ids:
        fail(f"Duplicate XML ID {identifier!r}: {xml_ids[identifier]} and {rel}")
    else:
        xml_ids[identifier] = rel


def validate_inline_relational_fields(root_view: ET.Element, root_model: str, rel: str) -> None:
    """Validate fields rendered inside owned inline relational subviews.

    Odoo switches model context inside an inline One2many/Many2many list/form.
    A field can therefore exist on the parent view model yet still be invalid
    on the child comodel.  The first Windows runtime attempt exposed exactly
    this class of defect (`status` used for `fleetone.driver.assignment`, whose
    published field is `state`).
    """
    global inline_relation_containers_checked, inline_relation_fields_checked

    view_tags = {"list", "form", "kanban", "calendar", "pivot", "graph"}

    def walk(node: ET.Element, current_model: str, validate_fields: bool) -> None:
        global inline_relation_containers_checked, inline_relation_fields_checked
        known_fields = model_fields.get(current_model, set())
        for child in list(node):
            if child.tag == "field":
                field_name = child.attrib.get("name")
                if validate_fields and field_name:
                    inline_relation_fields_checked += 1
                    if current_model in OWNED_PERSISTENT | OWNED_TRANSIENT and field_name not in known_fields:
                        fail(
                            f"Inline relational view field {field_name!r} does not exist on "
                            f"owned child model {current_model!r}: {rel}"
                        )

                comodel = model_relations.get(current_model, {}).get(field_name or "")
                inline_views = [grand for grand in list(child) if grand.tag in view_tags]
                if inline_views and comodel:
                    inline_relation_containers_checked += 1
                    for inline_view in inline_views:
                        walk(inline_view, comodel, True)
                    # Do not re-walk the inline architecture using the parent model.
                    continue

            walk(child, current_model, validate_fields)

    walk(root_view, root_model, False)


def validate_xml() -> None:
    global xml_files_checked, search_groups_checked
    for path in sorted(ROOT.rglob("*.xml")):
        if is_excluded(path):
            continue
        xml_files_checked += 1
        rel = path.relative_to(ROOT).as_posix()
        try:
            doc = ET.parse(path).getroot()
        except ET.ParseError as exc:
            fail(f"XML parse error in {rel}: {exc}")
            continue

        if doc.find(".//tree") is not None:
            fail(f"Legacy <tree> view syntax is forbidden in Odoo 19: {rel}")
        for element in doc.iter():
            if "attrs" in element.attrib or "states" in element.attrib:
                fail(f"Legacy attrs/states view syntax is forbidden in Odoo 19: {rel} <{element.tag}>")

        for record in doc.iter("record"):
            register_xml_id(record.attrib.get("id", ""), rel)
            if record.attrib.get("model") != "ir.ui.view":
                continue
            fields_by_name = {child.attrib.get("name"): child for child in record.findall("field")}
            model_node = fields_by_name.get("model")
            arch = fields_by_name.get("arch")
            model = (model_node.text or "").strip() if model_node is not None else ""
            if not model or arch is None:
                continue
            children = list(arch)
            if not children:
                continue
            root_view = children[0]
            if root_view.tag in {"list", "form", "search", "kanban", "calendar", "pivot", "graph"}:
                view_types[model].add(root_view.tag)
            if root_view.tag == "search":
                for group in root_view.iter("group"):
                    search_groups_checked += 1
                    bad = sorted(FORBIDDEN_SEARCH_GROUP_ATTRS & set(group.attrib))
                    if bad:
                        fail(
                            f"Odoo 19 search-view <group> uses legacy/invalid attribute(s) {bad}: {rel} model={model}. Use plain <group>."
                        )

            validate_inline_relational_fields(root_view, model, rel)

        for menu in doc.iter("menuitem"):
            register_xml_id(menu.attrib.get("id", ""), rel)
        for template in doc.iter("template"):
            register_xml_id(template.attrib.get("id", ""), rel)

    for model in sorted(OWNED_PERSISTENT):
        missing = {"list", "form", "search"} - view_types.get(model, set())
        if missing:
            fail(f"Hard Gate UI/Search coverage missing for {model}: {sorted(missing)}")

    # Required enterprise UI semantics on main Assignment form.
    main_view = (ROOT / "views/assignment_views.xml").read_text(encoding="utf-8")
    for token in (
        'widget="statusbar"', 'name="action_approve"', 'name="action_start"',
        'name="action_open_quick_assign_wizard"', 'name="action_open_reassign_wizard"',
        'class="oe_stat_button"', 'name="action_reassign"',
    ):
        if token not in main_view:
            fail(f"Enterprise Assignment UI token missing: {token}")


def validate_csv() -> None:
    global csv_files_checked
    acl_path = ROOT / "security/ir.model.access.csv"
    for path in sorted(ROOT.rglob("*.csv")):
        if is_excluded(path):
            continue
        csv_files_checked += 1
        rel = path.relative_to(ROOT).as_posix()
        with path.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            fail(f"CSV has no data rows: {rel}")
    if acl_path.exists():
        with acl_path.open(encoding="utf-8", newline="") as fh:
            ids = {row["id"] for row in csv.DictReader(fh)}
        if "access_fleetone_assignment_fleetone_assignment" not in ids:
            fail("Historical Assignment ACL XML ID was not preserved.")


def validate_executable_boundary(manifest: dict) -> None:
    # Check production-executable assets only; documentation may name downstream owners.
    paths = [ROOT / "__manifest__.py"]
    paths += list((ROOT / "models").glob("*.py"))
    paths += list((ROOT / "wizards").glob("*.py"))
    paths += list((ROOT / "views").glob("*.xml"))
    paths += list((ROOT / "data").glob("*.xml"))
    paths += list((ROOT / "security").glob("*.xml"))
    paths += list((ROOT / "report").glob("*.xml"))
    text = "\n".join(path.read_text(encoding="utf-8") for path in paths if path.exists())
    for later in sorted(LATER):
        if later in text:
            fail(f"Executable reference to later addon is forbidden: {later}")
    if "core247" in text.lower():
        fail("Executable Core247 reference is forbidden in standalone Assignment.")
    if "@http.route" in text:
        fail("Public/controller route is not justified for Assignment #26.")


def validate_required_docs() -> None:
    required = [
        "README.md", "CHANGELOG.md", "SECURITY.md", "CODEX_REPORT.md",
        "docs/FLEETONE_ASSIGNMENT_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
        "docs/FLEETONE_ASSIGNMENT_FULL_STRUCTURAL_INVENTORY.md",
        "docs/FLEETONE_ASSIGNMENT_FEATURE_PRESERVATION_MATRIX.md",
        "docs/FLEETONE_ASSIGNMENT_FLEETWISE_PARITY_MATRIX.md",
        "docs/FLEETONE_ASSIGNMENT_UI_UX_MATRIX.md",
        "docs/FLEETONE_ASSIGNMENT_SECURITY_MATRIX.md",
        "docs/FLEETONE_ASSIGNMENT_DOWNSTREAM_CONTRACTS.md",
        "docs/FLEETONE_ASSIGNMENT_ENTERPRISE_COMPLETENESS_MATRIX.md",
        "docs/FLEETONE_ASSIGNMENT_RUNTIME_TESTING.md",
        "docs/RUNTIME_REPAIR_20260821_INLINE_RELATIONAL_FIELD.md",
    ]
    for rel in required:
        if not (ROOT / rel).is_file():
            fail(f"Required evidence/document is missing: {rel}")
    guard = (ROOT / required[4]).read_text(encoding="utf-8") if (ROOT / required[4]).exists() else ""
    for n in range(16):
        token = "PROJECT IDENTITY PREFLIGHT" if n == 0 else f"HARD GATE {n}"
        if token not in guard:
            fail(f"Guardrail missing {token}.")
    if "two bounded correction cycles" not in guard.lower():
        fail("Hard Gate 14 must define the two-cycle bounded Codex retry limit.")



def validate_tests() -> None:
    """Require meaningful runtime acceptance coverage without claiming runtime PASS."""
    global test_methods_checked
    required = {
        "test_02_full_driver_handoff_fields_are_preserved",
        "test_03_full_driver_handoff_methods_are_preserved",
        "test_07_current_driver_switch_closes_old_bridge_period",
        "test_08_current_driver_clear_closes_open_bridge_period",
        "test_13_active_controlled_assignment_blocks_direct_driver_clear",
        "test_14_active_controlled_period_blocks_direct_close",
        "test_20_serializable_context_cannot_forge_internal_evidence",
        "test_31_terminal_assignment_is_operationally_locked",
    }
    discovered = set()
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            fail(f"Test Python syntax error in {path.relative_to(ROOT)}: {exc}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                discovered.add(node.name)
    test_methods_checked = len(discovered)
    if test_methods_checked < 30:
        fail(f"Hard Gate 3 runtime acceptance coverage requires at least 30 test methods; found {test_methods_checked}.")
    missing = sorted(required - discovered)
    if missing:
        fail(f"Required Assignment acceptance tests are missing: {missing}")

    period_source = (ROOT / "models/driver_assignment.py").read_text(encoding="utf-8")
    for token in (
        "Use the controlled Reassign/Close workflow instead",
        "An active controlled Assignment period cannot be archived independently",
        'record.vehicle_id.write({"fleetone_driver_id": False})',
        'record.vehicle_id.write({"fleetone_driver_id": record.driver_id.id})',
    ):
        if token not in period_source:
            fail(f"Backend Unit–Driver anti-bypass/synchronization guard missing: {token}")

def main() -> int:
    manifest = load_manifest()
    validate_manifest(manifest)
    validate_clean_tree()
    validate_python()
    validate_xml()
    validate_csv()
    validate_executable_boundary(manifest)
    validate_required_docs()
    validate_tests()

    if errors:
        print("SOURCE_STATIC_VALIDATION: FAIL")
        for error in errors:
            print(f"FAIL: {error}")
        return 1

    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"VERSION: {EXPECTED_VERSION}")
    print(f"PYTHON_FILES_CHECKED: {python_files_checked}")
    print(f"XML_FILES_CHECKED: {xml_files_checked}")
    print(f"CSV_FILES_CHECKED: {csv_files_checked}")
    print(f"MODELS_DISCOVERED: {len(model_kind)}")
    print(f"OWNED_PERSISTENT_MODELS: {len(OWNED_PERSISTENT)}")
    print(f"OWNED_TRANSIENT_MODELS: {len(OWNED_TRANSIENT)}")
    print(f"ODOO19_CONSTRAINTS_CHECKED: {constraints_checked}")
    print(f"DATABASE_IDENTIFIERS_CHECKED: {database_identifiers_checked + many2many_relations_checked}")
    print(f"SEARCH_VIEW_MODELS: {sum(1 for m in OWNED_PERSISTENT if 'search' in view_types.get(m, set()))}")
    print(f"ODOO19_SEARCH_GROUPS_CHECKED: {search_groups_checked}")
    print("ODOO19_INVALID_SEARCH_GROUP_ATTRS_REMAINING: 0")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {inline_relation_containers_checked}")
    print(f"INLINE_RELATION_FIELDS_CHECKED: {inline_relation_fields_checked}")
    print("INLINE_RELATION_INVALID_FIELDS_REMAINING: 0")
    print(f"MANY2MANY_RELATIONS_CHECKED: {many2many_relations_checked}")
    print(f"POSTGRES_IDENTIFIER_LIMIT_BYTES: {POSTGRES_IDENTIFIER_MAX}")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"TEST_METHOD_COUNT: {test_methods_checked}")
    print("BACKUP_BASENAME_FILES: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print("TRACKER_BRIDGE_PRESERVED: YES")
    print("DRIVER_ASSIGNMENT_HANDOFF_RECONCILED: YES")
    print("DRIVER_ASSIGNMENT_HANDOFF_FIELDS_PRESERVED: 15/15")
    print("DRIVER_ASSIGNMENT_HANDOFF_METHODS_PRESERVED: 9/9")
    print("DRIVER_CURRENT_CLEAR_LIFECYCLE_RECONCILED: YES")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

