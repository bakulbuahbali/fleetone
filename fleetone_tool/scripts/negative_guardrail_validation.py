#!/usr/bin/env python3
"""Mutation-style checks proving the validator rejects important defect families."""
from __future__ import annotations
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_REL = Path("scripts/validate_manifest.py")

mutations = []

def add(name, mutate):
    mutations.append((name, mutate))

add("DIGIT_BACKUP", lambda r: (r / "0_runtime_backup.py").write_text("# backup\n"))
add("LEGACY_SQL_CONSTRAINT", lambda r: (r / "models/common.py").write_text((r / "models/common.py").read_text() + "\n# _sql_constraints = []\n"))
add("LEGACY_TREE_VIEW", lambda r: (r / "views/tool_kit_views.xml").write_text((r / "views/tool_kit_views.xml").read_text().replace("<list", "<tree", 1).replace("</list>", "</tree>", 1)))
add("LATER_ADDON_DEPENDENCY", lambda r: (r / "__manifest__.py").write_text((r / "__manifest__.py").read_text().replace('"fleetone_tool_inventory",', '"fleetone_tool_inventory",\n        "fleetone_contract",', 1)))
add("CORE247_DEPENDENCY", lambda r: (r / "__manifest__.py").write_text((r / "__manifest__.py").read_text().replace('"fleetone_tool_inventory",', '"fleetone_tool_inventory",\n        "core247_base",', 1)))
add("TOOL_KIT_FIELD_LOSS", lambda r: (r / "models/tool_kit.py").write_text((r / "models/tool_kit.py").read_text().replace("mandatory_assignment = fields.Boolean(", "mandatory_assignment_REMOVED = fields.Boolean(", 1)))
add("TOOL_KIT_METHOD_LOSS", lambda r: (r / "models/tool_kit.py").write_text((r / "models/tool_kit.py").read_text().replace("def action_retire_kit(self):", "def action_retire_kit_REMOVED(self):", 1)))
add("DEFERRED_RELATION_LOSS", lambda r: (r / "models/tool_inventory_inherit.py").write_text((r / "models/tool_inventory_inherit.py").read_text().replace("preferred_tool_kit_id = fields.", "preferred_tool_kit_REMOVED = fields.", 1)))
add("TRACKER_HANDOFF_LOSS", lambda r: (r / "models/tracker_unit_inherit.py").write_text((r / "models/tracker_unit_inherit.py").read_text().replace("def action_open_tool_assignments", "def action_open_custody_REMOVED", 1)))
add("ODOO19_SEARCH_GROUP", lambda r: (r / "views/tool_assignment_views.xml").write_text((r / "views/tool_assignment_views.xml").read_text().replace("<group>", '<group string="Legacy">', 1)))
add("INLINE_RELATIONAL_CHILD_FIELD", lambda r: (r / "views/tool_assignment_views.xml").write_text((r / "views/tool_assignment_views.xml").read_text().replace('<field name="tool_inventory_id"', '<field name="nonexistent_child_field"', 1)))
add("POSTGRES_M2M_IDENTIFIER", lambda r: (r / "models/tool_assignment.py").write_text((r / "models/tool_assignment.py").read_text().replace('"fo_tool_asg_inv_rel"', '"' + ('x'*64) + '"', 1)))

print("FLEETONE_TOOL_NEGATIVE_GUARDRAIL_VALIDATION")
passed = 0
for name, mutate in mutations:
    with tempfile.TemporaryDirectory(prefix="fleetone_tool_neg_") as temp:
        copy = Path(temp) / "fleetone_tool"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "SOURCE_STATIC_VALIDATION.txt", "NEGATIVE_GUARDRAIL_VALIDATION.txt"))
        mutate(copy)
        proc = subprocess.run([sys.executable, str(copy / VALIDATOR_REL)], capture_output=True, text=True)
        ok = proc.returncode != 0
        if ok:
            passed += 1
        msg = (proc.stderr or proc.stdout).strip().splitlines()[-1] if (proc.stderr or proc.stdout).strip() else "no output"
        print(f"{name}: {'PASS' if ok else 'FAIL'} — {msg}")
print(f"NEGATIVE_FAILURE_CLASSES: {len(mutations)}")
print(f"NEGATIVE_GUARDRAIL_VALIDATION: {'PASS' if passed == len(mutations) else 'FAIL'}")
raise SystemExit(0 if passed == len(mutations) else 1)
