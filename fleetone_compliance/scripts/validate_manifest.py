#!/usr/bin/env python3
"""Deterministic source/static guardrail for FleetOne Compliance #34.

The validator proves source contracts only. It deliberately does not claim that
Odoo registry loading, database schema creation, ACL enforcement, cron execution,
QWeb rendering, or the prepared Odoo test suite has run successfully.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import re
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
AUTHORITATIVE = Path("/mnt/data/fleetone(20260825-235753).md")
VERSION = "19.0.2.0.0"
ADDON = "fleetone_compliance"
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

PERSISTENT = {
    "fleetone.compliance.category",
    "fleetone.compliance.requirement",
    "fleetone.compliance.checklist",
    "fleetone.compliance.task",
    "fleetone.compliance.audit",
    "fleetone.compliance.audit.line",
    "fleetone.compliance.violation",
    "fleetone.compliance.incident",
    "fleetone.compliance.policy",
    "fleetone.compliance.certification",
    "fleetone.compliance.event",
}
TRANSIENT = {
    "fleetone.compliance.assign.requirements.wizard",
    "fleetone.compliance.schedule.audit.wizard",
    "fleetone.compliance.bulk.update.wizard",
    "fleetone.compliance.import.template.wizard",
    "fleetone.compliance.reason.wizard",
}
EXTENSION_MODELS = {
    "fleet.vehicle",
    "fleetone.driver",
    "hr.employee",
    "fleetone.tracker.unit",
    "fleetone.contract",
    "fleetone.insurance.policy",
    "fleetone.repair.order",
    "res.config.settings",
}
BRIDGE_KEYS = {
    "tracker_unit_id",
    "vehicle_id",
    "company_id",
    "status",
    "tracker_enabled",
    "history_count",
    "current_location_id",
}
HISTORICAL_ACL = "access_fleetone_compliance_fleetone_compliance"

REQUIRED_ROOT_FILES = {
    ".codex",
    "README.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "CODEX_REPORT.md",
    "LICENSE",
}
REQUIRED_DOCS = {
    "FLEETONE_COMPLIANCE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "FLEETONE_COMPLIANCE_FULL_STRUCTURAL_INVENTORY.md",
    "FLEETONE_COMPLIANCE_FEATURE_PRESERVATION_MATRIX.md",
    "FLEETONE_COMPLIANCE_FLEETWISE_PARITY_MATRIX.md",
    "FLEETONE_COMPLIANCE_UI_UX_MATRIX.md",
    "FLEETONE_COMPLIANCE_SECURITY_MATRIX.md",
    "FLEETONE_COMPLIANCE_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "FLEETONE_COMPLIANCE_RUNTIME_TESTING.md",
    "FLEETONE_COMPLIANCE_DOWNSTREAM_CONTRACTS.md",
    "FLEETONE_COMPLIANCE_SOURCE_RECONCILIATION.md",
}
SYSTEM_FIELDS = {
    "id", "display_name", "create_date", "write_date", "create_uid", "write_uid",
    "__last_update",
}


def fail(message: str) -> None:
    print("SOURCE_STATIC_VALIDATION: FAIL")
    print(f"FAIL: {message}")
    raise SystemExit(1)


def sha256(path: Path) -> str:
    if not path.is_file():
        return "UNAVAILABLE"
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted_name(node.value)
        return f"{left}.{node.attr}" if left else node.attr
    return ""


def literal_string_assignment(class_node: ast.ClassDef, attr_name: str) -> str | None:
    for item in class_node.body:
        if not isinstance(item, ast.Assign):
            continue
        if not any(isinstance(target, ast.Name) and target.id == attr_name for target in item.targets):
            continue
        if isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
            return item.value.value
    return None


def parse_manifest() -> dict:
    path = ROOT / "__manifest__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    expr = next((node for node in tree.body if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict)), None)
    if not expr:
        fail("Manifest must contain one literal dictionary expression")
    try:
        return ast.literal_eval(expr.value)
    except Exception as exc:
        fail(f"Manifest literal parse failed: {exc}")


def source_files() -> list[Path]:
    return sorted(path for path in ROOT.rglob("*") if path.is_file())


def inspect_python(py_files: list[Path]):
    model_fields: dict[str, set[str]] = {}
    model_methods: dict[str, set[str]] = {}
    model_relations: dict[str, dict[str, str]] = {}
    persistent: set[str] = set()
    transient: set[str] = set()
    constraints = 0
    relation_identifiers: list[tuple[Path, str]] = []

    for path in py_files:
        text = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(text, filename=str(path))
        except Exception as exc:
            fail(f"Python AST parse error in {path.relative_to(ROOT)}: {exc}")

        if path.parent.name in {"models", "wizards"} and "_sql_constraints" in text:
            fail(f"Legacy _sql_constraints is forbidden: {path.relative_to(ROOT)}")
        if path.parent.name in {"models", "wizards"}:
            if re.search(r"\bsafe_eval\b|\beval\s*\(|\bexec\s*\(", text):
                fail(f"Dynamic eval/exec engine is forbidden: {path.relative_to(ROOT)}")

        for class_node in [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]:
            bases = [dotted_name(base) for base in class_node.bases]
            orm_bases = {
                "models.Model", "models.TransientModel", "models.AbstractModel",
                "Model", "TransientModel", "AbstractModel",
            }
            if any(base in orm_bases for base in bases) and len(bases) > 1:
                fail(
                    f"Unsafe ORM multiple inheritance in {path.relative_to(ROOT)}:"
                    f"{class_node.lineno}: bases={bases}"
                )

            model_name = literal_string_assignment(class_node, "_name")
            inherit_name = literal_string_assignment(class_node, "_inherit")
            identity = model_name or inherit_name
            if not identity:
                continue

            fields = set()
            methods = {
                item.name
                for item in class_node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            relations: dict[str, str] = {}

            for item in class_node.body:
                if not isinstance(item, ast.Assign) or len(item.targets) != 1:
                    continue
                target = item.targets[0]
                if not isinstance(target, ast.Name) or not isinstance(item.value, ast.Call):
                    continue
                call_name = dotted_name(item.value.func)
                if call_name == "models.Constraint":
                    constraints += 1
                    if len(target.id.encode("utf-8")) > 63:
                        fail(
                            f"Constraint attribute name exceeds 63 bytes: "
                            f"{path.relative_to(ROOT)}:{target.id}"
                        )
                if not call_name.startswith("fields."):
                    continue

                fields.add(target.id)
                field_type = call_name.split(".")[-1]
                if field_type in {"Many2one", "One2many", "Many2many"}:
                    if item.value.args and isinstance(item.value.args[0], ast.Constant):
                        comodel = item.value.args[0].value
                        if isinstance(comodel, str):
                            relations[target.id] = comodel
                if field_type == "Many2many":
                    relation_name = None
                    if len(item.value.args) >= 2 and isinstance(item.value.args[1], ast.Constant):
                        if isinstance(item.value.args[1].value, str):
                            relation_name = item.value.args[1].value
                    for keyword in item.value.keywords:
                        if keyword.arg == "relation" and isinstance(keyword.value, ast.Constant):
                            relation_name = keyword.value.value
                    if not relation_name:
                        fail(
                            f"Many2many relation name must be explicit for database safety: "
                            f"{path.relative_to(ROOT)}:{item.lineno} {target.id}"
                        )
                    if len(str(relation_name).encode("utf-8")) > 63:
                        fail(
                            f"PostgreSQL M2M relation identifier >63 bytes in "
                            f"{path.relative_to(ROOT)}: {relation_name}"
                        )
                    relation_identifiers.append((path, str(relation_name)))

            model_fields.setdefault(identity, set()).update(fields)
            model_methods.setdefault(identity, set()).update(methods)
            model_relations.setdefault(identity, {}).update(relations)
            if model_name:
                if any(base in {"models.TransientModel", "TransientModel"} for base in bases):
                    transient.add(model_name)
                elif any(base in {"models.Model", "Model"} for base in bases):
                    persistent.add(model_name)

    return model_fields, model_methods, model_relations, persistent, transient, constraints, relation_identifiers


def tracker_bridge_contract() -> set[str]:
    path = ROOT / "models" / "tracker_unit_inherit.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    methods = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_prepare_compliance_bridge_payload"
    ]
    if len(methods) != 1:
        fail("Active Tracker Compliance bridge method must exist exactly once")
    keys = set()
    for node in ast.walk(methods[0]):
        if isinstance(node, ast.Dict):
            for key in node.keys:
                if isinstance(key, ast.Constant) and isinstance(key.value, str):
                    keys.add(key.value)
    if keys != BRIDGE_KEYS:
        fail(
            "Tracker Compliance bridge payload changed; expected exact seven keys, "
            f"got {sorted(keys)}"
        )
    return keys


def validate_view_node(
    node: etree._Element,
    current_model: str,
    path: Path,
    model_fields: dict[str, set[str]],
    model_methods: dict[str, set[str]],
    model_relations: dict[str, dict[str, str]],
    counters: dict[str, int],
) -> None:
    allowed_fields = model_fields.get(current_model, set()) | SYSTEM_FIELDS
    allowed_methods = model_methods.get(current_model, set())

    for child in node:
        if not isinstance(child.tag, str):
            continue
        if child.tag == "field" and child.get("name"):
            field_name = child.get("name")
            if current_model in model_fields and field_name not in allowed_fields:
                fail(
                    f"View field '{field_name}' missing on local model '{current_model}': "
                    f"{path.relative_to(ROOT)}"
                )
            comodel = model_relations.get(current_model, {}).get(field_name)
            for subview in child:
                if isinstance(subview.tag, str) and subview.tag in {"list", "form", "kanban"}:
                    counters["inline_containers"] += 1
                    if comodel and comodel in model_fields:
                        validate_view_node(
                            subview,
                            comodel,
                            path,
                            model_fields,
                            model_methods,
                            model_relations,
                            counters,
                        )
            continue
        if child.tag == "button" and child.get("type") == "object":
            counters["object_buttons"] += 1
            method = child.get("name")
            if current_model in model_methods and method and method not in allowed_methods:
                fail(
                    f"Object button method '{method}' missing on model '{current_model}': "
                    f"{path.relative_to(ROOT)}"
                )
        validate_view_node(
            child,
            current_model,
            path,
            model_fields,
            model_methods,
            model_relations,
            counters,
        )


def validate_xml(xml_files, model_fields, model_methods, model_relations):
    xml_ids: list[tuple[str, Path]] = []
    search_models: set[str] = set()
    list_models: set[str] = set()
    form_models: set[str] = set()
    counters = {"object_buttons": 0, "inline_containers": 0}

    for path in xml_files:
        text = path.read_text(encoding="utf-8")
        if re.search(r"<tree(?:\s|>)", text):
            fail(f"Legacy <tree> view is forbidden in Odoo 19: {path.relative_to(ROOT)}")
        if re.search(r"\battrs\s*=", text):
            fail(f"Legacy attrs= view expression is forbidden: {path.relative_to(ROOT)}")
        if re.search(r"\bstates\s*=", text):
            fail(f"Legacy states= view expression is forbidden: {path.relative_to(ROOT)}")
        try:
            root = etree.parse(str(path)).getroot()
        except Exception as exc:
            fail(f"XML parse error {path.relative_to(ROOT)}: {exc}")

        for node in root.xpath("//*[@id]"):
            xml_ids.append((node.get("id"), path))

        for record in root.xpath("//record[@model='ir.ui.view']"):
            model_nodes = record.xpath("./field[@name='model']")
            arch_nodes = record.xpath("./field[@name='arch']")
            if not model_nodes or not arch_nodes:
                continue
            model = (model_nodes[0].text or "").strip()
            arch = arch_nodes[0]
            if arch.xpath(".//search"):
                search_models.add(model)
                for group in arch.xpath(".//search//group"):
                    bad = sorted(set(group.attrib) & {"expand", "string", "name"})
                    if bad:
                        fail(
                            f"Invalid Odoo 19 Search <group> attrs {bad}: "
                            f"{path.relative_to(ROOT)} model={model}"
                        )
            if arch.xpath(".//list"):
                list_models.add(model)
            if arch.xpath(".//form"):
                form_models.add(model)

            # The arch of an inherited predecessor view contains only the local
            # fields/buttons we add. Parsing extension classes lets us validate
            # those additions without pretending to own predecessor internals.
            if model in model_fields:
                validate_view_node(
                    arch,
                    model,
                    path,
                    model_fields,
                    model_methods,
                    model_relations,
                    counters,
                )

    seen: dict[str, Path] = {}
    for xml_id, path in xml_ids:
        if xml_id in seen:
            fail(
                f"Duplicate XML ID {xml_id}: {seen[xml_id].relative_to(ROOT)} "
                f"and {path.relative_to(ROOT)}"
            )
        seen[xml_id] = path

    for view_kind, covered in (
        ("Search", search_models),
        ("List", list_models),
        ("Form", form_models),
    ):
        missing = sorted(PERSISTENT - covered)
        if missing:
            fail(f"Dedicated {view_kind} Views missing for persistent models: {missing}")

    return xml_ids, search_models, list_models, form_models, counters


def validate_hard_gate_docs() -> None:
    missing_root = sorted(name for name in REQUIRED_ROOT_FILES if not (ROOT / name).is_file())
    if missing_root:
        fail(f"Required root documentation missing: {missing_root}")
    missing_docs = sorted(name for name in REQUIRED_DOCS if not (ROOT / "docs" / name).is_file())
    if missing_docs:
        fail(f"Hard Gate documentation missing: {missing_docs}")

    guardrail = (ROOT / "docs" / "FLEETONE_COMPLIANCE_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8")
    for gate in range(16):
        marker = f"HARD GATE {gate}"
        if marker not in guardrail:
            fail(f"Enterprise Development Guardrail is missing marker: {marker}")
    for phrase in ("CODEX BUKAN ARCHITECT", "CODEX RETRY LIMIT"):
        if phrase not in guardrail:
            fail(f"Guardrail is missing required Codex boundary: {phrase}")


def main() -> None:
    files = source_files()
    for path in files:
        if path.name and path.name[0].isdigit():
            fail(f"Digit-prefixed backup artifact is forbidden: {path.relative_to(ROOT)}")
        if "__pycache__" in path.parts or path.suffix.lower() in {".pyc", ".pyo"}:
            fail(f"Python cache artifact is forbidden: {path.relative_to(ROOT)}")

    if (ROOT / "controllers").exists() or (ROOT / "demo").exists():
        fail("Tutorial controller/demo scaffold must not ship in corrected Compliance addon")

    manifest = parse_manifest()
    if manifest.get("version") != VERSION:
        fail(f"Manifest version mismatch: {manifest.get('version')}")
    if manifest.get("description") != "file:README.md":
        fail("Manifest description must use the maintained README.md")
    for relative in manifest.get("data", []):
        if not (ROOT / relative).is_file():
            fail(f"Manifest data file missing: {relative}")

    dependencies = list(manifest.get("depends", []))
    later = [
        dependency
        for dependency in dependencies
        if dependency in ORDER and ORDER.index(dependency) > ORDER.index(ADDON)
    ]
    if later:
        fail(f"Later FleetOne dependency forbidden for addon #34: {later}")
    if any("core247" in dependency.lower() for dependency in dependencies):
        fail("Core247 dependency is forbidden; FleetOne is standalone")
    if "fleetone_insurance" not in dependencies:
        fail("Immediate predecessor #33 fleetone_insurance dependency is required")

    py_files = sorted(ROOT.rglob("*.py"))
    xml_files = sorted(ROOT.rglob("*.xml"))
    csv_files = sorted(ROOT.rglob("*.csv"))
    (
        model_fields,
        model_methods,
        model_relations,
        persistent,
        transient,
        constraint_count,
        many2many_relations,
    ) = inspect_python(py_files)

    missing_persistent = sorted(PERSISTENT - persistent)
    if missing_persistent:
        fail(f"Owned persistent model loss: {missing_persistent}")
    missing_transient = sorted(TRANSIENT - transient)
    if missing_transient:
        fail(f"Owned transient model loss: {missing_transient}")
    missing_extensions = sorted(EXTENSION_MODELS - set(model_fields))
    if missing_extensions:
        fail(f"Required predecessor integration extension missing: {missing_extensions}")
    if constraint_count < 8:
        fail(f"Expected at least 8 Odoo 19 models.Constraint declarations, found {constraint_count}")

    xml_ids, searches, lists, forms, counters = validate_xml(
        xml_files,
        model_fields,
        model_methods,
        model_relations,
    )
    for path in csv_files:
        try:
            with path.open(newline="", encoding="utf-8") as handle:
                list(csv.reader(handle))
        except Exception as exc:
            fail(f"CSV parse error {path.relative_to(ROOT)}: {exc}")

    acl_text = (ROOT / "security" / "ir.model.access.csv").read_text(encoding="utf-8")
    if HISTORICAL_ACL not in acl_text:
        fail(f"Historical Compliance ACL XML ID was not preserved: {HISTORICAL_ACL}")

    bridge_keys = tracker_bridge_contract()

    employee_fields = {
        "fleetone_compliance_task_count",
        "fleetone_compliance_open_task_count",
        "fleetone_compliance_issue_count",
        "fleetone_compliance_score",
        "fleetone_compliance_state",
    }
    if not employee_fields.issubset(model_fields.get("hr.employee", set())):
        fail("HR Employee compliance summary integration is incomplete")
    for method in (
        "action_open_fleetone_compliance_tasks",
        "action_open_fleetone_compliance_findings",
        "action_assign_fleetone_compliance_requirements",
    ):
        if method not in model_methods.get("hr.employee", set()):
            fail(f"HR Employee compliance action missing: {method}")

    audit_line_fields = model_fields.get("fleetone.compliance.audit.line", set())
    if "checklist_id" not in audit_line_fields:
        fail("Audit Lines must retain the specific Compliance Checklist Item being audited")
    if "_prepare_task_checklist_line_vals" not in model_methods.get("fleetone.compliance.audit", set()):
        fail("Audit checklist expansion helper is missing")

    settings_fields = {
        "fleetone_compliance_default_due_days",
        "fleetone_compliance_default_audit_days",
        "fleetone_compliance_auto_evaluate",
    }
    if not settings_fields.issubset(model_fields.get("res.config.settings", set())):
        fail("Compliance Settings surface is incomplete")
    wizard_text = (ROOT / "wizards" / "compliance_wizards.py").read_text(encoding="utf-8")
    task_text = (ROOT / "models" / "compliance_task.py").read_text(encoding="utf-8")
    if '"fleetone_compliance.default_due_days"' not in wizard_text:
        fail("Default Compliance Due Days setting is decorative; Assign Requirements must consume it")
    if '"fleetone_compliance.default_audit_days"' not in wizard_text:
        fail("Default Audit Planning Days setting is decorative; Schedule Audit must consume it")
    if '"fleetone_compliance.auto_evaluate"' not in task_text:
        fail("Auto-evaluate setting is decorative; due-task cron must consume it")

    test_methods = 0
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        test_methods += sum(
            1
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        )
    if test_methods < 70:
        fail(f"Prepared runtime test floor is 70; found {test_methods}")

    validate_hard_gate_docs()

    print("FLEETONE_COMPLIANCE_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {VERSION}")
    print(f"AUTHORITATIVE_SOURCE: {AUTHORITATIVE.name}")
    print(f"AUTHORITATIVE_SOURCE_SHA256: {sha256(AUTHORITATIVE)}")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"FULL_FILE_INVENTORY: PASS ({len(files)} files)")
    print(f"PYTHON_AST_PARSE: PASS ({len(py_files)} files)")
    print(f"XML_PARSE: PASS ({len(xml_files)} files)")
    print(f"CSV_PARSE: PASS ({len(csv_files)} files)")
    print(f"PERSISTENT_MODELS: {len(PERSISTENT)}")
    print(f"TRANSIENT_MODELS: {len(TRANSIENT)}")
    print(f"PREDECESSOR_EXTENSION_MODELS: {len(EXTENSION_MODELS)}")
    print(f"ODOO19_CONSTRAINTS: {constraint_count}")
    print(f"MANY2MANY_RELATIONS_CHECKED: {len(many2many_relations)}")
    print("POSTGRES_IDENTIFIER_LIMIT_BYTES: 63")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0")
    print(f"SEARCH_VIEW_MODELS: {len(searches & PERSISTENT)}/{len(PERSISTENT)}")
    print(f"LIST_VIEW_MODELS: {len(lists & PERSISTENT)}/{len(PERSISTENT)}")
    print(f"FORM_VIEW_MODELS: {len(forms & PERSISTENT)}/{len(PERSISTENT)}")
    print("ODOO19_SEARCH_GROUPS_CHECKED: PASS")
    print(f"INLINE_RELATION_CONTAINERS_CHECKED: {counters['inline_containers']}")
    print(f"OBJECT_BUTTONS_CHECKED: {counters['object_buttons']}")
    print(f"XML_IDS: {len(xml_ids)}")
    print(f"TEST_METHOD_COUNT: {test_methods}")
    print(f"TRACKER_COMPLIANCE_BRIDGE_KEYS_PRESERVED: {len(bridge_keys)}/7")
    print("HISTORICAL_ACL_XMLID_PRESERVED: YES")
    print("HR_EMPLOYEE_COMPLIANCE_INTEGRATION: PASS")
    print("AUDIT_CHECKLIST_ITEM_EXPANSION: PASS")
    print("CONFIGURATION_CONSUMERS: PASS")
    print("BACKUP_BASENAME_FILES: 0")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print("CODEX_EXECUTED: NO")
    print("ODOO_TESTS_EXECUTED: NO")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")


if __name__ == "__main__":
    main()

