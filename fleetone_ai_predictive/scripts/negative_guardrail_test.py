#!/usr/bin/env python3
from pathlib import Path
import shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];V='scripts/validate_manifest.py'
def repl(p,a,b):
 t=p.read_text();
 if a not in t: raise RuntimeError(f'anchor missing {a}')
 p.write_text(t.replace(a,b,1))
def run(name,fn):
 with tempfile.TemporaryDirectory(prefix='fo_ai_neg_') as td:
  d=Path(td)/'fleetone_ai_predictive';shutil.copytree(ROOT,d,ignore=shutil.ignore_patterns('__pycache__','*.pyc','SOURCE_STATIC_VALIDATION.txt','PREDECESSOR_STATIC_VALIDATION.txt','NEGATIVE_GUARDRAIL_VALIDATION.txt'));fn(d);p=subprocess.run([sys.executable,str(d/V)],capture_output=True,text=True);line=(p.stderr or p.stdout).strip().splitlines()[-1] if (p.stderr or p.stdout).strip() else ''
  if p.returncode==0:print(f'FAIL: {name} not rejected');sys.exit(1)
  print(f'{name}: PASS — {line}')
cases=[
('DIGIT_BACKUP',lambda d:(d/'0_backup.py').write_text('#x')),
('LEGACY_SQL_CONSTRAINT',lambda d:(d/'models/ai_feature_snapshot.py').write_text((d/'models/ai_feature_snapshot.py').read_text()+'\n_sql_constraints=[]\n')),
('CORE247_DEPENDENCY',lambda d:repl(d/'__manifest__.py','"base", "web", "mail"','"base", "web", "mail", "core247_base"')),
('MOBILE_39_DEPENDENCY_LOSS',lambda d:repl(d/'__manifest__.py',', "fleetone_mobile"','')),
('BRIDGE_METHOD_LOSS',lambda d:repl(d/'models/tracker_unit_inherit.py','def _prepare_ai_predictive_bridge_payload','def _removed_bridge')),
('BRIDGE_KEY_LOSS',lambda d:repl(d/'models/tracker_unit_inherit.py','"current_earned_amount"','"removed_earned"')),
('HISTORICAL_ACL_LOSS',lambda d:repl(d/'security/ir.model.access.csv','access_fleetone_ai_predictive_fleetone_ai_predictive','access_old_removed')),
('ODOO19_RES_GROUPS_CATEGORY_ID',lambda d:repl(d/'security/fleetone_ai_security.xml','<field name="privilege_id" ref="res_groups_privilege_fleetone_ai"/>','<field name="category_id" ref="module_category_fleetone_ai"/>')),
('ODOO_VIEW_UNKNOWN_FIELD',lambda d:repl(d/'views/ai_explanation_views.xml','<search><field name="feature_label"/>','<search><field name="name"/>')),
('SAFE_EVAL',lambda d:(d/'models/bad.py').write_text('from odoo.tools.safe_eval import safe_eval\ndef x(v):return safe_eval(v)')),
('PICKLE_EXECUTION',lambda d:(d/'models/bad.py').write_text('import pickle\ndef x(v):return pickle.loads(v)')),
('ODOO19_TREE',lambda d:(repl(d/'views/ai_forecast_views.xml','<list>','<tree>'),repl(d/'views/ai_forecast_views.xml','</list>','</tree>'))),
('SEARCH_VIEW_LOSS',lambda d:repl(d/'views/ai_monitoring_views.xml','<search>','<searchx>')),
('DUPLICATE_XML_ID',lambda d:repl(d/'views/ai_dataset_views.xml','id="view_ai_dataset_list"','id="view_ai_dataset_search"')),
('OWNER_MODEL_LOSS',lambda d:repl(d/'models/ai_prediction.py','_name="fleetone.ai.prediction"','_name="fleetone.ai.prediction.removed"')),
('EXPLANATION_MODEL_LOSS',lambda d:repl(d/'models/ai_explanation.py','_name="fleetone.ai.explanation"','_name="fleetone.ai.explanation.removed"')),
('MODEL_REGISTRY_LOSS',lambda d:repl(d/'models/ai_model_profile.py','_name="fleetone.ai.model.profile"','_name="fleetone.ai.model.profile.removed"')),
('AI_FEATURE_SEARCHABILITY_GUARD_LOSS',lambda d:repl(d/'models/ai_service.py','if not field.store and not getattr(field, "search", None):','if False:')),
('AI_TIRE_LIVE_EVALUATION_LOSS',lambda d:repl(d/'models/ai_service.py','live_count("fleetone.tire",base,lambda record: record.condition_state == "warning")','count("fleetone.tire",base+[("condition_state","=","warning")])')),
('AI_TIRE_REPLACE_LIVE_EVALUATION_LOSS',lambda d:repl(d/'models/ai_service.py','live_count("fleetone.tire",base,lambda record: record.condition_state == "replace")','count("fleetone.tire",base+[("condition_state","=","replace")])')),
('AI_TRIP_LIVE_EVALUATION_LOSS',lambda d:repl(d/'models/ai_service.py','live_count("fleetone.trip",base,lambda record: bool(record.is_overdue))','count("fleetone.trip",base+[("is_overdue","=",True)])')),
('AI_FEATURE_HASH_REUSE_LOSS',lambda d:repl(d/'models/ai_service.py','("feature_hash", "=", digest)','("name", "=", str(digest))')),
]
print('FLEETONE_AI_PREDICTIVE_NEGATIVE_GUARDRAIL_VALIDATION')
for n,f in cases:run(n,f)
print('NEGATIVE_FAILURE_CLASSES:',len(cases));print('NEGATIVE_GUARDRAIL_VALIDATION: PASS')
