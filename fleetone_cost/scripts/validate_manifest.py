# -*- coding: utf-8 -*-
"""Deterministic source/static validator for FleetOne Cost.

This validator deliberately does not claim Odoo runtime success.  It validates
the package boundary, preservation contract, Odoo 19 source conventions,
security-source basics, and explicit enterprise UI coverage.
"""

from pathlib import Path
import ast
import csv
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASELINE = json.loads("{\"aclids\": [\"access_fleetone_cost_analytics_admin\", \"access_fleetone_cost_analytics_manager\", \"access_fleetone_cost_analytics_user\", \"access_fleetone_cost_code_admin\", \"access_fleetone_cost_code_manager\", \"access_fleetone_cost_code_user\", \"access_fleetone_cost_dimension_admin\", \"access_fleetone_cost_dimension_manager\", \"access_fleetone_cost_dimension_user\", \"fleetone_cost_tag\"], \"fields\": [\"fleet.vehicle.log.contract.company_id\", \"fleet.vehicle.log.contract.cost_code_id\", \"fleet.vehicle.log.contract.currency_id\", \"fleet.vehicle.log.contract.department_id\", \"fleet.vehicle.log.contract.internal_reference\", \"fleet.vehicle.log.contract.is_large_cost\", \"fleet.vehicle.log.contract.large_cost_threshold\", \"fleet.vehicle.log.contract.location_id\", \"fleet.vehicle.log.contract.note_internal\", \"fleet.vehicle.log.services.company_id\", \"fleet.vehicle.log.services.cost_code_id\", \"fleet.vehicle.log.services.currency_id\", \"fleet.vehicle.log.services.department_id\", \"fleet.vehicle.log.services.internal_reference\", \"fleet.vehicle.log.services.is_large_cost\", \"fleet.vehicle.log.services.large_cost_threshold\", \"fleet.vehicle.log.services.location_id\", \"fleet.vehicle.log.services.note_internal\", \"fleetone.cost.analytics.company_id\", \"fleetone.cost.analytics.cost_code_id\", \"fleetone.cost.analytics.cost_per_hour\", \"fleetone.cost.analytics.cost_per_km\", \"fleetone.cost.analytics.currency_id\", \"fleetone.cost.analytics.department_id\", \"fleetone.cost.analytics.display_name\", \"fleetone.cost.analytics.is_locked\", \"fleetone.cost.analytics.location_id\", \"fleetone.cost.analytics.month\", \"fleetone.cost.analytics.period_end\", \"fleetone.cost.analytics.period_start\", \"fleetone.cost.analytics.source\", \"fleetone.cost.analytics.total_amount_company\", \"fleetone.cost.analytics.total_count\", \"fleetone.cost.analytics.total_distance_km\", \"fleetone.cost.analytics.total_engine_hours\", \"fleetone.cost.analytics.vehicle_id\", \"fleetone.cost.analytics.vendor_id\", \"fleetone.cost.analytics.year\", \"fleetone.cost.code.active\", \"fleetone.cost.code.analytic_account_id\", \"fleetone.cost.code.approval_amount_threshold\", \"fleetone.cost.code.category\", \"fleetone.cost.code.code\", \"fleetone.cost.code.color\", \"fleetone.cost.code.company_id\", \"fleetone.cost.code.cost_type\", \"fleetone.cost.code.currency_id\", \"fleetone.cost.code.description\", \"fleetone.cost.code.display_name\", \"fleetone.cost.code.expense_account_id\", \"fleetone.cost.code.fleetone_tag_ids\", \"fleetone.cost.code.internal_account_code\", \"fleetone.cost.code.name\", \"fleetone.cost.code.note\", \"fleetone.cost.code.requires_approval\", \"fleetone.cost.code.sequence\", \"fleetone.cost.code.severity\", \"fleetone.cost.dimension.active\", \"fleetone.cost.dimension.code\", \"fleetone.cost.dimension.color\", \"fleetone.cost.dimension.company_id\", \"fleetone.cost.dimension.dimension_type\", \"fleetone.cost.dimension.display_name\", \"fleetone.cost.dimension.name\", \"fleetone.cost.dimension.note\", \"fleetone.cost.dimension.sequence\", \"fleetone.cost.tag.active\", \"fleetone.cost.tag.name\"], \"methods\": [\"fleet.vehicle.log.contract._check_cost_code_company\", \"fleet.vehicle.log.contract._compute_company_id\", \"fleet.vehicle.log.contract._compute_is_large_cost\", \"fleet.vehicle.log.contract._compute_large_cost_threshold\", \"fleet.vehicle.log.contract._get_large_cost_threshold_value\", \"fleet.vehicle.log.contract._onchange_vehicle_id_set_dimensions\", \"fleet.vehicle.log.services._check_cost_code_company\", \"fleet.vehicle.log.services._compute_company_id\", \"fleet.vehicle.log.services._compute_is_large_cost\", \"fleet.vehicle.log.services._compute_large_cost_threshold\", \"fleet.vehicle.log.services._get_large_cost_threshold_value\", \"fleet.vehicle.log.services._onchange_vehicle_id_set_dimensions\", \"fleetone.cost.analytics._amount_field\", \"fleetone.cost.analytics._compute_display_name\", \"fleetone.cost.analytics._compute_ratios\", \"fleetone.cost.analytics._date_field\", \"fleetone.cost.analytics._distance_field\", \"fleetone.cost.analytics._domain_for_period\", \"fleetone.cost.analytics._hours_field\", \"fleetone.cost.analytics._period_bounds\", \"fleetone.cost.analytics._src_models\", \"fleetone.cost.analytics._vendor_field\", \"fleetone.cost.analytics.cron_recompute_cost_kpi\", \"fleetone.cost.analytics.recompute_month\", \"fleetone.cost.analytics.recompute_range\", \"fleetone.cost.code._check_approval_amount_threshold\", \"fleetone.cost.code._check_code_required_and_format\", \"fleetone.cost.code._check_code_uniqueness_global_and_company\", \"fleetone.cost.code._compute_display_name\", \"fleetone.cost.code._normalize_code\", \"fleetone.cost.code._onchange_code_normalize\", \"fleetone.cost.code.create\", \"fleetone.cost.code.name_search\", \"fleetone.cost.code.write\", \"fleetone.cost.dimension._check_code_not_empty\", \"fleetone.cost.dimension._compute_display_name\", \"fleetone.cost.dimension._name_search\", \"fleetone.cost.dimension._onchange_code_normalize\", \"fleetone.cost.dimension.get_or_create\", \"fleetone.cost.dimension.name_get\"], \"models\": [\"fleet.vehicle.log.contract\", \"fleet.vehicle.log.services\", \"fleetone.cost.analytics\", \"fleetone.cost.code\", \"fleetone.cost.dimension\", \"fleetone.cost.tag\"], \"xmlids\": [\"action_fleet_vehicle_cost_fleetone\", \"action_fleetone_cost_analytics\", \"action_fleetone_cost_code\", \"action_fleetone_cost_settings\", \"fleetone_cost_code_accident\", \"fleetone_cost_code_battery\", \"fleetone_cost_code_engine_repair\", \"fleetone_cost_code_fine\", \"fleetone_cost_code_general_repair\", \"fleetone_cost_code_leasing\", \"fleetone_cost_code_other\", \"fleetone_cost_code_road_call\", \"fleetone_cost_code_service_contract\", \"fleetone_cost_code_tax_registration\", \"fleetone_cost_code_toll_parking\", \"fleetone_cost_code_transmission\", \"group_fleetone_cost_admin\", \"group_fleetone_cost_manager\", \"group_fleetone_cost_user\", \"ir_cron_fleetone_cost_recompute_kpi_daily\", \"ir_cron_fleetone_cost_recompute_kpi_weekly\", \"mail_template_fleetone_cost_large_contract\", \"mail_template_fleetone_cost_large_service\", \"menu_fleetone_cost_cost_code\", \"menu_fleetone_cost_masterdata_root\", \"menu_fleetone_cost_root\", \"rule_fleet_contract_cost_admin_company\", \"rule_fleet_contract_cost_manager_company\", \"rule_fleet_contract_cost_user_company\", \"rule_fleet_services_cost_admin_company\", \"rule_fleet_services_cost_manager_company\", \"rule_fleet_services_cost_user_company\", \"rule_fleetone_cost_analytics_admin_company\", \"rule_fleetone_cost_analytics_manager_company\", \"rule_fleetone_cost_analytics_user_company\", \"rule_fleetone_cost_code_admin_company\", \"rule_fleetone_cost_code_manager_company\", \"rule_fleetone_cost_code_user_company\", \"rule_fleetone_cost_dimension_admin_company\", \"rule_fleetone_cost_dimension_manager_company\", \"rule_fleetone_cost_dimension_user_company\", \"seq_fleetone_cost_allocation\", \"seq_fleetone_cost_import\", \"seq_fleetone_cost_internal_ref\", \"view_fleet_vehicle_cost_form_inherit_fleetone\", \"view_fleet_vehicle_cost_list_inherit_fleetone\", \"view_fleet_vehicle_cost_search_inherit_fleetone\", \"view_fleetone_cost_analytics_form\", \"view_fleetone_cost_analytics_graph\", \"view_fleetone_cost_analytics_list\", \"view_fleetone_cost_analytics_pivot\", \"view_fleetone_cost_analytics_search\", \"view_fleetone_cost_code_form\", \"view_fleetone_cost_code_list\", \"view_fleetone_cost_code_search\", \"view_res_config_settings_fleetone_cost\"]}")
ALLOWED_CANONICAL_FIELD_REPLACEMENTS = set(json.loads("[\"fleet.vehicle.log.contract.company_id\", \"fleet.vehicle.log.contract.currency_id\", \"fleet.vehicle.log.services.company_id\", \"fleet.vehicle.log.services.currency_id\", \"fleetone.cost.code.active\", \"fleetone.cost.code.analytic_account_id\", \"fleetone.cost.code.code\", \"fleetone.cost.code.color\", \"fleetone.cost.code.company_id\", \"fleetone.cost.code.description\", \"fleetone.cost.code.display_name\", \"fleetone.cost.code.name\", \"fleetone.cost.code.sequence\"]"))
ERRORS = []


def fail(message):
    ERRORS.append(message)


# ---------------------------------------------------------------------------
# Package cleanliness and manifest boundary
# ---------------------------------------------------------------------------
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    rel = path.relative_to(ROOT)
    if any(part.startswith("0") for part in rel.parts):
        fail(f"0-prefix backup packaged: {rel}")
    if ".git" in rel.parts or "__pycache__" in rel.parts:
        fail(f"Generated/Git artifact packaged: {rel}")
    if path.suffix in {".pyc", ".pyo"}:
        fail(f"Bytecode packaged: {rel}")

try:
    manifest = ast.literal_eval((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
except Exception as exc:
    fail(f"Manifest parse failed: {exc}")
    manifest = {}

if manifest.get("version") != "19.0.2.0.2":
    fail(f"Unexpected manifest version: {manifest.get('version')!r}")

depends = set(manifest.get("depends") or [])
required = {"base", "web", "mail", "account", "analytic", "fleet", "fleetone_base", "fleetone_security"}
missing_depends = sorted(required - depends)
if missing_depends:
    fail(f"Required direct dependencies missing: {missing_depends}")

for dependency in sorted(depends):
    if dependency.startswith("core247"):
        fail(f"Core247 dependency forbidden: {dependency}")

later_fleetone = {
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory",
    "fleetone_fluid", "fleetone_fuel", "fleetone_transfer",
    "fleetone_supplies", "fleetone_purchase", "fleetone_tire",
    "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
}
for dependency in sorted(depends & later_fleetone):
    fail(f"Later FleetOne dependency forbidden: {dependency}")

for rel in list(manifest.get("data") or []) + list(manifest.get("demo") or []):
    path = ROOT / rel
    if not path.is_file():
        fail(f"Manifest path missing: {rel}")
    if Path(rel).name.startswith("0"):
        fail(f"Manifest loads backup file: {rel}")


# ---------------------------------------------------------------------------
# Parse source and rebuild structural inventory
# ---------------------------------------------------------------------------
models = set()
fields = set()
methods = set()
xmlids = set()
aclids = set()
constraints = []

for path in ROOT.rglob("*.py"):
    rel = path.relative_to(ROOT).as_posix()
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=rel)
        compile(source, rel, "exec")
    except Exception as exc:
        fail(f"Python parse/compile failed: {rel}: {exc}")
        continue

    # Production code must use the Odoo 19 constraint descriptor, not the old
    # list-of-tuples API. Documentation text is intentionally not scanned.
    if re.search(r"^\s*_sql_constraints\s*=", source, flags=re.MULTILINE):
        fail(f"Legacy _sql_constraints remains: {rel}")

    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        attrs = {}
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                        try:
                            attrs[target.id] = ast.literal_eval(item.value)
                        except Exception:
                            pass
                    if (
                        isinstance(target, ast.Name)
                        and isinstance(item.value, ast.Call)
                        and isinstance(item.value.func, ast.Attribute)
                        and isinstance(item.value.func.value, ast.Name)
                        and item.value.func.value.id == "models"
                        and item.value.func.attr == "Constraint"
                    ):
                        constraints.append(f"{rel}:{node.name}.{target.id}")

        model = attrs.get("_name") or attrs.get("_inherit")
        if isinstance(model, list):
            model = model[0] if model else None
        if not isinstance(model, str):
            continue

        models.add(model)
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if not isinstance(target, ast.Name):
                        continue
                    value = item.value
                    if (
                        isinstance(value, ast.Call)
                        and isinstance(value.func, ast.Attribute)
                        and isinstance(value.func.value, ast.Name)
                        and value.func.value.id == "fields"
                    ):
                        fields.add(f"{model}.{target.id}")
            elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.add(f"{model}.{item.name}")

for path in ROOT.rglob("*.xml"):
    rel = path.relative_to(ROOT).as_posix()
    source = path.read_text(encoding="utf-8")
    if source.startswith("\n") or source.startswith("\r"):
        fail(f"XML content does not start at byte zero: {rel}")
    try:
        root = ET.fromstring(source.lstrip("\ufeff"))
    except Exception as exc:
        fail(f"XML parse failed: {rel}: {exc}")
        continue

    for elem in root.iter():
        xmlid = elem.get("id")
        if xmlid:
            xmlids.add(xmlid)

    # Search-group schema hardening is intentionally scoped only to <search>.
    for search in root.iter("search"):
        for group in search.iter("group"):
            forbidden = sorted(set(group.attrib) & {"string", "expand"})
            if forbidden:
                fail(f"Odoo 19 invalid search group attributes {forbidden}: {rel}")

    # The old view model was removed from Odoo; comments are ignored.
    source_no_comments = re.sub(r"<!--.*?-->", "", source, flags=re.DOTALL)
    if ">fleet.vehicle.cost<" in source_no_comments:
        fail(f"Stale fleet.vehicle.cost XML model reference: {rel}")
    if re.search(r"\battrs\s*=", source_no_comments) or re.search(r"\bstates\s*=", source_no_comments):
        fail(f"Legacy attrs/states view modifier remains: {rel}")
    if "${" in source_no_comments:
        fail(f"Legacy mail-template expression remains: {rel}")

for path in ROOT.rglob("*.csv"):
    rel = path.relative_to(ROOT).as_posix()
    try:
        rows = list(csv.DictReader(path.read_text(encoding="utf-8").splitlines()))
    except Exception as exc:
        fail(f"CSV parse failed: {rel}: {exc}")
        continue
    for row in rows:
        if row.get("id"):
            aclids.add(row["id"])
        if not row.get("group_id:id") and row.get("perm_unlink") == "1":
            fail(f"Ungrouped unlink ACL forbidden: {rel}:{row.get('id')}")


# ---------------------------------------------------------------------------
# Preservation hard gate
# ---------------------------------------------------------------------------
for item in BASELINE["models"]:
    if item not in models:
        fail(f"Original model/extension identity missing: {item}")
for item in BASELINE["methods"]:
    if item not in methods:
        fail(f"Original method missing: {item}")
for item in BASELINE["xmlids"]:
    if item not in xmlids:
        fail(f"Original XML ID missing: {item}")
for item in BASELINE["aclids"]:
    if item not in aclids:
        fail(f"Original ACL ID missing: {item}")
for item in BASELINE["fields"]:
    if item not in fields and item not in ALLOWED_CANONICAL_FIELD_REPLACEMENTS:
        fail(f"Unexplained original direct field missing: {item}")


# ---------------------------------------------------------------------------
# Ownership and Odoo 19 compatibility gates
# ---------------------------------------------------------------------------
cost_code_source = (ROOT / "models/cost_code.py").read_text(encoding="utf-8")
try:
    tree = ast.parse(cost_code_source)
except Exception:
    tree = None
if tree:
    owner_nodes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "FleetOneCostCode"]
    if len(owner_nodes) != 1:
        fail("FleetOneCostCode class count must be exactly 1")
    else:
        attrs = {}
        for item in owner_nodes[0].body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name) and target.id in {"_name", "_inherit"}:
                        try:
                            attrs[target.id] = ast.literal_eval(item.value)
                        except Exception:
                            pass
        inherit = attrs.get("_inherit")
        name = attrs.get("_name")
        if isinstance(inherit, list):
            # Odoo 19 MetaModel requires explicit _name when _inherit is a
            # list.  Using the same target name extends that model in-place and
            # allows mail.thread/activity mixins without a competing table.
            if name != "fleetone.cost.code" or "fleetone.cost.code" not in inherit:
                fail(
                    "FleetOneCostCode multi-inheritance must explicitly extend "
                    f"the same fleetone.cost.code model: name={name!r}, inherit={inherit!r}"
                )
        elif inherit == "fleetone.cost.code":
            if name not in (None, "fleetone.cost.code"):
                fail(f"Unexpected Cost Code model name: {name!r}")
        else:
            fail(f"FleetOneCostCode must extend fleetone.cost.code: {inherit!r}")

if len(constraints) < 2:
    fail(f"Expected Odoo 19 models.Constraint descriptors, found only {len(constraints)}")


# ---------------------------------------------------------------------------
# UI/UX hard gates
# ---------------------------------------------------------------------------
browsed = {
    "fleetone.cost.code": {"form", "list", "search"},
    "fleetone.cost.dimension": {"form", "list", "search"},
    "fleetone.cost.tag": {"form", "list", "search"},
    "fleetone.cost.analytics": {"form", "list", "search"},
}
ui = {model: set() for model in browsed}
actions = set()
menu_action_ids = set()

for path in ROOT.rglob("*.xml"):
    root = ET.fromstring(path.read_text(encoding="utf-8").lstrip("\ufeff"))
    for record in root.findall(".//record"):
        if record.get("model") == "ir.ui.view":
            target_model = next(
                (field.text for field in record.findall("field") if field.get("name") == "model"),
                None,
            )
            arch_field = next(
                (field for field in record.findall("field") if field.get("name") == "arch"),
                None,
            )
            if target_model in ui and arch_field is not None and len(arch_field):
                root_tag = list(arch_field)[0].tag
                if root_tag in {"form", "list", "search"}:
                    ui[target_model].add(root_tag)
        elif record.get("model") == "ir.actions.act_window":
            target_model = next(
                (field.text for field in record.findall("field") if field.get("name") == "res_model"),
                None,
            )
            if target_model in ui:
                actions.add(target_model)
    for menu in root.findall(".//menuitem"):
        if menu.get("action"):
            menu_action_ids.add(menu.get("action").split(".")[-1])

for model, required_kinds in browsed.items():
    missing = sorted(required_kinds - ui[model])
    if missing:
        fail(f"Enterprise UI coverage missing for {model}: {missing}")
    if model not in actions:
        fail(f"Window action missing for independently browsed model: {model}")

# Native Fleet views must use real Odoo 19 owners and preserve their statusbar.
vehicle_views = (ROOT / "views/vehicle_cost_views.xml").read_text(encoding="utf-8")
for required_ref in (
    "fleet.fleet_vehicle_log_services_view_form",
    "fleet.fleet_vehicle_log_services_view_tree",
    "fleet.fleet_vehicle_log_services_view_search",
    "fleet.fleet_vehicle_log_contract_view_form",
    "fleet.fleet_vehicle_log_contract_view_tree",
    "fleet.fleet_vehicle_log_contract_view_search",
):
    if required_ref not in vehicle_views:
        fail(f"Required Odoo 19 Fleet view contract missing: {required_ref}")


# ---------------------------------------------------------------------------
# Documentation / tests / canonical report gate
# ---------------------------------------------------------------------------
required_docs = [
    "README.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "CODEX_REPORT.md",
    "docs/FLEETONE_COST_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
    "docs/FLEETONE_COST_FULL_STRUCTURAL_INVENTORY.md",
    "docs/FLEETONE_COST_FEATURE_PRESERVATION_MATRIX.md",
    "docs/FLEETONE_COST_FLEETWISE_PARITY_MATRIX.md",
    "docs/FLEETONE_COST_UI_UX_MATRIX.md",
    "docs/FLEETONE_COST_ENTERPRISE_COMPLETENESS_MATRIX.md",
    "docs/FLEETONE_COST_DOWNSTREAM_CONTRACT_MATRIX.md",
    "docs/FLEETONE_COST_CHANGE_LOG.md",
    "docs/RUNTIME_TESTING.md",
]
for rel in required_docs:
    if not (ROOT / rel).is_file():
        fail(f"Required enterprise document missing: {rel}")

test_methods = 0
for path in (ROOT / "tests").glob("test_*.py"):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    test_methods += sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )
if test_methods < 12:
    fail(f"Expected at least 12 meaningful test methods, found {test_methods}")

guardrail_text = (ROOT / "docs/FLEETONE_COST_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md").read_text(encoding="utf-8")
for gate in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15):
    if f"HARD GATE {gate}" not in guardrail_text:
        fail(f"Guardrail missing HARD GATE {gate}")
if "HARD GATE 11" in guardrail_text:
    fail("Hard Gate 11 must not be invented")



# Regression gate for the 2026-08-14 Odoo 19 registry failure.
# ORM model definitions in this addon must not use a plain Python helper class
# as an additional direct Python base. Reuse belongs in module helpers or Odoo
# `_inherit`, not `class X(PlainHelper, models.Model)`.
for path in ROOT.rglob("*.py"):
    rel = path.relative_to(ROOT)
    if any(part.startswith("0") for part in rel.parts):
        continue
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(rel))
    except Exception:
        continue
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        bases = [ast.unparse(base) for base in node.bases]
        odoo_bases = {"models.Model", "models.AbstractModel", "models.TransientModel"}
        if len(bases) > 1 and any(base in odoo_bases for base in bases):
            fail(
                "Unsafe direct Python multiple inheritance on Odoo model "
                f"{rel}:{node.name}: {bases}"
            )


# Regression gate for the 2026-08-14 ir.actions.act_window.target runtime failure.
# Odoo 19 accepts only these target values for window actions.
VALID_ACT_WINDOW_TARGETS = {"current", "new", "fullscreen", "main"}
for path in ROOT.rglob("*.xml"):
    rel = path.relative_to(ROOT)
    if any(part.startswith("0") for part in rel.parts):
        continue
    try:
        xml_root = ET.fromstring(
            path.read_text(encoding="utf-8").lstrip("\ufeff\r\n ")
        )
    except Exception:
        continue
    for record in xml_root.findall(".//record"):
        if record.get("model") != "ir.actions.act_window":
            continue
        target_field = record.find("./field[@name='target']")
        if target_field is None:
            continue
        target_value = (target_field.text or "").strip()
        if target_value not in VALID_ACT_WINDOW_TARGETS:
            fail(
                "Invalid Odoo 19 ir.actions.act_window target "
                f"{target_value!r} in {rel}:{record.get('id')}"
            )

if ERRORS:
    print("FLEETONE_COST_SOURCE_STATIC_VALIDATION: FAIL")
    for error in ERRORS:
        print(" -", error)
    raise SystemExit(1)

print("FLEETONE_COST_SOURCE_STATIC_VALIDATION: PASS")
print("ZERO_PREFIX_BACKUP_GATE: PASS")
print("DEPENDENCY_DIRECTION_GATE: PASS")
print("CORE247_DEPENDENCY_GATE: PASS")
print("PYTHON_COMPILE_GATE: PASS")
print("XML_PARSE_GATE: PASS")
print("LEGACY_SQL_CONSTRAINTS_REMAINING: 0")
print("ODOO19_MODELS_CONSTRAINT_GATE: PASS")
print("ODOO19_SEARCH_GROUP_SCHEMA_GATE: PASS")
print("STALE_FLEET_VEHICLE_COST_REFERENCE: 0")
print("ORIGINAL_MODEL_IDENTITY_GATE: PASS")
print("ORIGINAL_METHOD_GATE: PASS")
print("ORIGINAL_XMLID_GATE: PASS")
print("ORIGINAL_ACL_ID_GATE: PASS")
print("CANONICAL_FIELD_REPLACEMENT_GATE: PASS")
print("ENTERPRISE_UI_COVERAGE_GATE: PASS")
print(f"TEST_METHODS_DISCOVERED: {test_methods}")
print("ODOO_MODEL_PYTHON_BASE_LAYOUT_GATE: PASS")
print("ODOO19_ACT_WINDOW_TARGET_GATE: PASS")
print("SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES")

