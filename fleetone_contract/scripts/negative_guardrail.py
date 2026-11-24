
#!/usr/bin/env python3
"""Mutation tests proving that critical Contract guardrail classes fail closed."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_validator(root: Path):
    proc = subprocess.run(
        ["python", str(root / "scripts" / "validate_manifest.py")],
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return proc.returncode, proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""


def mutate_and_expect_failure(name, fn):
    with tempfile.TemporaryDirectory(prefix="fleetone_contract_guard_") as temp:
        root = Path(temp) / "fleetone_contract"
        shutil.copytree(ROOT, root)
        fn(root)
        code, tail = run_validator(root)
        if code == 0:
            raise SystemExit(f"FAIL: mutation {name} was not rejected")
        print(f"{name}: PASS — validator return={code}; {tail}")


def main():
    tests = []
    tests.append(("DIGIT_BACKUP", lambda r: (r / "0_backup.py").write_text("# backup\n")))
    tests.append(("LEGACY_SQL_CONSTRAINT", lambda r: (r / "models" / "common.py").write_text((r / "models" / "common.py").read_text() + "\n_sql_constraints = []\n")))
    tests.append(("UNSAFE_ORM_MULTIPLE_BASE", lambda r: (r / "models" / "common.py").write_text((r / "models" / "common.py").read_text() + "\nfrom odoo import models\nclass Bad(models.Model, object):\n    _name = 'x.bad.contract'\n")))
    tests.append(("LEGACY_TREE_VIEW", lambda r: (r / "views" / "contract_views.xml").write_text((r / "views" / "contract_views.xml").read_text().replace("<list decoration-success", "<tree decoration-success", 1))))
    tests.append(("ODOO19_SEARCH_GROUP", lambda r: (r / "views" / "contract_views.xml").write_text((r / "views" / "contract_views.xml").read_text().replace("<group>", '<group string="Bad">', 1))))
    tests.append(("LATER_ADDON_DEPENDENCY", lambda r: (r / "__manifest__.py").write_text((r / "__manifest__.py").read_text().replace('        "fleetone_tool",\n', '        "fleetone_tool",\n        "fleetone_insurance",\n', 1))))
    tests.append(("CORE247_DEPENDENCY", lambda r: (r / "__manifest__.py").write_text((r / "__manifest__.py").read_text().replace('        "fleetone_tool",\n', '        "fleetone_tool",\n        "core247_base",\n', 1))))
    tests.append(("TRACKER_BRIDGE_FIELD_LOSS", lambda r: (r / "models" / "tracker_history_inherit_contract.py").write_text((r / "models" / "tracker_history_inherit_contract.py").read_text().replace("contract_bridge_note = fields.Text", "contract_bridge_note_REMOVED = fields.Text", 1))))
    tests.append(("TRACKER_BRIDGE_METHOD_LOSS", lambda r: (r / "models" / "tracker_history_inherit_contract.py").write_text((r / "models" / "tracker_history_inherit_contract.py").read_text().replace("def action_prepare_contract_bridge(", "def action_prepare_contract_bridge_REMOVED(", 1))))
    tests.append(("TRACKER_PAYLOAD_KEY_LOSS", lambda r: (r / "models" / "tracker_history_inherit_contract.py").write_text((r / "models" / "tracker_history_inherit_contract.py").read_text().replace('"earnings_computation_state": self.earnings_computation_state,', '"earnings_computation_state_REMOVED": self.earnings_computation_state,', 1))))
    tests.append(("POSTGRES_M2M_IDENTIFIER", lambda r: (r / "models" / "common.py").write_text((r / "models" / "common.py").read_text() + "\nfrom odoo import fields, models\nclass LongRel(models.Model):\n    _name='x.contract.longrel'\n    x_ids=fields.Many2many('res.partner','xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx','x_id','p_id')\n")))
    def reduce_tests(r):
        for p in (r / "tests").glob("test_*.py"):
            if p.name != "test_contract_core.py":
                p.unlink()
    tests.append(("TEST_FLOOR", reduce_tests))

    for name, fn in tests:
        mutate_and_expect_failure(name, fn)
    print(f"NEGATIVE_FAILURE_CLASSES: {len(tests)}")
    print("NEGATIVE_GUARDRAIL_VALIDATION: PASS")


if __name__ == "__main__":
    main()

