#!/usr/bin/env python3
"""Static hard-gate verifier for QueryOne source packaging.

This intentionally does not pretend to replace a real Odoo 19 install/upgrade/test.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def verify_manifest() -> None:
    manifest = ROOT / "__manifest__.py"
    data = ast.literal_eval(manifest.read_text(encoding="utf-8"))
    if data.get("version") != "19.0.2.0.0":
        fail("Manifest version must be 19.0.2.0.0 for this corrected runtime baseline.")
    if "base" not in data.get("depends", []):
        fail("Manifest must depend on base.")
    forbidden = {"fleetone", "clinicone", "onehr", "manufactureone"}
    if forbidden.intersection(data.get("depends", [])):
        fail("QueryOne core must not depend on business suites.")
    for relpath in data.get("data", []):
        if not (ROOT / relpath).exists():
            fail(f"Manifest data file is missing: {relpath}")

    params = (ROOT / "data" / "queryone_parameters.xml").read_text(encoding="utf-8")
    if "<field name=\"value\">production</field>" not in params:
        fail("Fresh QueryOne install must default to the fail-safe Production environment.")


def verify_python() -> None:
    forbidden_fragments = ["eval(", "exec(", "os.system(", "subprocess.", ".commit(", ".rollback(", "while True"]
    allowed_direct_sql = {ROOT / "services" / "sql_executor.py"}
    for path in ROOT.rglob("*.py"):
        if path.name == "verify_guardrails.py":
            continue
        text = path.read_text(encoding="utf-8")
        try:
            ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            fail(f"Python syntax error in {path.relative_to(ROOT)}: {exc}")
            continue
        for fragment in forbidden_fragments:
            if fragment in text:
                fail(f"Forbidden runtime pattern '{fragment}' in {path.relative_to(ROOT)}")
        if ".cr.execute(" in text or "env.cr.execute(" in text:
            if path not in allowed_direct_sql:
                fail(f"Direct SQL exists outside the dedicated SQL executor: {path.relative_to(ROOT)}")
        if path.parent == ROOT / "models" and "tracking=" in text:
            fail(
                "Unsupported tracking= field parameter found on a QueryOne core model without mail.thread: "
                + str(path.relative_to(ROOT))
            )



def verify_company_field_convention() -> None:
    """Odoo 19: the primary company_id field itself must never use check_company=True.

    check_company=True belongs on other relational fields whose comodel carries a company_id.
    Putting it on Many2one('res.company') makes Odoo synthesize a domain against
    res.company.company_id, which does not exist.
    """
    for path in list((ROOT / "models").glob("*.py")) + list((ROOT / "wizard").glob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            is_many2one = (
                isinstance(func, ast.Attribute)
                and func.attr == "Many2one"
                and isinstance(func.value, ast.Name)
                and func.value.id == "fields"
            )
            if not is_many2one or not node.args:
                continue
            first = node.args[0]
            if not (isinstance(first, ast.Constant) and first.value == "res.company"):
                continue
            for kw in node.keywords:
                if kw.arg == "check_company" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    fail(
                        "Odoo 19-invalid check_company=True on Many2one('res.company'): "
                        + str(path.relative_to(ROOT))
                    )

def verify_xml() -> None:
    exposed_models = set()
    search_models = set()
    for path in ROOT.rglob("*.xml"):
        try:
            tree = etree.parse(str(path))
        except Exception as exc:  # pragma: no cover - script reports source defect
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
            continue
        raw = path.read_text(encoding="utf-8")
        # Odoo XML loader expands %(external_id)s-style tokens inside XML data.
        # View examples/placeholders must never use Python/psycopg named-bind syntax
        # directly because %(company_id)s is interpreted as module XML ID company_id.
        if "%(" in raw:
            fail(
                "Unsafe Odoo XML interpolation token '%(' found; use neutral example text "
                "inside XML views/data: " + str(path.relative_to(ROOT))
            )
        if "<tree" in raw:
            fail(f"Legacy <tree> view found; Odoo 19 requires <list>: {path.relative_to(ROOT)}")
        # Odoo 19 removed res.groups.category_id in favor of res.groups.privilege.
        for group_record in tree.xpath("//record[@model='res.groups']"):
            if group_record.xpath("./field[@name='category_id']"):
                fail(
                    "Odoo 19-invalid res.groups.category_id found; use privilege_id: "
                    + str(path.relative_to(ROOT))
                )
            if not group_record.xpath("./field[@name='privilege_id']"):
                fail(
                    "QueryOne res.groups record missing Odoo 19 privilege_id: "
                    + str(path.relative_to(ROOT))
                )
        for record in tree.xpath("//record[@model='ir.actions.act_window']"):
            model_fields = record.xpath("./field[@name='res_model']/text()")
            modes = record.xpath("./field[@name='view_mode']/text()")
            if model_fields and modes and "list" in modes[0].split(","):
                model = model_fields[0].strip()
                if model.startswith("queryone."):
                    exposed_models.add(model)
        for record in tree.xpath("//record[@model='ir.ui.view']"):
            model_fields = record.xpath("./field[@name='model']/text()")
            arch = record.xpath("./field[@name='arch']")
            if model_fields and arch and arch[0].xpath(".//search"):
                search_models.add(model_fields[0].strip())
            # Odoo 19 search-view RNG: <group> is structural only and accepts no attributes.
            for search_group in arch[0].xpath(".//search/group") if arch else []:
                if search_group.attrib:
                    fail(
                        "Odoo 19-invalid attributes on <search>/<group>: "
                        + str(path.relative_to(ROOT))
                        + f" -> {dict(search_group.attrib)}"
                    )
    missing = sorted(exposed_models - search_models - {"queryone.scenario.step"})
    if missing:
        fail("Exposed list models missing explicit search view: " + ", ".join(missing))


def verify_required_docs() -> None:
    required_docs = [
        "AGENTS.md",
        "docs/QueryOne_Master_Specification_Odoo19CE.md",
        "docs/ENTERPRISE_DEVELOPMENT_GUARDRAIL.md",
        "docs/ENTERPRISE_COMPLETENESS_MATRIX.md",
        "docs/STRUCTURAL_INVENTORY.md",
        "docs/UI_UX_MATRIX.md",
        "docs/IMPLEMENTATION_SCOPE.md",
        "docs/BRIDGE_HANDLER_API.md",
        "README.md",
    ]
    for relpath in required_docs:
        if not (ROOT / relpath).exists():
            fail(f"Required enterprise documentation missing: {relpath}")

    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8") if (ROOT / "AGENTS.md").exists() else ""
    if "PROJECT IDENTITY PREFLIGHT — HARD GATE 0" not in agents:
        fail("AGENTS.md is missing Hard Gate 0 Project Identity Preflight.")
    for gate in range(1, 16):
        if f"HARD GATE {gate} —" not in agents:
            fail(f"AGENTS.md is missing Hard Gate {gate}.")



def verify_local_xml_references() -> None:
    xml_paths = list(ROOT.rglob("*.xml"))
    local_ids: set[str] = set()
    parsed = {}
    for path in xml_paths:
        try:
            tree = etree.parse(str(path))
        except Exception:
            continue
        parsed[path] = tree
        for element in tree.xpath("//*[@id]"):
            if element.get("id"):
                local_ids.add(element.get("id"))

    for path, tree in parsed.items():
        for element in tree.xpath("//*[@ref]"):
            ref = element.get("ref") or ""
            if ref.startswith("queryone."):
                local = ref.split(".", 1)[1]
                if local not in local_ids:
                    fail(f"Unknown QueryOne XML reference {ref} in {path.relative_to(ROOT)}")
            elif "." not in ref and not ref.startswith("model_") and ref not in local_ids:
                fail(f"Unknown local XML reference {ref} in {path.relative_to(ROOT)}")

        for attribute in ("action", "parent"):
            for element in tree.xpath(f"//menuitem[@{attribute}]"):
                ref = element.get(attribute) or ""
                if ref.startswith("base."):
                    continue
                local = ref.split(".", 1)[1] if ref.startswith("queryone.") else ref
                if local not in local_ids:
                    fail(
                        f"Unknown local menu {attribute} reference {ref} in {path.relative_to(ROOT)}"
                    )


def verify_test_inventory() -> None:
    tests = sorted((ROOT / "tests").glob("test_*.py"))
    if len(tests) < 6:
        fail("Enterprise baseline requires the QueryOne native test inventory.")
    corpus = "\n".join(path.read_text(encoding="utf-8") for path in tests)
    for evidence in [
        "test_query_user_cannot_approve",
        "test_multi_statement_is_rejected",
        "test_parameterized_select_returns_bounded_result",
        "test_orm_create_uses_business_orm",
        "test_whole_scenario_rolls_back_prior_business_step",
        "test_reset_deletes_only_provenance_owned_record",
        "test_resettable_demo_rejects_updated_provenance",
    ]:
        if evidence not in corpus:
            fail(f"Mandatory regression evidence missing: {evidence}")

def main() -> int:
    verify_manifest()
    verify_python()
    verify_company_field_convention()
    verify_xml()
    verify_local_xml_references()
    verify_required_docs()
    verify_test_inventory()
    if ERRORS:
        print("QUERYONE_GUARDRAILS: FAIL")
        for item in ERRORS:
            print(f" - {item}")
        return 1
    print("QUERYONE_GUARDRAILS: PASS")
    print("Static gates passed. Native Odoo 19 install/upgrade/tests are still required before runtime PASS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
