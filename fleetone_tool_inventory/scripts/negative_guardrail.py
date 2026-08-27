#!/usr/bin/env python3
"""Mutation tests proving the static guardrail rejects important defect classes."""
from __future__ import annotations
import shutil, subprocess, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CASES=[]
def mutate(name, fn): CASES.append((name,fn))
def run(root): return subprocess.run(['python',str(root/'scripts/validate_manifest.py')],cwd=root,text=True,capture_output=True)

def digit(root): (root/'0_runtime_backup.py').write_text('x=1\n')
def legacy(root): (root/'models/common.py').write_text((root/'models/common.py').read_text()+"\n_sql_constraints = []\n")
def unsafe(root): (root/'models/common.py').write_text((root/'models/common.py').read_text()+"\nfrom odoo import models\nclass Bad(models.Model, object):\n    _name='fleetone.bad'\n")
def bad_search(root):
 p=root/'views/tool_inventory_views.xml'; s=p.read_text(); s=s.replace('<group><filter name="group_state"','<group string="Bad"><filter name="group_state"',1); p.write_text(s)
def later_dep(root):
 p=root/'__manifest__.py'; s=p.read_text().replace('"fleetone_inventory",','"fleetone_inventory",\n        "fleetone_tool",',1); p.write_text(s)
def method_loss(root):
 p=root/'models/tool_inventory.py'; s=p.read_text().replace('def _prepare_tool_snapshot_vals(', 'def _prepare_tool_snapshot_vals_REMOVED(',1); p.write_text(s)
def hr_field_loss(root):
 p=root/'models/hr_employee_inherit.py'; s=p.read_text().replace('tracker_enabled = fields.Boolean(', 'tracker_enabled_REMOVED = fields.Boolean(',1); p.write_text(s)
def fake_future(root):
 p=root/'models/tool_inventory.py'; s=p.read_text().replace('    # ------------------------------------------------------------------\n    # Addon #30 owned enterprise fields','    current_assignment_id = fields.Many2one("fleetone.tool.assignment")\n\n    # ------------------------------------------------------------------\n    # Addon #30 owned enterprise fields',1); p.write_text(s)
def inline_bad(root):
 p=root/'views/tool_inventory_views.xml'; s=p.read_text().replace('<field name="movement_type" widget="badge"/>','<field name="nonexistent_child_field"/>',1); p.write_text(s)
def tree_bad(root):
 p=root/'views/tool_category_views.xml'; s=p.read_text().replace('<list>','<tree>',1).replace('</list>','</tree>',1); p.write_text(s)
for item in [('DIGIT_BACKUP',digit),('LEGACY_SQL_CONSTRAINT',legacy),('UNSAFE_ORM_MULTIPLE_BASE',unsafe),('ODOO19_SEARCH_GROUP',bad_search),('LATER_ADDON_DEPENDENCY',later_dep),('TOOL_HANDOFF_METHOD_LOSS',method_loss),('HR_HANDOFF_FIELD_LOSS',hr_field_loss),('FUTURE_RELATION_FAKE',fake_future),('INLINE_RELATIONAL_CHILD_FIELD',inline_bad),('LEGACY_TREE_VIEW',tree_bad)]: mutate(*item)

results=[]
for name,fn in CASES:
    with tempfile.TemporaryDirectory(prefix='toolinv_neg_') as td:
        dst=Path(td)/'fleetone_tool_inventory'; shutil.copytree(ROOT,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.pyo'))
        fn(dst); proc=run(dst)
        ok=proc.returncode!=0
        tail=' | '.join((proc.stdout+proc.stderr).strip().splitlines()[:2])
        results.append((name,ok,tail))
print('FLEETONE_TOOL_INVENTORY_NEGATIVE_GUARDRAIL_VALIDATION')
for name,ok,tail in results: print(f"{name}: {'PASS' if ok else 'FAIL'} — {tail[:240]}")
print('NEGATIVE_FAILURE_CLASSES:',len(results))
print('NEGATIVE_GUARDRAIL_VALIDATION:', 'PASS' if all(x[1] for x in results) else 'FAIL')
raise SystemExit(0 if all(x[1] for x in results) else 1)
