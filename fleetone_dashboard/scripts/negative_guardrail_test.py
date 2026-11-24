#!/usr/bin/env python3
from __future__ import annotations
import shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; VALIDATOR='scripts/validate_manifest.py'
def replace(path,old,new):
    text=path.read_text(encoding='utf-8')
    if old not in text: raise RuntimeError(f'mutation anchor missing: {old} in {path}')
    path.write_text(text.replace(old,new,1),encoding='utf-8')
def run_case(name,mutate):
    with tempfile.TemporaryDirectory(prefix='fo_dash_neg_') as td:
        dst=Path(td)/'fleetone_dashboard'; shutil.copytree(ROOT,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','SOURCE_STATIC_VALIDATION.txt','PREDECESSOR_STATIC_VALIDATION.txt','NEGATIVE_GUARDRAIL_VALIDATION.txt'))
        mutate(dst)
        proc=subprocess.run([sys.executable,str(dst/VALIDATOR)],capture_output=True,text=True)
        if proc.returncode==0:
            print(f'FAIL: mutation {name} was not rejected',file=sys.stderr); sys.exit(1)
        line=(proc.stderr or proc.stdout).strip().splitlines()[-1]
        print(f'{name}: PASS — validator return={proc.returncode}; {line}')
cases=[
 ('DIGIT_BACKUP',lambda d:(d/'0_runtime_backup.py').write_text('# backup\n')),
 ('LEGACY_SQL_CONSTRAINT',lambda d:(d/'models/dashboard_tile.py').write_text((d/'models/dashboard_tile.py').read_text()+"\n_sql_constraints=[]\n")),
 ('LATER_ADDON_DEPENDENCY',lambda d:replace(d/'__manifest__.py','"fleetone_tracker", "fleetone_alerts", "fleetone_reporting"','"fleetone_tracker", "fleetone_alerts", "fleetone_reporting", "fleetone_integration"')),
 ('CORE247_DEPENDENCY',lambda d:replace(d/'__manifest__.py','"base", "web", "mail"','"base", "web", "mail", "core247_base"')),
 ('TRACKER_METHOD_LOSS',lambda d:replace(d/'models/tracker_unit_inherit.py','def _prepare_dashboard_bridge_payload','def _prepare_dashboard_bridge_payload_removed')),
 ('TRACKER_KEY_LOSS',lambda d:replace(d/'models/tracker_unit_inherit.py','"current_earned_amount": self.current_earned_amount,','"current_earned_amount_removed": self.current_earned_amount,')),
 ('BRIDGE_FIELD_LOSS',lambda d:replace(d/'models/tracker_rate_dashboard_bridge.py','prepared_for_variance_analysis = fields.Boolean','prepared_for_variance_analysis_removed = fields.Boolean')),
 ('BRIDGE_METHOD_LOSS',lambda d:replace(d/'models/tracker_rate_dashboard_bridge.py','def rebuild_snapshot','def rebuild_snapshot_removed')),
 ('HISTORICAL_ACL_LOSS',lambda d:replace(d/'security/ir.model.access.csv','access_fleetone_dashboard_fleetone_dashboard,','access_fleetone_dashboard_old_removed,')),
 ('ODOO19_TREE_TAG',lambda d:(replace(d/'views/dashboard_tile_views.xml','<list>','<tree>'),replace(d/'views/dashboard_tile_views.xml','</list>','</tree>'))),
 ('ODOO19_SEARCH_GROUP',lambda d:replace(d/'views/dashboard_saved_view_views.xml','<group><filter name="group_workspace"','<group string="Legacy"><filter name="group_workspace"')),
 ('UNSAFE_ORM_MULTIPLE_BASE',lambda d:replace(d/'models/dashboard_saved_view.py','class FleetoneDashboardSavedView(models.Model):','class FleetoneDashboardSavedView(models.Model, object):')),
 ('POSTGRES_M2M_IDENTIFIER',lambda d:replace(d/'models/dashboard_tile.py','    description = fields.Text()','    description = fields.Text()\n    bad_identifier_ids = fields.Many2many(\"res.users\", \"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\")')),
 ('SEARCH_VIEW_LOSS',lambda d:replace(d/'views/dashboard_saved_view_views.xml','<field name="model">fleetone.dashboard.saved.view</field>','<field name="model">fleetone.dashboard.saved.view.missing</field>')),
 ('INLINE_CHILD_FIELD',lambda d:replace(d/'views/dashboard_refresh_run_views.xml','<field name="tile_id"/><field name="value"/>','<field name="missing_child_field"/><field name="value"/>')),
 ('DUPLICATE_XML_ID',lambda d:replace(d/'views/dashboard_tile_views.xml','id="view_dashboard_tile_list"','id="view_dashboard_tile_search"')),
 ('PREDECESSOR_OWNER_REDEFINITION',lambda d:(d/'models/bad_owner.py').write_text('from odoo import models\nclass Bad(models.Model):\n    _name="fleetone.reporting.kpi"\n')),
 ('CLIENT_ACTION_TAG_LOSS',lambda d:replace(d/'views/dashboard_client_action.xml','fleetone_dashboard.enterprise_dashboard','fleetone_dashboard.removed_dashboard')),
 ('ARBITRARY_SAFE_EVAL',lambda d:(d/'models/unsafe_dynamic.py').write_text('from odoo.tools.safe_eval import safe_eval\ndef bad(x): return safe_eval(x)\n')),
 ('ARBITRARY_SOURCE_MODEL',lambda d:(d/'models/dashboard_tile.py').write_text((d/'models/dashboard_tile.py').read_text()+"\nsource_model = fields.Char()\n")),
 ('SOURCE_ADAPTER_LOSS',lambda d:replace(d/'models/dashboard_tile.py','("critical_alerts", "Critical Alerts"),','("critical_alerts_removed", "Critical Alerts"),')),
 ('OWL_REGISTRATION_LOSS',lambda d:replace(d/'static/src/js/dashboard.esm.js','registry.category("actions").add','registry.category("removed").add')),
]
print('FLEETONE_DASHBOARD_NEGATIVE_GUARDRAIL_VALIDATION')
for name,mutate in cases: run_case(name,mutate)
print(f'NEGATIVE_FAILURE_CLASSES: {len(cases)}')
print('NEGATIVE_GUARDRAIL_VALIDATION: PASS')

