#!/usr/bin/env python3
"""Mutation tests proving FleetOne Compliance hard gates fail closed."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]


def run_validator(root: Path):
    process = subprocess.run(
        ["python3", str(root / "scripts" / "validate_manifest.py")],
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    lines = process.stdout.strip().splitlines()
    tail = lines[-1] if lines else ""
    return process.returncode, tail


def mutate(name: str, fn) -> None:
    with tempfile.TemporaryDirectory(prefix="fleetone_comp_guard_") as tmp:
        candidate = Path(tmp) / "fleetone_compliance"
        shutil.copytree(ROOT, candidate)
        fn(candidate)
        code, tail = run_validator(candidate)
        if code == 0:
            raise SystemExit(f"FAIL: mutation {name} was not rejected")
        print(f"{name}: PASS — validator return={code}; {tail}")


def remove_event_search_view(root: Path) -> None:
    path = root / "views" / "compliance_event_views.xml"
    tree = etree.parse(str(path))
    records = tree.xpath("//record[@id='view_compliance_event_search']")
    if not records:
        raise RuntimeError("event search view mutation target missing")
    records[0].getparent().remove(records[0])
    tree.write(str(path), encoding="utf-8", xml_declaration=True, pretty_print=True)


def main() -> None:
    cases = [
        (
            "DIGIT_BACKUP",
            lambda root: (root / "0_backup.py").write_text("# forbidden backup\n"),
        ),
        (
            "LEGACY_SQL_CONSTRAINT",
            lambda root: (root / "models" / "common.py").write_text(
                (root / "models" / "common.py").read_text()
                + "\n_sql_constraints = []\n"
            ),
        ),
        (
            "UNSAFE_ORM_MULTIPLE_BASE",
            lambda root: (root / "models" / "common.py").write_text(
                (root / "models" / "common.py").read_text()
                + "\nfrom odoo import models\n"
                + "class BadCompliance(models.Model, object):\n"
                + "    _name = 'fleetone.compliance.bad'\n"
            ),
        ),
        (
            "LEGACY_TREE_VIEW",
            lambda root: (root / "views" / "compliance_task_views.xml").write_text(
                (root / "views" / "compliance_task_views.xml")
                .read_text()
                .replace("<list", "<tree", 1)
                .replace("</list>", "</tree>", 1)
            ),
        ),
        (
            "ODOO19_SEARCH_GROUP",
            lambda root: (root / "views" / "compliance_task_views.xml").write_text(
                (root / "views" / "compliance_task_views.xml")
                .read_text()
                .replace("<group>", '<group string="Legacy Group">', 1)
            ),
        ),
        (
            "LATER_ADDON_DEPENDENCY",
            lambda root: (root / "__manifest__.py").write_text(
                (root / "__manifest__.py")
                .read_text()
                .replace(
                    '        "fleetone_violation", "fleetone_contract", "fleetone_insurance",\n',
                    '        "fleetone_violation", "fleetone_contract", "fleetone_insurance",\n        "fleetone_alerts",\n',
                    1,
                )
            ),
        ),
        (
            "CORE247_DEPENDENCY",
            lambda root: (root / "__manifest__.py").write_text(
                (root / "__manifest__.py")
                .read_text()
                .replace(
                    '        "fleetone_violation", "fleetone_contract", "fleetone_insurance",\n',
                    '        "fleetone_violation", "fleetone_contract", "fleetone_insurance",\n        "core247_base",\n',
                    1,
                )
            ),
        ),
        (
            "TRACKER_BRIDGE_METHOD_LOSS",
            lambda root: (root / "models" / "tracker_unit_inherit.py").write_text(
                (root / "models" / "tracker_unit_inherit.py")
                .read_text()
                .replace(
                    "def _prepare_compliance_bridge_payload(",
                    "def _prepare_compliance_bridge_payload_REMOVED(",
                    1,
                )
            ),
        ),
        (
            "TRACKER_PAYLOAD_KEY_LOSS",
            lambda root: (root / "models" / "tracker_unit_inherit.py").write_text(
                (root / "models" / "tracker_unit_inherit.py")
                .read_text()
                .replace('"history_count":', '"history_count_REMOVED":', 1)
            ),
        ),
        (
            "HISTORICAL_ACL_LOSS",
            lambda root: (root / "security" / "ir.model.access.csv").write_text(
                (root / "security" / "ir.model.access.csv")
                .read_text()
                .replace(
                    "access_fleetone_compliance_fleetone_compliance",
                    "access_fleetone_compliance_REMOVED",
                    1,
                )
            ),
        ),
        (
            "INLINE_CHILD_FIELD",
            lambda root: (root / "views" / "compliance_audit_views.xml").write_text(
                (root / "views" / "compliance_audit_views.xml")
                .read_text()
                .replace(
                    '<field name="checklist_id" optional="show"/>',
                    '<field name="nonexistent_child_field" optional="show"/>',
                    1,
                )
            ),
        ),
        (
            "INLINE_CHILD_BUTTON_METHOD",
            lambda root: (root / "views" / "compliance_audit_views.xml").write_text(
                (root / "views" / "compliance_audit_views.xml")
                .read_text()
                .replace('name="action_pass"', 'name="action_pass_missing"', 1)
            ),
        ),
        (
            "POSTGRES_M2M_IDENTIFIER",
            lambda root: (root / "models" / "common.py").write_text(
                (root / "models" / "common.py").read_text()
                + "\nfrom odoo import fields, models\n"
                + "class LongComplianceRelation(models.Model):\n"
                + "    _name = 'fleetone.compliance.long.relation'\n"
                + "    partner_ids = fields.Many2many(\n"
                + "        'res.partner',\n"
                + "        'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',\n"
                + "        'record_id', 'partner_id'\n"
                + "    )\n"
            ),
        ),
        ("MANDATORY_SEARCH_VIEW_LOSS", remove_event_search_view),
        (
            "HR_EMPLOYEE_INTEGRATION_LOSS",
            lambda root: (root / "models" / "hr_employee_inherit.py").write_text(
                (root / "models" / "hr_employee_inherit.py")
                .read_text()
                .replace('_inherit = "hr.employee"', '_inherit = "hr.employee.removed"', 1)
            ),
        ),
        (
            "AUDIT_CHECKLIST_EXPANSION_LOSS",
            lambda root: (root / "models" / "compliance_audit.py").write_text(
                (root / "models" / "compliance_audit.py")
                .read_text()
                .replace(
                    "def _prepare_task_checklist_line_vals(",
                    "def _prepare_task_checklist_line_vals_REMOVED(",
                    1,
                )
            ),
        ),
        (
            "CONFIGURATION_CONSUMER_LOSS",
            lambda root: (root / "wizards" / "compliance_wizards.py").write_text(
                (root / "wizards" / "compliance_wizards.py")
                .read_text()
                .replace(
                    "fleetone_compliance.default_due_days",
                    "fleetone_compliance.default_due_days_REMOVED",
                    1,
                )
            ),
        ),
        (
            "DYNAMIC_EVAL_ENGINE",
            lambda root: (root / "models" / "common.py").write_text(
                (root / "models" / "common.py").read_text()
                + "\ndef bad_dynamic_rule():\n    return eval('1 + 1')\n"
            ),
        ),
    ]

    for name, mutation in cases:
        mutate(name, mutation)
    print(f"NEGATIVE_FAILURE_CLASSES: {len(cases)}")
    print("NEGATIVE_GUARDRAIL_VALIDATION: PASS")


if __name__ == "__main__":
    main()

