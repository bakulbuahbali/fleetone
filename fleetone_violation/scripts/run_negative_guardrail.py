#!/usr/bin/env python3
"""Inject known regressions and prove validate_manifest.py rejects each family."""
from __future__ import annotations
import shutil, subprocess, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def run_case(name, mutate):
    with tempfile.TemporaryDirectory(prefix='f1viol_neg_') as td:
        dst=Path(td)/'fleetone_violation';shutil.copytree(ROOT,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.pyo'))
        mutate(dst)
        cp=subprocess.run(['python3',str(dst/'scripts/validate_manifest.py')],text=True,capture_output=True)
        first=next((line for line in (cp.stdout+cp.stderr).splitlines() if line.startswith('FAIL:')), 'validator returned failure')
        ok=cp.returncode!=0
        return f"{name}: {'PASS' if ok else 'FAIL'} — return={cp.returncode}; {first}"

def replace(path,old,new):
    s=path.read_text();
    if old not in s: raise RuntimeError(f'mutation token not found in {path}: {old}')
    path.write_text(s.replace(old,new,1))

cases=[]
cases.append(('DIGIT_BACKUP',lambda d:(d/'0_runtime_backup.py').write_text('x=1\n')))
cases.append(('LEGACY_SQL_CONSTRAINT',lambda d:(d/'models/common.py').write_text((d/'models/common.py').read_text()+"\n# _sql_constraints regression\n")))
cases.append(('LATER_ADDON_DEPENDENCY',lambda d:replace(d/'__manifest__.py','"fleetone_payroll_time",','"fleetone_payroll_time",\n        "fleetone_tool_inventory",')))
cases.append(('DRIVER_HANDOFF_FIELD_LOSS',lambda d:replace(d/'models/driver_violation.py','    notes = fields.Text(string="Notes")\n','')))
cases.append(('DRIVER_HANDOFF_METHOD_LOSS',lambda d:replace(d/'models/driver_violation.py','    def action_mark_paid(self):\n','    def action_mark_paid_removed(self):\n')))
cases.append(('LINE_HANDOFF_FIELD_LOSS',lambda d:replace(d/'models/driver_violation.py','    is_payroll_deduct = fields.Boolean(\n','    is_payroll_deduct_removed = fields.Boolean(\n')))
cases.append(('TRACKER_BRIDGE_LOSS',lambda d:replace(d/'models/tracker_unit_inherit.py','def _prepare_violation_bridge_payload','def _prepare_tracker_payload')))
cases.append(('ODOO19_SEARCH_GROUP',lambda d:replace(d/'views/driver_violation_views.xml','<group><filter name="group_state"','<group string="Legacy"><filter name="group_state"')))
cases.append(('POSTGRES_IDENTIFIER',lambda d:replace(d/'wizards/violation_bulk_action_wizard.py','"f1_violation_bulk_wiz_rel"','"this_relation_name_is_deliberately_far_too_long_for_postgresql_identifier_safety_violation"')))
cases.append(('INLINE_CHILD_FIELD',lambda d:replace(d/'views/driver_violation_views.xml','<field name="outstanding_amount" readonly="1"/>','<field name="nonexistent_child_field"/>')))
cases.append(('PUBLIC_CONTROLLER',lambda d:(d/'controllers').mkdir()))

print('FLEETONE_VIOLATION_NEGATIVE_GUARDRAIL_VALIDATION')
all_ok=True
for name,mutate in cases:
    result=run_case(name,mutate);print(result)
    if ': FAIL' in result: all_ok=False
print('NEGATIVE_FAILURE_CLASSES:',len(cases))
print('NEGATIVE_GUARDRAIL_VALIDATION:', 'PASS' if all_ok else 'FAIL')
raise SystemExit(0 if all_ok else 1)
