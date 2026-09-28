#!/usr/bin/env python3
from __future__ import annotations
import shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VALIDATOR='scripts/validate_manifest.py'

def replace(path, old, new):
    text=path.read_text(encoding='utf-8')
    if old not in text: raise RuntimeError(f'mutation anchor missing: {old} in {path}')
    path.write_text(text.replace(old,new,1),encoding='utf-8')

def run_case(name, mutate):
    with tempfile.TemporaryDirectory(prefix='fo_alert_neg_') as td:
        dst=Path(td)/'fleetone_alerts'; shutil.copytree(ROOT,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','SOURCE_STATIC_VALIDATION.txt','PREDECESSOR_STATIC_VALIDATION.txt','NEGATIVE_GUARDRAIL_VALIDATION.txt'))
        mutate(dst)
        proc=subprocess.run([sys.executable,str(dst/VALIDATOR)],capture_output=True,text=True)
        if proc.returncode==0:
            print(f'FAIL: mutation {name} was not rejected',file=sys.stderr); sys.exit(1)
        line=(proc.stderr or proc.stdout).strip().splitlines()[-1]
        print(f'{name}: PASS — validator return={proc.returncode}; {line}')

cases=[
 ('DIGIT_BACKUP', lambda d:(d/'0_runtime_backup.py').write_text('# backup\n')),
 ('LEGACY_SQL_CONSTRAINT', lambda d:(d/'models/alert_channel.py').write_text((d/'models/alert_channel.py').read_text()+"\n_sql_constraints=[]\n")),
 ('LATER_ADDON_DEPENDENCY', lambda d:replace(d/'__manifest__.py','"fleetone_contract", "fleetone_insurance", "fleetone_compliance"','"fleetone_contract", "fleetone_insurance", "fleetone_compliance", "fleetone_reporting"')),
 ('CORE247_DEPENDENCY', lambda d:replace(d/'__manifest__.py','"base", "web", "mail"','"base", "web", "mail", "core247_base"')),
 ('TRACKER_HISTORY_FIELD_LOSS', lambda d:replace(d/'models/tracker_history_inherit_alerts.py','alerts_bridge_enabled = fields.Boolean','alerts_bridge_disabled = fields.Boolean')),
 ('TRACKER_HISTORY_METHOD_LOSS', lambda d:replace(d/'models/tracker_history_inherit_alerts.py','def _prepare_alert_bridge_payload','def _prepare_alert_bridge_payload_removed')),
 ('TRACKER_HISTORY_KEY_LOSS', lambda d:replace(d/'models/tracker_history_inherit_alerts.py','"history_code": self.code,','"history_code_removed": self.code,')),
 ('TRACKER_UNIT_METHOD_LOSS', lambda d:replace(d/'models/tracker_unit_inherit.py','def _prepare_alerts_bridge_payload','def _prepare_alerts_bridge_payload_removed')),
 ('TRACKER_UNIT_KEY_LOSS', lambda d:replace(d/'models/tracker_unit_inherit.py','"billing_enabled": self.billing_enabled,','"billing_enabled_removed": self.billing_enabled,')),
 ('HISTORICAL_ACL_LOSS', lambda d:replace(d/'security/ir.model.access.csv','access_fleetone_alerts_fleetone_alerts,','access_fleetone_alerts_old_removed,')),
 ('ODOO19_TREE_TAG', lambda d:(replace(d/'views/alert_channel_views.xml','<list>','<tree>'), replace(d/'views/alert_channel_views.xml','</list>','</tree>'))),
 ('ODOO19_SEARCH_GROUP', lambda d:replace(d/'views/alert_channel_views.xml','<group>\n          <filter name="group_type"','<group string="Legacy">\n          <filter name="group_type"')),
 ('UNSAFE_ORM_MULTIPLE_BASE', lambda d:replace(d/'models/alert_channel.py','class FleetOneAlertChannel(models.Model):','class FleetOneAlertChannel(models.Model, object):')),
 ('POSTGRES_M2M_IDENTIFIER', lambda d:replace(d/'models/alert_subscription.py','"fo_alert_sub_channel_rel"','"xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"')),
 ('SEARCH_VIEW_LOSS', lambda d:replace(d/'views/alert_digest_views.xml','<field name="model">fleetone.alert.digest</field>','<field name="model">fleetone.alert.digest.missing</field>')),
 ('ARBITRARY_SAFE_EVAL', lambda d:(d/'models/unsafe_dynamic.py').write_text('from odoo.tools.safe_eval import safe_eval\ndef bad(x): return safe_eval(x)\n')),
 ('DUPLICATE_XML_ID', lambda d:replace(d/'views/alert_channel_views.xml','id="view_alert_channel_list"','id="view_alert_channel_search"')),
 ('PREDECESSOR_OWNER_REDEFINITION', lambda d:(d/'models/bad_owner.py').write_text('from odoo import models\nclass Bad(models.Model):\n    _name = "fleetone.compliance.task"\n')),
 ('COMPLIANCE_CERTIFICATION_ADAPTER_LOSS', lambda d:replace(d/'models/alert_rule.py','("compliance_certification", "Compliance Certificate Expiry")','("compliance_certificate_removed", "Compliance Certificate Expiry")')),
 ('COMPLIANCE_CERTIFICATION_IMPORT_LOSS', lambda d:replace(d/'models/__init__.py','from . import compliance_certification_inherit\n','')),
 ('RULE_COMPANY_SCOPE_GUARD_LOSS', lambda d:replace(d/'models/alert_rule.py','Responsible User must have access to the Alert Rule company.','Responsible User company guard removed.')),
 ('EVENT_COMPANY_SCOPE_GUARD_LOSS', lambda d:replace(d/'models/alert_event.py','Alert Rule and Alert Event must belong to the same company.','Event company guard removed.')),
 ('TRACKER_BRIDGE_OPTOUT_GUARD_LOSS', lambda d:replace(d/'models/tracker_history_inherit_alerts.py','"alerts_bridge_enabled" in vals','"alerts_bridge_disabled" in vals')),
]
print('FLEETONE_ALERTS_NEGATIVE_GUARDRAIL_VALIDATION')
for name,mutate in cases: run_case(name,mutate)
print(f'NEGATIVE_FAILURE_CLASSES: {len(cases)}')
print('NEGATIVE_GUARDRAIL_VALIDATION: PASS')

