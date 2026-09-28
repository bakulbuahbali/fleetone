
#!/usr/bin/env python3
from __future__ import annotations

import ast
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = json.loads((ROOT / "docs" / "original_active_inventory.json").read_text(encoding="utf-8"))

ALLOWED_FLEETONE_DEPENDS = {"fleetone_base", "fleetone_security"}
FORBIDDEN_LATER_ADDONS = {
    "fleetone_cost", "fleetone_vehicle", "fleetone_component", "fleetone_driver",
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
}
REQUIRED_SEARCH_MODELS = {
    "fleetone.vendor",
    "fleetone.vendor.contract",
    "fleetone.vendor.history",
    "fleetone.vendor.price.level",
    "fleetone.vendor.service.rating",
    "fleetone.vendor.tax.code",
    "fleetone.vendor.terms",
    "fleetone.vendor.zip.coverage",
}
REQUIRED_DOCS = {
    "README.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "CODEX_REPORT.md",
    "docs/FLEETONE_VENDOR_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_VENDOR_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_VENDOR_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_VENDOR_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_VENDOR_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_VENDOR_UI_UX_MATRIX.md",
    "docs/FLEETONE_VENDOR_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_VENDOR_CHANGE_LOG.md",
    "docs/RUNTIME_TESTING.md",
    "docs/original_active_inventory.json",
}
REQUIRED_REPORT_MARKERS = [
    "PROJECT_IDENTITY_PREFLIGHT: PASS",
    "HARD_GATE_0: PASS",
    "HARD_GATE_1: PASS",
    "HARD_GATE_2: PASS",
    "HARD_GATE_3: PASS",
    "HARD_GATE_4: PASS",
    "HARD_GATE_5: PASS",
    "HARD_GATE_6: PASS",
    "HARD_GATE_7: PASS",
    "HARD_GATE_8: PASS",
    "HARD_GATE_9: PASS",
    "HARD_GATE_10: PASS",
    "HARD_GATE_12: PASS",
    "HARD_GATE_13: PASS",
    "HARD_GATE_14: PASS",
    "HARD_GATE_15: PASS",
    "ORIGINAL_ACTIVE_FEATURE_LOSS: NONE",
    "LEGACY_SQL_CONSTRAINTS_REMAINING: 0",
    "CORE247_DEPENDENCY: FORBIDDEN",
    "CORE247_INTEGRATION: NOT_APPLICABLE",
    "CODEX_EXECUTED: NO",
    "RUNTIME_EXECUTED: NO",
    "WINDOWS_ODOO_INSTALL_VALIDATED: NO",
    "SOURCE_STATIC_VALIDATION: PASS",
    "SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES",
]

errors: list[str] = []

def fail(message: str) -> None:
    errors.append(message)

def load_manifest() -> dict:
    path = ROOT / "__manifest__.py"
    try:
        value = ast.literal_eval(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Manifest parse failed: {exc}")
        return {}
    if not isinstance(value, dict):
        fail("Manifest root is not a dict.")
        return {}
    return value

def dotted(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        left = dotted(node.value)
        return f"{left}.{node.attr}" if left else node.attr
    return ""

def scan_models() -> dict[str, dict[str, set[str]]]:
    result: dict[str, dict[str, set[str]]] = {}
    for path in ROOT.rglob("*.py"):
        if "scripts" in path.parts:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except Exception as exc:
            fail(f"Python AST failed: {path.relative_to(ROOT)}: {exc}")
            continue
        for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            model = None
            for item in cls.body:
                if isinstance(item, ast.Assign):
                    for target in item.targets:
                        if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                            try:
                                value = ast.literal_eval(item.value)
                            except Exception:
                                continue
                            if target.id == "_name" and isinstance(value, str):
                                model = value
                            elif model is None and target.id == "_inherit":
                                if isinstance(value, str):
                                    model = value
                                elif isinstance(value, list) and value and isinstance(value[0], str):
                                    model = value[0]
            if not model:
                continue
            entry = result.setdefault(model, {"fields": set(), "methods": set()})
            for item in cls.body:
                if isinstance(item, ast.Assign) and isinstance(item.value, ast.Call):
                    if dotted(item.value.func).startswith("fields."):
                        for target in item.targets:
                            if isinstance(target, ast.Name):
                                entry["fields"].add(target.id)
                elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    entry["methods"].add(item.name)
    return result

def scan_xml_ids_and_search_models() -> tuple[set[str], set[str]]:
    ids: set[str] = set()
    search_models: set[str] = set()
    for path in ROOT.rglob("*.xml"):
        try:
            xml_text = path.read_text(encoding="utf-8")
            root = ET.fromstring(xml_text)
        except Exception as exc:
            fail(f"XML parse failed: {path.relative_to(ROOT)}: {exc}")
            continue
        if re.search(r"<\s*tree(?:\s|>)", xml_text):
            fail(f"Legacy <tree> found: {path.relative_to(ROOT)}")
        if re.search(r"view_mode[^<]*tree", xml_text):
            fail(f"Legacy tree view_mode found: {path.relative_to(ROOT)}")
        if re.search(r"\battrs\s*=", xml_text) or re.search(r"\bstates\s*=", xml_text):
            fail(f"Legacy attrs/states found: {path.relative_to(ROOT)}")
        # Odoo 19 search-view schema: <group> remains valid, but the
        # legacy `expand` and `string` wrapper attributes are not accepted.
        # Preserve the child filters and fail closed on these attributes.
        for search in root.iter("search"):
            for group in search.iter("group"):
                forbidden = sorted(set(group.attrib) & {"expand", "string"})
                if forbidden:
                    fail(
                        f"Odoo 19 invalid search <group> attributes "
                        f"{forbidden}: {path.relative_to(ROOT)}"
                    )
        for el in root.iter():
            if el.tag in {"record", "menuitem", "template"} and el.get("id"):
                ids.add(el.get("id"))
            if el.tag == "record" and el.get("model") == "ir.ui.view":
                fields = {f.get("name"): f for f in el.findall("field")}
                model_field = fields.get("model")
                arch = fields.get("arch")
                if model_field is not None and arch is not None:
                    model_name = (model_field.text or "").strip()
                    if any(child.tag == "search" for child in arch):
                        search_models.add(model_name)
    return ids, search_models

def scan_acl_ids() -> set[str]:
    path = ROOT / "security" / "ir.model.access.csv"
    try:
        rows = list(csv.DictReader(path.read_text(encoding="utf-8").splitlines()))
    except Exception as exc:
        fail(f"ACL CSV parse failed: {exc}")
        return set()
    required = {"id", "name", "model_id:id", "group_id:id", "perm_read", "perm_write", "perm_create", "perm_unlink"}
    if not rows:
        fail("ACL CSV has no rows.")
    if rows and set(rows[0]) != required:
        fail(f"ACL CSV header mismatch: {set(rows[0])}")
    return {row["id"] for row in rows if row.get("id")}

# Cleanliness
for path in ROOT.rglob("*"):
    rel = path.relative_to(ROOT)
    if any(part.startswith("0") for part in rel.parts):
        fail(f"Backup basename starting 0 found: {rel}")
    if any(part in {".git", "__pycache__"} for part in rel.parts):
        fail(f"Forbidden generated directory found: {rel}")
    if path.is_file() and path.suffix in {".pyc", ".pyo"}:
        fail(f"Bytecode found: {rel}")

# Manifest and dependency direction
manifest = load_manifest()
if manifest.get("version") != "19.0.2.0.1":
    fail(f"Unexpected version: {manifest.get('version')}")
depends = set(manifest.get("depends", []))
fleetone_depends = {d for d in depends if d.startswith("fleetone_")}
if not {"fleetone_base", "fleetone_security"}.issubset(fleetone_depends):
    fail("fleetone_base and fleetone_security must both be direct dependencies.")
if fleetone_depends - ALLOWED_FLEETONE_DEPENDS:
    fail(f"Later FleetOne dependency detected: {sorted(fleetone_depends - ALLOWED_FLEETONE_DEPENDS)}")
if any("core247" in d.lower() for d in depends):
    fail("Core247 dependency detected.")
for rel in list(manifest.get("data", [])) + list(manifest.get("demo", [])):
    if not (ROOT / rel).is_file():
        fail(f"Manifest file missing: {rel}")
    if Path(rel).name.startswith("0"):
        fail(f"Manifest loads backup file: {rel}")

# Source checks
all_text = "\n".join(
    p.read_text(encoding="utf-8", errors="replace")
    for p in ROOT.rglob("*")
    if p.is_file()
    and p.suffix in {".py", ".xml", ".csv"}
    and "scripts" not in p.relative_to(ROOT).parts
)
if "_sql_constraints" in all_text:
    fail("Legacy _sql_constraints remains.")
if all_text.count("models.Constraint(") < 7:
    fail("Expected Odoo 19 models.Constraint declarations are missing.")
if re.search(r"\bcore247\b", all_text, flags=re.I):
    fail("Core247 executable/source reference found.")
for addon in FORBIDDEN_LATER_ADDONS:
    if addon in manifest.get("depends", []):
        fail(f"Forbidden later addon dependency: {addon}")

models = scan_models()
for model_name, evidence in BASELINE["models"].items():
    if model_name not in models:
        fail(f"Original model missing: {model_name}")
        continue
    missing_fields = set(evidence["fields"]) - models[model_name]["fields"]
    missing_methods = set(evidence["methods"]) - models[model_name]["methods"]
    if missing_fields:
        fail(f"Original fields missing from {model_name}: {sorted(missing_fields)}")
    if missing_methods:
        fail(f"Original methods missing from {model_name}: {sorted(missing_methods)}")

xml_ids, search_models = scan_xml_ids_and_search_models()
missing_xml = set(BASELINE["xml_ids"]) - xml_ids
if missing_xml:
    fail(f"Original XML IDs missing: {sorted(missing_xml)}")
missing_search = REQUIRED_SEARCH_MODELS - search_models
if missing_search:
    fail(f"Search views missing for: {sorted(missing_search)}")

acl_ids = scan_acl_ids()
missing_acl = set(BASELINE["acl_ids"]) - acl_ids
if missing_acl:
    fail(f"Original ACL IDs missing: {sorted(missing_acl)}")

if not (ROOT / "security" / "vendor_rules.xml").is_file():
    fail("Record-rule file missing.")
rule_text = (ROOT / "security" / "vendor_rules.xml").read_text(encoding="utf-8")
if "company_ids" not in rule_text:
    fail("Multi-company record-rule contract missing.")
if "base.group_user" in (ROOT / "security" / "ir.model.access.csv").read_text(encoding="utf-8"):
    fail("Generic internal-user Vendor ACL is forbidden.")

# Required docs/tests/report contract
for rel in REQUIRED_DOCS:
    if not (ROOT / rel).is_file():
        fail(f"Required documentation missing: {rel}")
tests = list((ROOT / "tests").glob("test_*.py")) if (ROOT / "tests").is_dir() else []
if len(tests) < 3:
    fail("At least three meaningful test modules are required.")
test_methods = 0
for path in tests:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        test_methods += sum(
            1 for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        )
    except Exception as exc:
        fail(f"Test AST failed: {path.name}: {exc}")
if test_methods < 15:
    fail(f"Meaningful test method count too low: {test_methods}")

report_path = ROOT / "CODEX_REPORT.md"
if report_path.is_file():
    report = report_path.read_text(encoding="utf-8")
    for marker in REQUIRED_REPORT_MARKERS:
        if marker not in report:
            fail(f"CODEX_REPORT marker missing: {marker}")
    forbidden_claims = ["RUNTIME_VALIDATED: YES", "PRODUCTION_RUNTIME_READY: YES", "WINDOWS_ODOO_INSTALL_VALIDATED: YES"]
    for claim in forbidden_claims:
        if claim in report:
            fail(f"Unproven runtime claim found: {claim}")

if errors:
    print("FLEETONE_VENDOR_SOURCE_STATIC_VALIDATION: FAIL")
    for item in errors:
        print(" -", item)
    sys.exit(1)

field_count = sum(len(v["fields"]) for v in models.values())
method_count = sum(len(v["methods"]) for v in models.values())
print("FLEETONE_VENDOR_SOURCE_STATIC_VALIDATION: PASS")
print(f"ORIGINAL_ACTIVE_FILES_BASELINE: {BASELINE['active_file_count']}")
print(f"MODEL_IDENTITIES: {len(models)}")
print(f"DECLARED_FIELDS: {field_count}")
print(f"DECLARED_METHODS: {method_count}")
print(f"XML_IDS: {len(xml_ids)}")
print(f"ACL_IDS: {len(acl_ids)}")
print(f"TEST_METHODS_PREPARED: {test_methods}")
print("ORIGINAL_ACTIVE_FEATURE_PRESERVATION: PASS")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("SEARCH_VIEW_COVERAGE_GATE: PASS")
print("ODOO19_SEARCH_GROUP_SCHEMA_GATE: PASS")
print("SECURITY_BACKEND_BOUNDARY_GATE: PASS")
print("DEPENDENCY_DIRECTION_GATE: PASS")
print("ZERO_PREFIX_BACKUP_GATE: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

