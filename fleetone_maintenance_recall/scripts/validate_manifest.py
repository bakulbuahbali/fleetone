#!/usr/bin/env python3
from pathlib import Path
import ast
import csv
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
VERSION = "19.0.2.0.0"
OWNED = {"fleetone.maintenance.recall.checkpoint"}
TRANSIENTS = {"fleetone.maintenance.recall.review.wizard"}
REQUIRED_DEPENDS = {
    "fleetone_recall",
    "fleetone_workshop",
    "fleetone_alerts",
    "fleetone_integration",
    "fleetone_ai_predictive",
}
HISTORICAL_ACL = "access_fleetone_maintenance_recall_fleetone_maintenance_recall"
CAMPAIGN_FIELDS = {
    "id", "name", "subject", "company_id", "manufacturer_id", "model_id", "repair_code_id",
    "action_type", "manufacturer_reference", "regulatory_reference", "instructions",
    "responsible_user_id", "launch_date", "target_date", "closed_date", "cancelled_date",
    "state", "unit_line_ids", "unit_count", "pending_count", "action_created_count",
    "completed_count", "skipped_count", "cancelled_count", "completion_percent",
    "repair_order_count", "tickler_count", "history_count", "event_count", "overdue_unit_count",
    "is_overdue",
    "maintenance_priority", "maintenance_next_review_date", "maintenance_last_reviewed_at",
    "maintenance_last_reviewed_by_id", "maintenance_attention_state", "maintenance_checkpoint_count",
    "maintenance_workshop_order_count", "maintenance_open_workshop_order_count",
    "maintenance_alert_count", "maintenance_open_alert_count", "maintenance_ai_prediction_count",
    "maintenance_critical_ai_prediction_count", "maintenance_integration_event_count",
}
STANDARD_FIELDS = {"id", "display_name", "create_uid", "create_date", "write_uid", "write_date", "__last_update"}


class Fail(Exception):
    pass


def req(condition, message):
    if not condition:
        raise Fail(message)


def literal(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def class_contracts(py_trees):
    fields_by_model = {}
    relations = {}
    methods = {}
    owned = set()
    transients = set()
    extensions = set()
    constraints = 0
    for tree in py_trees.values():
        for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
            model_name = None
            inherit_name = None
            base_names = []
            for base in cls.bases:
                if isinstance(base, ast.Attribute):
                    base_names.append(base.attr)
                elif isinstance(base, ast.Name):
                    base_names.append(base.id)
            for node in cls.body:
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and target.id == "_name":
                            model_name = literal(node.value)
                        if isinstance(target, ast.Name) and target.id == "_inherit":
                            inherit_name = literal(node.value)
            contract_name = model_name if isinstance(model_name, str) else inherit_name if isinstance(inherit_name, str) else None
            if contract_name:
                methods.setdefault(contract_name, set()).update(
                    n.name for n in cls.body if isinstance(n, ast.FunctionDef)
                )
            if isinstance(model_name, str):
                if "TransientModel" in base_names:
                    transients.add(model_name)
                elif "AbstractModel" not in base_names:
                    owned.add(model_name)
                fields_by_model.setdefault(model_name, set())
                relations.setdefault(model_name, {})
            elif isinstance(inherit_name, str):
                extensions.add(inherit_name)
                fields_by_model.setdefault(inherit_name, set())
                relations.setdefault(inherit_name, {})
            if contract_name:
                for node in cls.body:
                    if not isinstance(node, ast.Assign):
                        continue
                    for target in node.targets:
                        if not isinstance(target, ast.Name):
                            continue
                        call = node.value
                        if not (
                            isinstance(call, ast.Call)
                            and isinstance(call.func, ast.Attribute)
                            and isinstance(call.func.value, ast.Name)
                            and call.func.value.id == "fields"
                        ):
                            continue
                        fields_by_model.setdefault(contract_name, set()).add(target.id)
                        comodel = None
                        if call.args and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str):
                            comodel = call.args[0].value
                        relations.setdefault(contract_name, {})[target.id] = (call.func.attr, comodel)
            for node in ast.walk(cls):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "Constraint":
                    constraints += 1
    fields_by_model.setdefault("fleetone.recall.campaign", set()).update(CAMPAIGN_FIELDS)
    return fields_by_model, relations, methods, owned, transients, extensions, constraints


def check_view_contracts(xml_files, fields_by_model, relations, methods):
    checked_fields = 0
    checked_buttons = 0
    domain_count = 0
    view_coverage = {model: set() for model in OWNED}

    def walk(node, model, label):
        nonlocal checked_fields, checked_buttons
        for child in list(node):
            current = model
            if child.tag == "field" and child.get("name"):
                fname = child.get("name")
                checked_fields += 1
                req(fname in fields_by_model.get(model, set()) or fname in STANDARD_FIELDS,
                    f"Unknown field in local view: model={model} field={fname} view={label}")
                rel = relations.get(model, {}).get(fname)
                if rel and rel[0] in {"One2many", "Many2many"} and rel[1] in fields_by_model:
                    current = rel[1]
            if child.tag == "button" and child.get("type") == "object" and child.get("name"):
                checked_buttons += 1
                req(child.get("name") in methods.get(model, set()),
                    f"Unknown object button method: model={model} method={child.get('name')} view={label}")
            walk(child, current, label)

    for xml_file in xml_files:
        root = ET.parse(xml_file).getroot()
        for node in root.iter("tree"):
            raise Fail(f"Odoo 19 <tree> forbidden: {xml_file.relative_to(ROOT)}")
        for group in root.findall(".//search//group"):
            req(not group.attrib, f"Odoo 19 search <group> must be plain: {xml_file.relative_to(ROOT)}")
        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model = next((f.text for f in record.findall("field") if f.get("name") == "model"), None)
            arch = next((f for f in record.findall("field") if f.get("name") == "arch"), None)
            if model not in fields_by_model or arch is None:
                continue
            label = f"{xml_file.relative_to(ROOT)}#{record.get('id')}"
            raw = ET.tostring(arch, encoding="unicode")
            if model in view_coverage:
                for tag in ("search", "list", "form"):
                    if f"<{tag}" in raw:
                        view_coverage[model].add(tag)
            walk(arch, model, label)
            for filt in arch.findall(".//filter"):
                domain = filt.get("domain")
                if domain:
                    domain_count += 1
                    try:
                        parsed = ast.literal_eval(domain)
                    except Exception:
                        parsed = None
                    stack = [parsed]
                    while stack:
                        item = stack.pop()
                        if isinstance(item, (list, tuple)):
                            operators = {"=", "!=", "<", "<=", ">", ">=", "in", "not in", "like", "ilike", "=like", "=ilike", "child_of", "parent_of", "=?"}
                            if len(item) >= 3 and isinstance(item[0], str) and isinstance(item[1], str) and item[1] in operators:
                                fname = item[0].split(".", 1)[0]
                                req(fname in fields_by_model[model] or fname in STANDARD_FIELDS,
                                    f"Unknown search-domain field: model={model} field={fname} view={label}")
                            stack.extend(item)
                context = filt.get("context") or ""
                match = re.search(r"['\"]group_by['\"]\s*:\s*['\"]([^'\"]+)", context)
                if match:
                    fname = match.group(1).split(":", 1)[0]
                    req(fname in fields_by_model[model] or fname in STANDARD_FIELDS,
                        f"Unknown group-by field: model={model} field={fname} view={label}")
    for model, covered in view_coverage.items():
        req({"search", "list", "form"} <= covered, f"Owned view coverage missing for {model}: {sorted({'search','list','form'} - covered)}")
    return checked_fields, checked_buttons, domain_count


def main():
    required_root = [".codex", "README.md", "SECURITY.md", "CHANGELOG.md", "CODEX_REPORT.md", "LICENSE", "__init__.py", "__manifest__.py"]
    for name in required_root:
        req((ROOT / name).exists(), f"Missing root file: {name}")

    files = [p for p in ROOT.rglob("*") if p.is_file()]
    for p in files:
        req(not p.name[0].isdigit(), f"Digit-prefixed backup forbidden: {p.relative_to(ROOT)}")

    py_files = sorted(ROOT.rglob("*.py"))
    xml_files = sorted(ROOT.rglob("*.xml"))
    csv_files = sorted(ROOT.rglob("*.csv"))
    py_trees = {p: ast.parse(p.read_text(encoding="utf-8-sig"), filename=str(p)) for p in py_files}

    manifest_tree = py_trees[ROOT / "__manifest__.py"]
    manifest = ast.literal_eval(next(n.value for n in manifest_tree.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Dict)))
    req(manifest.get("version") == VERSION, "Version mismatch")
    depends = set(manifest.get("depends", []))
    req(REQUIRED_DEPENDS <= depends, f"Required direct dependencies missing: {sorted(REQUIRED_DEPENDS - depends)}")
    req(not any("core247" in d.lower() for d in depends), "Core247 dependency forbidden")
    for rel in manifest.get("data", []):
        req((ROOT / rel).exists(), f"Manifest data file missing: {rel}")

    production_python = "\n".join(
        p.read_text(encoding="utf-8", errors="ignore")
        for p in py_files
        if "scripts" not in p.parts and "tests" not in p.parts
    )
    req("_sql_constraints" not in production_python, "Legacy _sql_constraints forbidden")
    for token in ("safe_eval(", "pickle.", "joblib.", "eval(", "exec(", "__import__("):
        req(token not in production_python, f"Unsafe/dynamic execution forbidden: {token}")
    req("@http.route" not in production_python, "Public/HTTP route forbidden in Maintenance Recall workbench")
    req("fleetone_maintenance_recall.fleetone_maintenance_recall" not in production_python, "Tutorial fake owner model must not be resurrected")

    fields_by_model, relations, methods, owned, transients, extensions, constraints = class_contracts(py_trees)
    req(owned == OWNED, f"Owned model contract mismatch: {sorted(owned)}")
    req(TRANSIENTS <= transients, f"Transient model missing: {sorted(TRANSIENTS - transients)}")
    req("fleetone.recall.campaign" in extensions, "Canonical Recall Campaign extension missing")
    req("fleetone.recall.campaign" not in owned, "Canonical Recall Campaign owner redefinition forbidden")

    checked_fields, checked_buttons, domain_count = check_view_contracts(xml_files, fields_by_model, relations, methods)

    xmlids = []
    for xml_file in xml_files:
        root = ET.parse(xml_file).getroot()
        for record in root.findall(".//record"):
            if record.get("id"):
                xmlids.append(record.get("id"))
            if record.get("model") == "res.groups":
                req(not any(f.get("name") == "category_id" for f in record.findall("field")),
                    f"Odoo 19 res.groups legacy category_id forbidden: {record.get('id')}")
    duplicates = {x for x in xmlids if xmlids.count(x) > 1}
    req(not duplicates, f"Duplicate XML IDs: {sorted(duplicates)}")

    acl = (ROOT / "security/ir.model.access.csv").read_text(encoding="utf-8")
    req(HISTORICAL_ACL in acl, "Historical Maintenance Recall ACL XML ID missing")
    req("fleetone_recall.model_fleetone_recall_campaign" in acl, "Historical ACL must point safely to canonical Recall Campaign")

    campaign_code = (ROOT / "models/recall_campaign_inherit.py").read_text(encoding="utf-8")
    wizard_code = (ROOT / "wizards/maintenance_recall_review_wizard.py").read_text(encoding="utf-8")
    checkpoint_code = (ROOT / "models/maintenance_recall_checkpoint.py").read_text(encoding="utf-8")
    req("campaign.action_sync_progress()" in wizard_code, "Review workflow must synchronize through canonical Recall owner")
    req("with_context(" in wizard_code and "**internal_context()" in wizard_code and ").create(values)" in wizard_code, "Checkpoint creation must use internal token")
    req("if not is_internal(self.env)" in checkpoint_code, "Checkpoint backend create guard missing")
    req("Maintenance review provenance is written only by the governed review workflow" in campaign_code, "Review provenance anti-forgery guard missing")
    for method in (
        "action_view_maintenance_workshop_orders",
        "action_view_maintenance_alerts",
        "action_view_maintenance_ai_predictions",
        "action_view_maintenance_integration_events",
    ):
        segment = campaign_code.split(f"def {method}", 1)[1].split("\n    def ", 1)[0]
        req(".sudo()" not in segment, f"Cross-domain drill-down must not sudo: {method}")

    print("FLEETONE_MAINTENANCE_RECALL_SOURCE_STATIC_VALIDATION")
    print(f"VERSION: {VERSION}")
    print("IDENTITY: SUPPLEMENTAL_OUTSIDE_OFFICIAL_40_LIST")
    print("SOURCE_STATIC_VALIDATION: PASS")
    print(f"PYTHON_FILES_CHECKED: {len(py_files)}")
    print(f"XML_FILES_CHECKED: {len(xml_files)}")
    print(f"CSV_FILES_CHECKED: {len(csv_files)}")
    print(f"OWNED_PERSISTENT_MODELS: {len(OWNED)}")
    print(f"OWNED_TRANSIENT_MODELS: {len(TRANSIENTS)}")
    print("CANONICAL_RECALL_OWNER_REUSED: PASS")
    print("SEARCH_VIEW_MODELS: 1/1")
    print("LIST_VIEW_MODELS: 1/1")
    print("FORM_VIEW_MODELS: 1/1")
    print(f"LOCAL_VIEW_FIELDS_CHECKED: {checked_fields}")
    print(f"LOCAL_OBJECT_BUTTONS_CHECKED: {checked_buttons}")
    print(f"SEARCH_DOMAIN_EXPRESSIONS_CHECKED: {domain_count}")
    print("LOCAL_VIEW_FIELD_CONTRACTS: PASS")
    print(f"ODOO19_CONSTRAINTS_CHECKED: {constraints}")
    print(f"XML_IDS: {len(xmlids)}")
    print("HISTORICAL_ACL_XMLID_PRESERVED: YES")
    print("DIGIT_PREFIXED_BACKUP_FILES: 0")
    print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
    print("PUBLIC_HTTP_ROUTES: 0")
    print("TUTORIAL_FAKE_OWNER_MODEL: 0")
    print("CHECKPOINT_IMMUTABILITY_GUARD: PASS")
    print("REVIEW_PROVENANCE_ANTI_FORGERY_GUARD: PASS")
    print("CROSS_DOMAIN_DRILLDOWN_SUDO: FORBIDDEN/PASS")
    print("CORE247_DEPENDENCY: 0")
    print("SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES")
    print("WINDOWS_ODOO_INSTALL_VALIDATED: NO")
    print("WINDOWS_ODOO_UPGRADE_VALIDATED: NO")
    print("MOVE_READY: NOT_YET_CLAIMED")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
