#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
import ast,csv,re,sys,xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
VERSION='19.0.3.0.45'
OFFICIAL=[
'fleetone_base','fleetone_security','fleetone_vendor','fleetone_cost','fleetone_vehicle','fleetone_component','fleetone_driver','fleetone_license_cert','fleetone_license','fleetone_documents','fleetone_tracker','fleetone_meter','fleetone_inventory','fleetone_fluid','fleetone_fuel','fleetone_transfer','fleetone_supplies','fleetone_purchase','fleetone_tire','fleetone_pm','fleetone_tickler','fleetone_repair','fleetone_workshop','fleetone_maintenance_history','fleetone_recall','fleetone_assignment','fleetone_trip','fleetone_payroll_time','fleetone_violation','fleetone_tool_inventory','fleetone_tool','fleetone_contract','fleetone_insurance','fleetone_compliance','fleetone_alerts','fleetone_reporting','fleetone_dashboard','fleetone_integration','fleetone_mobile','fleetone_ai_predictive']
REQUIRED_MODELS={'fleetone.demo.dataset','fleetone.demo.journey','fleetone.demo.record','fleetone.demo.generation.log','fleetone.demo.validation.line','fleetone.demo.foundation','fleetone.demo.foundation.record'}
REQUIRED_TRANSIENTS={'fleetone.demo.reset.preview.wizard','fleetone.demo.reset.preview.line','fleetone.demo.reset.rebuild.wizard'}
REQUIRED_DOCS={
'FLEETONE_DEMO_DETERMINISTIC_IDENTITY_CONTRACT.md','FLEETONE_DEMO_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md','FLEETONE_DEMO_CAPABILITY_MATRIX.md','FLEETONE_DEMO_SOURCE_COMPATIBILITY_MATRIX.md','FLEETONE_DEMO_OWNERSHIP_RESET_MATRIX.md','FLEETONE_DEMO_STAKEHOLDER_SECURITY_MATRIX.md','FLEETONE_DEMO_DATASET_PROFILE_MATRIX.md','FLEETONE_DEMO_STATE_COVERAGE_MATRIX.md','FLEETONE_DEMO_CROSS_ADDON_SCENARIO_MATRIX.md','FLEETONE_DEMO_SIDE_EFFECT_SAFETY_MATRIX.md','FLEETONE_DEMO_REPORT_READINESS_MATRIX.md','FLEETONE_DEMO_KPI_READINESS_MATRIX.md','FLEETONE_DEMO_DASHBOARD_READINESS_MATRIX.md','FLEETONE_DEMO_SUPPLEMENTAL_MAINTENANCE_RECALL_MATRIX.md','FLEETONE_DEMO_VALIDATION_DESIGN.md','FLEETONE_DEMO_CLIENT_STORYBOARD.md','FLEETONE_DEMO_INSTALLATION_USAGE.md','FLEETONE_DEMO_RUNTIME_ACCEPTANCE.md','FLEETONE_DEMO_FINAL_READINESS_REPORT.md','FLEETONE_DEMO_MODEL_BY_MODEL_ARCHITECTURE.md','FLEETONE_DEMO_JOURNEY_TRACEABILITY_MATRIX.md','FLEETONE_DEMO_REPORTING_SUFFICIENCY_MBM.md'}
STANDARD={'id','display_name','create_uid','create_date','write_uid','write_date','__last_update','message_ids','message_follower_ids','message_partner_ids','activity_ids','message_attachment_count'}
class Fail(Exception): pass
def req(c,m):
 if not c: raise Fail(m)
def lit(n):
 try:return ast.literal_eval(n)
 except:return None

def class_contracts(trees):
 fields={}; methods={}; kinds={}; inherited={}
 for p,t in trees.items():
  for cls in [x for x in t.body if isinstance(x,ast.ClassDef)]:
   name=None; inh=None
   for n in cls.body:
    if isinstance(n,ast.Assign):
     for target in n.targets:
      if isinstance(target,ast.Name) and target.id=='_name': name=lit(n.value)
      if isinstance(target,ast.Name) and target.id=='_inherit': inh=lit(n.value)
   model=name if isinstance(name,str) else (inh if isinstance(inh,str) else None)
   if not model: continue
   base_names={getattr(x,'attr','') for x in cls.bases}
   if isinstance(name,str):
    kinds[model]='transient' if 'TransientModel' in base_names else ('abstract' if 'AbstractModel' in base_names else 'persistent')
    fields.setdefault(model,set())
   inherited.setdefault(model,set()).update([inh] if isinstance(inh,str) else ([x for x in inh if isinstance(x,str)] if isinstance(inh,(list,tuple)) else []))
   methods.setdefault(model,set()).update(x.name for x in cls.body if isinstance(x,ast.FunctionDef))
   if isinstance(name,str):
    for n in cls.body:
     if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Name) and n.value.func.value.id=='fields':
      for target in n.targets:
       if isinstance(target,ast.Name): fields[model].add(target.id)
 return fields,methods,kinds,inherited

def _planned_action_literals(node):
 values=set()
 if isinstance(node,ast.Constant) and isinstance(node.value,str):
  values.add(node.value)
 elif isinstance(node,ast.IfExp):
  values |= _planned_action_literals(node.body)
  values |= _planned_action_literals(node.orelse)
 elif isinstance(node,ast.BoolOp):
  for child in node.values: values |= _planned_action_literals(child)
 elif isinstance(node,(ast.List,ast.Tuple,ast.Set)):
  for child in node.elts: values |= _planned_action_literals(child)
 return values

def _collect_planned_action_emitters(tree):
 values=set()
 for node in ast.walk(tree):
  if isinstance(node,ast.Dict):
   for key,val in zip(node.keys,node.values):
    if isinstance(key,ast.Constant) and key.value=='planned_action':
     values |= _planned_action_literals(val)
  elif isinstance(node,ast.Call):
   for kw in node.keywords:
    if kw.arg=='planned_action': values |= _planned_action_literals(kw.value)
 return values

def _collect_planned_action_selection(tree):
 values=set()
 for node in ast.walk(tree):
  if not (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='Selection'):
   continue
  candidates=[]
  if node.args: candidates.append(node.args[0])
  for kw in node.keywords:
   if kw.arg=='selection_add': candidates.append(kw.value)
  for candidate in candidates:
   if not isinstance(candidate,(ast.List,ast.Tuple)): continue
   for item in candidate.elts:
    if isinstance(item,(ast.Tuple,ast.List)) and item.elts and isinstance(item.elts[0],ast.Constant) and isinstance(item.elts[0].value,str):
     values.add(item.elts[0].value)
 return values

def main():
 for f in ['README.md','SECURITY.md','CHANGELOG.md','CODEX_REPORT.md','LICENSE','__init__.py','__manifest__.py']:
  req((ROOT/f).is_file(),f'Missing root file: {f}')
 files=[p for p in ROOT.rglob('*') if p.is_file()]
 for p in files:
  req(not p.name[:1].isdigit(),f'Digit-prefixed backup forbidden: {p.relative_to(ROOT)}')
  req('__pycache__' not in p.parts and p.suffix not in {'.pyc','.pyo'},f'Python cache forbidden: {p.relative_to(ROOT)}')
 py=sorted(ROOT.rglob('*.py')); xml=sorted(ROOT.rglob('*.xml')); csvs=sorted(ROOT.rglob('*.csv'))
 trees={p:ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p)) for p in py}
 manifest=ast.literal_eval(next(n.value for n in trees[ROOT/'__manifest__.py'].body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Dict)))
 req(manifest.get('version')==VERSION,'Version mismatch')
 deps=manifest.get('depends',[])
 req(all(x in deps for x in OFFICIAL),'Manifest must consume all official FleetOne #1-#40')
 req(not any('core247' in str(x).lower() for x in deps),'Core247 dependency forbidden')
 req('fleetone_maintenance_recall' not in deps,'Supplemental maintenance recall must remain optional')
 for rel in manifest.get('data',[]): req((ROOT/rel).is_file(),f'Manifest data missing: {rel}')
 prod='\n'.join(p.read_text(encoding='utf-8',errors='ignore') for p in py if 'scripts' not in p.parts and 'tests' not in p.parts)
 for token in ['_sql_constraints','safe_eval(','pickle.','joblib.','eval(','exec(','__import__(']: req(token not in prod,f'Forbidden production token: {token}')
 for token in ['env[row.model_name]','env[slot.model_name]','env[user_model_name]','self.env[row.model_name]','self.env[slot.model_name]','.commit(']: req(token not in prod,f'Unsafe dynamic/transaction token: {token}')
 for token in ['_fleetone_ai_internal_token','_AI_INTERNAL_TOKEN','_fleetone_mobile_internal','_FUEL_IMPORT_TOKEN','_INVENTORY_MASTER_OWNER_TOKEN']:
  req(token not in prod,f'Predecessor-private token import/usage forbidden: {token}')
 fields,methods,kinds,inherit=class_contracts(trees)
 # Every production models/*.py module must be imported by models/__init__.py.
 model_files={p.stem for p in (ROOT/'models').glob('*.py') if p.name!='__init__.py'}
 init_text=(ROOT/'models/__init__.py').read_text(encoding='utf-8-sig')
 imported_models=set(re.findall(r'from\s+\.\s+import\s+([A-Za-z_][A-Za-z0-9_]*)',init_text))
 missing_model_imports=sorted(model_files-imported_models)
 req(not missing_model_imports,f'Model modules not imported by models/__init__.py: {missing_model_imports}')
 req('demo_clock' in imported_models,'Deterministic Demo clock module must be imported')
 req(kinds.get('fleetone.demo.clock')=='abstract','fleetone.demo.clock AbstractModel contract missing')
 req('for_dataset' in methods.get('fleetone.demo.clock',set()),'fleetone.demo.clock.for_dataset contract missing')
 clock_source=(ROOT/'models/demo_clock.py').read_text(encoding='utf-8-sig')
 req('class FleetOneDemoClockValue:' in clock_source,'FleetOneDemoClockValue contract missing')
 req('def with_env(self, env):' in clock_source,'FleetOneDemoClockValue.with_env contract missing')
 req('return self.__class__(self.dataset.with_env(env))' in clock_source,'Demo clock with_env must rebuild from the same Dataset in the target environment')
 foundation_source=(ROOT/'models/demo_foundation_service.py').read_text(encoding='utf-8-sig')
 req('def _ensure_standard_stock_warehouse(self, company):' in foundation_source,'Reusable Foundation Stock warehouse bootstrap contract missing')
 req('self.env["stock.warehouse"].create({' in foundation_source,'Foundation must create Stock warehouse through standard owner API')
 req('(15,"FND-STOCK-WAREHOUSE","foundation.stock.warehouse",warehouse,"stock"' in foundation_source,'Reusable Foundation Stock warehouse anchor missing')
 req('if name=="stock.warehouse"' in foundation_source,'Foundation literal anchor resolver must support stock.warehouse')
 req('def _validate_standard_stock_warehouse(self, warehouse, company):' in foundation_source,'Foundation Stock warehouse validation contract missing')
 req(all(token in foundation_source for token in ('view_location_id','lot_stock_id','in_type_id','int_type_id','out_type_id')),'Foundation Stock warehouse child contracts incomplete')
 quick_master_source=(ROOT/'models/demo_master_generator_phase24b.py').read_text(encoding='utf-8-sig')
 req('uom_po_id' not in quick_master_source,'Odoo 19 removed product purchase-UoM field uom_po_id; Quick Product payload must use uom_id only')
 req('self.env["product.product"].create({' in quick_master_source,'Quick Product must use standard product.product create owner API')
 req(all(token in quick_master_source for token in ('"name":f"NLD Quick Part','"default_code":f"NLD-QP-','"is_storable":True','"company_id":company.id','"uom_id":unit_uom.id')),'Quick Product Odoo 19 create payload contract incomplete')
 req('self.env["fleetone.tire.definition"].create({' in quick_master_source,'Quick Tire Definition must use fleetone.tire.definition owner create API')
 req(all(token in quick_master_source for token in ('"size":"11R22.5"','"application":"all_position"','"tread_uom":"mm"','"distance_uom":"kilometers"')),'Quick Tire Definition required semantic payload contract incomplete')
 req('"require_meter":False' in quick_master_source,'Quick Fuel Type must explicitly disable meter requirement for the reset-safe external-vendor smoke path')
 req('"integration_mode":"external","meter_required":False' in quick_master_source,'Quick Fluid Type must explicitly use the external/no-meter smoke contract')
 req('"fleetone_fuel_require_meter":False' in foundation_source,'Reusable Quick Foundation must explicitly disable the Demo Company Fuel meter requirement')
 req('"fleetone_fluid_require_meter":False' in foundation_source,'Reusable Quick Foundation must explicitly disable the Demo Company Fluid meter requirement')
 req('foundation.company_id.fleetone_fuel_require_meter' in foundation_source,'Reusable Foundation must validate the company-level Fuel meter policy')
 req('foundation.company_id.fleetone_fluid_require_meter' in foundation_source,'Reusable Foundation must validate the company-level Fluid meter policy')
 req('demo_company_scope' in imported_models,'Controlled Demo company-scope module must be imported')
 req(kinds.get('fleetone.demo.company.scope')=='abstract','fleetone.demo.company.scope AbstractModel contract missing')
 req('activate_for_generation' in methods.get('fleetone.demo.company.scope',set()),'fleetone.demo.company.scope.activate_for_generation contract missing')
 company_scope=(ROOT/'models/demo_company_scope.py').read_text(encoding='utf-8-sig')
 req('self.env["res.users"].browse(self.env.uid)' in company_scope,'Demo company scope must use a normal res.users record, not env.user sudo semantics')
 req('user.write({"company_ids": [(4, company.id)]})' in company_scope,'Demo company scope must explicitly enroll the current generation user')
 req('self.with_company(company)' in company_scope,'Demo company scope must establish Odoo with_company context')
 req('.sudo(' not in company_scope,'Demo company scope must not sudo-bypass Odoo company security')
 journey_engine=(ROOT/'models/demo_journey_engine.py').read_text(encoding='utf-8-sig')
 req('def _dataset_scope_pair(self, dataset):' in journey_engine,'Journey engine Dataset company-scope helper missing')
 req('self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)' in journey_engine,'Journey engine must reuse controlled Dataset company scope')
 req('return scoped_service.reconcile(scoped_dataset)' in journey_engine,'Journey reconcile path must run inside Dataset company scope')
 req('return scoped_service.execute_key(scoped_dataset, journey_key)' in journey_engine,'Journey execute path must run inside Dataset company scope')
 req('def _scope_block(self, dataset, exc, journey_key=False):' in journey_engine,'Journey company-scope failures must persist BLOCK evidence')
 req('def _refresh_progress_chain(self, dataset, rows=None, after_sequence=0):' in journey_engine,
     'Journey engine post-execution progress propagation helper missing')
 req('rows = self._refresh_progress_chain(dataset, rows=rows)' in journey_engine,
     'Journey reconcile path must reuse shared progress reconstruction')
 req('after_sequence=row.sequence' in journey_engine,
     'Journey PASS must immediately refresh downstream dependency states')
 req('"created_count": created' in journey_engine,
     'Journey created-count evidence must be persisted before validation')
 req('"reconciled_count": reconciled' in journey_engine and
     'metrics["existing"] - row.created_count - row.reconciled_count' in journey_engine,
     'Journey reconciliation metrics must remain distinct from adoption metrics')
 req('.sudo(' not in journey_engine,'Journey engine must not sudo-bypass Dataset company security')
 profile=(ROOT/'models/demo_profile_generator.py').read_text(encoding='utf-8-sig')
 req('foundation.company_id' in profile and 'scoped_dataset' in profile and 'scoped_clock' in profile and 'scope.env["fleetone.demo.quick.composite"].assemble_quick_payload' in profile,'Quick profile must hand frozen E5 a Demo-company-scoped environment')
 enterprise=(ROOT/'models/demo_enterprise_profile.py').read_text(encoding='utf-8-sig')
 req('activate_for_generation(company)' in enterprise and 'service._generate_partners' in enterprise,'Enterprise profile must continue company-bound generation in controlled Demo-company scope')
 # Safety family closure: every literal email used by Demo model code must use exact @example.invalid.
 unsafe_demo_emails=[]
 for path in (ROOT/'models').glob('*.py'):
  tree=ast.parse(path.read_text(encoding='utf-8-sig'))
  for node in ast.walk(tree):
   if isinstance(node,ast.Constant) and isinstance(node.value,str):
    value=node.value.strip().lower()
    if re.fullmatch(r'[^@\\s]+@[^@\\s]+',value) and not value.endswith('@example.invalid'):
     unsafe_demo_emails.append(f'{path.name}:{value}')
 req(not unsafe_demo_emails,'Unsafe demo email literal(s): '+', '.join(unsafe_demo_emails))
 req('"email": "office@example.invalid"' in enterprise,'Enterprise Demo Company safe-email payload drift')
 foundation_email=(ROOT/'models/demo_foundation_service.py').read_text(encoding='utf-8-sig')
 req('"email":"office@example.invalid"' in foundation_email,'Reusable Foundation Demo Company safe-email payload drift')
 req('def reconcile_legacy_company_contract(self, foundation):' in foundation_email,
     'Retained Foundation Company legacy-email reconciliation contract missing')
 req('current_email != self.LEGACY_COMPANY_EMAIL' in foundation_email and
     'company.write({"email": self.CANONICAL_COMPANY_EMAIL})' in foundation_email,
     'Retained Foundation Company reconciliation must remain exact-value gated')
 req('reconcile_legacy_company_contract' in enterprise,
     'Enterprise Company stage must invoke retained Foundation reconciliation before adoption')
 # Odoo ORM reserves `_register` as model-registration metadata (boolean). It is
 # never a safe helper method name. This exact defect family previously occurred
 # in Quick E4 and is now guarded across the entire Demo model layer.
 for model_path in (ROOT/'models').glob('*.py'):
  model_text=model_path.read_text(encoding='utf-8-sig')
  req('def _register(' not in model_text,
      f'Odoo ORM reserved _register helper name forbidden: {model_path.name}')
  req('self._register(' not in model_text,
      f'Odoo ORM reserved self._register call forbidden: {model_path.name}')
 req('def _register_demo_record(self,' in enterprise and
     'self._register_demo_record(' in enterprise,
     'Enterprise registry helper must use non-reserved _register_demo_record')
 req('_logger.exception(' in journey_engine and
     'failed during shared-engine execution' in journey_engine,
     'Journey failures must emit full traceback to odoo.log while remaining bounded')
 req(REQUIRED_MODELS <= {m for m,k in kinds.items() if k=='persistent'},f'Missing persistent Demo models: {sorted(REQUIRED_MODELS-{m for m,k in kinds.items() if k=="persistent"})}')
 req(REQUIRED_TRANSIENTS <= {m for m,k in kinds.items() if k=='transient'},f'Missing Demo transients: {sorted(REQUIRED_TRANSIENTS-{m for m,k in kinds.items() if k=="transient"})}')
 # Frozen phase/source tokens.
 tokens={
 'models/demo_operation_runtime_phase25.py':['run_atomic_payload','with self.env.cr.savepoint():','DOMAIN_PAYLOAD','_journal_contract','JOURNEY/%s','journal_operation_type','journal_step'],
 'models/demo_foundation_service.py':['def bootstrap_for_quick','def validate_foundation','def bind_dataset_references','def assert_dataset_binding'],
 'models/demo_reset_adapter_phase24b.py':['standard_stock_picking_cancel_then_unlink','meter_parent_cascade_verify'],
 'models/demo_registry_rebind_phase25.py':['_REBIND_TOKEN = object()','_REBINDABLE_STATES','def register_exact','binding_revision'],
 'models/demo_rebuild_service_phase25.py':['with self.env.cr.savepoint():','dataset.action_generate()','dataset.action_validate_dataset()'],
 'models/demo_reset_preview_terminal_phase25.py':['selection_add=[("already_reset", "Already Reset — No Action")]','_fleetone_demo_phase25_rebind_probe','def _assert_planned_action_contract(self, specs):','self._assert_planned_action_contract(specs)'],
 'models/demo_quick_transaction_phase25e4.py':['PHASE25E4_CONTRACT_VERSION="2026.09.09.27E4"','CARDINALITY={','generate_quick_transactions','action_validate()'],
 'models/demo_quick_transaction_reset_phase25e4.py':['action_reset_to_draft()','fleetone.pm.completion','fleetone.tire.move','finalize_deferred_cascades'],
 'models/demo_quick_composite_phase25e5.py':['PHASE25E5_CONTRACT_VERSION="2026.09.09.30E5"','def assemble_quick_payload'],
 'models/demo_validation_service.py':['ALLOWED_RESULTS','def _check_journey_and_reporting_readiness','JOURNEY-PREREQUISITES-PASS','REPORTING-L1-L8-ALL-PASS','REPORTING-POPULATION-SUMMARY','def _check_safety','def _finalize'],
 }
 for rel,parts in tokens.items():
  txt=(ROOT/rel).read_text(encoding='utf-8-sig')
  for token in parts:req(token in txt,f'Frozen/final contract missing: {rel} :: {token}')
 preview_tree=trees[ROOT/'models/demo_reset_preview_terminal_phase25.py']
 planned_selection=_collect_planned_action_selection(preview_tree)
 planned_emitters=set()
 for rel in ('models/demo_reset_preview_terminal_phase25.py','models/demo_standard_owner_reset.py','models/demo_quick_transaction_reset_phase25e4.py'):
  planned_emitters |= _collect_planned_action_emitters(trees[ROOT/rel])
 expected_planned={'reference_only','retain','blocked','missing_verify','cascade_verify','owner_reset_unlink','owner_cancel_then_unlink','exact_unlink','already_reset','preserve_owned_master'}
 req(expected_planned <= planned_selection,f'Reset Preview planned_action Selection incomplete: {sorted(expected_planned-planned_selection)}')
 req(planned_emitters <= planned_selection,f'Reset Preview producer emits unregistered planned_action values: {sorted(planned_emitters-planned_selection)}')
 req('owner_cancel_then_unlink' in planned_emitters,'Purchase owner-cancel Preview semantic is not emitted')
 e4=(ROOT/'models/demo_quick_transaction_phase25e4.py').read_text()
 card={'inventory_master_vals':6,'fuel_ticket_vals':2,'fluid_ticket_vals':1,'transfer_vals':1,'supplies_vals':1,'purchase_order_vals':1,'purchase_line_vals':1,'tire_vals':4,'pm_schedule_vals':1,'workshop_site_vals':1,'tickler_vals':1,'tool_inventory_vals':2,'tool_assignment_vals':1,'assignment_vals':1,'trip_vals':1}
 for k,v in card.items(): req(f'"{k}":{v}' in e4.replace(' ',''),f'E4 cardinality drift: {k}={v}')
 req('record.action_validate()' in e4,'E4 Fuel #2 must use owner action_validate')
 req('fluid.action_validate()' in e4,'E4 Fluid must use owner action_validate')
 e5=(ROOT/'models/demo_quick_composite_phase25e5.py').read_text(encoding='utf-8-sig')
 req('def _assert_quick_actor_bridge(self, company, driver, employee):' in e5,'E5 Quick actor bridge guard missing')
 req('self._assert_quick_actor_bridge(company, driver, employee)' in e5,'E5 Quick actor bridge must run before prerequisite payload return')
 req('"driver_id":employee.id' in e5,'Quick Fuel Ticket must receive the HR Employee anchor, not fleetone.driver ID')
 req('"fuel_ticket_vals"' in e5 and 'FND-DRIVER-EMPLOYEE-A' in e5,'E5 Fuel/HR Employee prerequisite bridge contract missing')
 req('"source_kind":"external_vendor"' in e5,'Quick Fuel must use the source-supported external-vendor path to remain tank-side-effect-free and fully resettable')
 req('"external_unit_cost":1.50+i*0.05' in e5,'Quick external-vendor Fuel payload must provide deterministic external unit cost')
 req('"source_kind":"manual"' not in e5,'Quick Fuel manual path is forbidden unless a managed Tank lifecycle is explicitly owned and reset-safe')
 req('"responsible_user_id":False' in e5,'Quick PM must explicitly disable hidden responsible-user default dependence')
 req('USER_FIELD_CONTRACTS={' in e4,'Quick user relationship semantic contract map missing')
 req('def _validate_user_relation_contracts(self, bucket, vals):' in e4,'Quick user relationship semantic validator missing')
 req('user.has_group(required_group)' in e4,'Quick user role semantics must honor implied Odoo groups')
 compat_source=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
 req('MINIMUM_MODULE_VERSIONS={"fleetone_tickler":"19.0.2.0.3","fleetone_reporting":"19.0.2.0.3","fleetone_ai_predictive":"19.0.2.0.3"}' in compat_source,'Source Compatibility must require Tickler 19.0.2.0.3, Reporting 19.0.2.0.3, and AI Predictive 19.0.2.0.3 runtime closure')
 req('"fleetone.ai.service":("build_feature_snapshot","score_vehicle","_feature_assert_searchable_domain","_feature_count_searchable","_feature_count_live")' in compat_source,'Source Compatibility must preflight AI live-feature owner API contract')
 req('"fluid_ticket_vals"' in e5 and '"inventory_mode":"external"' in e5,'Quick Fluid must use the source-supported external/non-stock path')
 req('"external_unit_cost":12.50' in e5,'Quick external Fluid payload must provide deterministic external unit cost')
 req('def _resolve_quick_supplies_consumption_location(self, company):' in e5,
     'Quick Supplies owner-equivalent Consumption Location resolver missing')
 req('company.fleetone_supplies_consumption_location_id' in e5,
     'Quick Supplies resolver must honor company-configured Consumption Location first')
 req('self.env.ref("stock.stock_location_inventory",raise_if_not_found=False)' in e5,
     'Quick Supplies resolver must treat stock.stock_location_inventory as optional')
 req('self.env["stock.location"].search([' in e5 and '("active","=",True)' in e5 and '("usage","=","inventory")' in e5,
     'Quick Supplies resolver must provide active Inventory/Loss fallback search')
 req('supplies_consumption=self._resolve_quick_supplies_consumption_location(company)' in e5,
     'Quick Supplies prerequisite builder must use the owner-equivalent resolver')
 req('"consumption_location_id":supplies_consumption.id' in e5,
     'Quick Supplies must use the resolved Inventory/Loss location')
 req('"consumption_location_id":f["stock_b"].id' not in e5,
     'Quick Supplies must never use the internal Quick stock location as Consumption Location')
 req('"purchase_line_vals"' in e5 and '"product_uom_id":f["unit_uom"].id' in e5,
     'Quick Purchase line must use Odoo 19 purchase.order.line.product_uom_id')
 req('"product_uom":f["unit_uom"].id' not in e5,
     'Legacy purchase.order.line product_uom field is forbidden in Quick Purchase payload')
 req('"tire_id":"New"' not in e5,'Quick Tire payload must not depend on mutable fleetone.tire.code sequence')
 req('"tire_id":f"NLDQTIRE{i:06d}"' in e5,'Quick Tire payload must provide deterministic FleetWise-safe Tire IDs')
 for token,label in (
  ('"name":f"NLD-Q-FUEL-{i+1:02d}"','Fuel Ticket'),
  ('"name":"NLD-Q-FLUID-01"','Fluid Ticket'),
  ('"name":"NLD-Q-TRF-01"','Inventory Transfer'),
  ('"name":"NLD-Q-SUP-01"','Supplies Transaction'),
  ('"name":"NLD-Q-RFQ-01"','Purchase Order'),
  ('"code":"NLD-Q-TICK-01"','Tickler'),
  ('"code":f"NLD-Q-TOOL-{i:02d}"','Tool Inventory'),
  ('"name":"NLD-Q-TA-01"','Tool Assignment'),
  ('"name":"NLD-Q-ASG-01"','Assignment'),
  ('"name":"NLD-Q-TRIP-01"','Trip'),
 ):
  req(token in e5,f'Quick {label} must provide deterministic identity and avoid mutable production sequence dependency')
 req('BUCKET_MODELS={' in e4 and 'BUCKET_FIELD_CONTRACTS={' in e4,'E4 complete Quick bucket model/field closure contract missing')
 req('DETERMINISTIC_IDENTITY_FIELDS={' in e4,'E4 deterministic identity contract missing')
 req('def source_contract_issues(self):' in e4,'E4 complete Quick source-contract preflight method missing')
 identity_source=(ROOT/'models/demo_deterministic_identity.py').read_text(encoding='utf-8-sig')
 req('demo_deterministic_identity' in imported_models,'Deterministic identity service module must be imported')
 req(kinds.get('fleetone.demo.deterministic.identity')=='abstract','fleetone.demo.deterministic.identity AbstractModel contract missing')
 req(all(m in methods.get('fleetone.demo.deterministic.identity',set()) for m in ('identity_fields','contract_snapshot','source_contract_issues','assert_prerequisites')),
     'Deterministic identity service runtime methods incomplete')
 identity_tree=trees[ROOT/'models/demo_deterministic_identity.py']
 identity_assign={}
 for node in identity_tree.body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
   identity_assign[node.targets[0].id]=lit(node.value)
 identity_contract=identity_assign.get('QUICK_IDENTITY_CONTRACT') or {}
 expected_identity_contract={
  'fuel_ticket_vals':('fleetone.fuel.ticket','name',('NLD-Q-FUEL-01','NLD-Q-FUEL-02')),
  'fluid_ticket_vals':('fleetone.fluid.ticket','name',('NLD-Q-FLUID-01',)),
  'transfer_vals':('fleetone.inventory.transfer','name',('NLD-Q-TRF-01',)),
  'supplies_vals':('fleetone.supplies.tx','name',('NLD-Q-SUP-01',)),
  'purchase_order_vals':('purchase.order','name',('NLD-Q-RFQ-01',)),
  'tire_vals':('fleetone.tire','tire_id',('NLDQTIRE000001','NLDQTIRE000002','NLDQTIRE000003','NLDQTIRE000004')),
  'tickler_vals':('fleetone.vehicle.tickler','code',('NLD-Q-TICK-01',)),
  'tool_inventory_vals':('fleetone.tool.inventory','code',('NLD-Q-TOOL-01','NLD-Q-TOOL-02')),
  'tool_assignment_vals':('fleetone.tool.assignment','name',('NLD-Q-TA-01',)),
  'assignment_vals':('fleetone.assignment','name',('NLD-Q-ASG-01',)),
  'trip_vals':('fleetone.trip','name',('NLD-Q-TRIP-01',)),
 }
 normalized_identity={k:(v.get('model'),v.get('field'),tuple(v.get('values') or ())) for k,v in identity_contract.items()}
 req(normalized_identity==expected_identity_contract,'Quick deterministic identity exact 11-bucket contract drift')
 req(len(identity_contract)==11 and sum(len(v.get('values') or ()) for v in identity_contract.values())==16,
     'Quick deterministic identity coverage must remain 11 buckets / 16 direct records')
 expected_hooks={'fleetone.inventory.transfer':'fleetone.inventory.transfer','fleetone.supplies.tx':'fleetone.supplies.tx'}
 req(identity_assign.get('INHERITED_INVENTORY_SEQUENCE_HOOKS')==expected_hooks,
     'Transfer/Supplies inherited Inventory-document sequence-hook contract drift')
 req('getattr(self.env[model_name], "_inventory_sequence_code", None)' in identity_source and 'quick_inherited_sequence_hook:' in identity_source,
     'Deterministic identity service must runtime-preflight exact inherited sequence hooks')
 req('FORBIDDEN_SEQUENCE_MARKERS = (False, None, "", "New", "/")' in identity_source,
     'Deterministic identity service must forbid blank/New/slash sequence markers')
 req('actual != expected' in identity_source and 'deterministic %(field)s values drifted' in identity_source,
     'Deterministic identity service must validate exact values, not only non-blank markers')
 req('issues += self.env["fleetone.demo.deterministic.identity"].source_contract_issues()' in e4,
     'E4 Source Contract must consume the deterministic identity service')
 req('issues += producer.source_contract_issues()' in (ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig'),
     'Source Compatibility must consume the complete E4 Quick source-contract closure')
 req('unknown=set(vals)-set(model_fields)' in e4,'E4 must reject unknown Quick payload fields before record creation')
 req('self.env["fleetone.demo.deterministic.identity"].assert_prerequisites(prerequisites)' in e4,
     'E4 must run the exact deterministic identity gate before owner creation')
 req('def _register_demo_record' in e4,'E4 exact registry helper contract missing')
 req('def _register(' not in e4,'Odoo ORM reserved _register name must not be used as E4 helper')
 req('self._register(' not in e4,'Odoo ORM reserved self._register call is forbidden in E4')
 e4reset=(ROOT/'models/demo_quick_transaction_reset_phase25e4.py').read_text()
 req(e4reset.count('record.action_reset_to_draft()') >= 2,'E4 Fuel/Fluid public Reset-to-Draft contract lost')
 req(all(x in e4reset for x in ('fleetone.tire.move','fleetone.tire.flat','fleetone.tire.retread','fleetone.tire.inspection')),'E4 Tire immutable-evidence guard drift')
 # 19.0.1.0.19 — complete Quick acceptance-path closure after Generate PASS.
 acceptance_source=(ROOT/'models/demo_quick_acceptance_contract.py').read_text(encoding='utf-8-sig')
 req('_name = "fleetone.demo.quick.acceptance.contract"' in acceptance_source,'Quick acceptance contract service missing')
 req('EXPECTED_ACTIVE_OWNED_COUNTS = {' in acceptance_source and 'EXPECTED_ACTIVE_OWNED_TOTAL = sum(EXPECTED_ACTIVE_OWNED_COUNTS.values())' in acceptance_source,'Quick exact owned-registry cardinality contract missing')
 req('"quick.inventory.master": {"count": 6' in acceptance_source and '"quick.tire": {"count": 4' in acceptance_source and '"quick.tool.event.created": {"count": 2' in acceptance_source,'Quick acceptance registry cardinality drift')
 req('def owner_role_issues(self):' in acceptance_source and 'generator.REQUIRED_ROLES' in acceptance_source,'Quick Reset owner-role closure missing')
 req('def semantic_reset_issues(self, dataset):' in acceptance_source and 'adapters.preview_exact(row, adapter)' in acceptance_source,'Quick non-mutating reset semantic closure missing')
 req('def capture_binding_revisions(self, dataset, rebuild_mode=None):' in acceptance_source and 'def assert_rebuild_rebound(self, dataset, before_revisions):' in acceptance_source,'Quick deterministic Rebuild rebind proof missing')
 scope_source=(ROOT/'models/demo_company_scope.py').read_text(encoding='utf-8-sig')
 req('def activate_for_dataset(self, dataset):' in scope_source,'Validate/Reset/Rebuild Demo Company scope contract missing')
 req('enroll_if_missing=False' in scope_source and 'Allowed Companies' in scope_source,'Acceptance company scope must fail closed instead of silently enrolling the user')
 req('def _dataset_allowed_company_ids(self, dataset):' in scope_source and
     'demo_id = dataset.demo_company_id.id' in scope_source and
     'control_id = dataset.control_company_id.id' in scope_source and
     'allowed_company_ids=allowed_company_ids' in scope_source,
     'Dataset acceptance scope must explicitly carry Demo + control companies')
 req('def action_context_for_dataset(self, dataset, extra=None):' in scope_source and
     'context["allowed_company_ids"]' in scope_source,
     'Destructive wizard actions must propagate Dataset company scope across RPC boundaries')
 safety_source_v19=(ROOT/'models/demo_safety_phase24b.py').read_text(encoding='utf-8-sig')
 req('def create_demo_company(self, values):' in safety_source_v19,'Safe Demo Company owner helper missing')
 req('with_context(install_demo=True).create(vals)' in safety_source_v19,'Demo Company create must suppress Odoo Partner Autocomplete IAP via install_demo context')
 req('iap_enrich_auto_done' in safety_source_v19,'Demo Company create must close later automatic Partner Autocomplete enrichment')
 foundation_source_v19=(ROOT/'models/demo_foundation_service.py').read_text(encoding='utf-8-sig')
 enterprise_source_v19=(ROOT/'models/demo_enterprise_profile.py').read_text(encoding='utf-8-sig')
 req('WORKSHOP_ANCHOR_CODE = "FND-LOC-WORKSHOP"' in foundation_source_v19 and
     'WORKSHOP_LOCATION_CODE = "NLD-QWS"' in foundation_source_v19 and
     'def _ensure_quick_workshop_anchor(self, foundation, preferred_record=False, allow_create=True):' in foundation_source_v19,
     'Quick Workshop reusable Foundation anchor contract missing')
 req('(45,service.WORKSHOP_ANCHOR_CODE,"foundation.location",workshop,"fleetone_base"' in foundation_source_v19,
     'Fresh Quick Foundation must own the Workshop Location anchor')
 req('def migrate_v30_workshop_anchor(self):' in foundation_source_v19 and
     '"QUICK/MASTER/WORKSHOP-LOCATION"' in foundation_source_v19 and
     '"FOUNDATION/" + self.WORKSHOP_ANCHOR_CODE' in foundation_source_v19 and
     '"ownership_type": "reference_only"' in foundation_source_v19,
     'v29 Workshop ownership-truth migration contract missing')
 e5_source_v30=(ROOT/'models/demo_quick_composite_phase25e5.py').read_text(encoding='utf-8-sig')
 req('workshop_loc=a["FND-LOC-WORKSHOP"]' in e5_source_v30,
     'Quick Workshop Site must consume the reusable Foundation Workshop Location')
 req('quick.foundationless.workshop.location' not in e5_source_v30 and
     'QUICK/MASTER/WORKSHOP-LOCATION' not in e5_source_v30,
     'Quick Workshop Location must not be reintroduced as dataset-owned payload')
 reset_adapter_v30=(ROOT/'models/demo_reset_adapter_phase24b.py').read_text(encoding='utf-8-sig')
 req('quick.foundationless.workshop.location' not in reset_adapter_v30,
     'Non-deletable FleetOne Location must not have a Quick direct-unlink adapter')
 req('quick.foundationless.workshop.location' not in acceptance_source,
     'Non-deletable FleetOne Location must not be reintroduced into the Quick owned acceptance map')
 req('EXPECTED_FOUNDATION_REFERENCE_TOTAL = 20' in acceptance_source and
     'def foundation_reference_shape_issues(self, dataset):' in acceptance_source,
     'Quick exact 20-reference Foundation contract missing')
 migration_v30=ROOT/'migrations/19.0.1.0.30/post-migrate.py'
 req(migration_v30.exists(), 'v30 post-migrate ownership-truth entrypoint missing')
 migration_source=migration_v30.read_text(encoding='utf-8-sig')
 req('def migrate(cr, version):' in migration_source and
     'env["fleetone.demo.foundation.service"].migrate_v30_workshop_anchor()' in migration_source,
     'v30 post-migrate must invoke Workshop Foundation ownership-truth adoption')
 req('.unlink(' not in migration_source and '.sudo().unlink(' not in migration_source,
     'v30 ownership-truth migration must not delete FleetOne business records')
 req('def reset_root_source_capability_issues(self):' in acceptance_source and
     'reset_root_no_unlink_acl:' in acceptance_source,
     'Quick invariant reset-root source-capability preflight missing')
 clean_reset_contract=acceptance_source.split('def clean_reset_shape_issues(self, dataset):',1)[1].split('def rebuild_preview_shape_issues(self, dataset):',1)[0]
 req('foundation_reference_shape_issues(dataset)' in clean_reset_contract,
     'Quick clean-reset shape must preserve exact Foundation reference cardinality/identity')
 compat_v30=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
 req('quick_contract.reset_root_source_capability_issues()' in compat_v30,
     'Source Compatibility must preflight invariant Quick reset-root unlink capability')
 req('self.env["fleetone.demo.safety"].create_demo_company({' in foundation_source_v19,'Quick Foundation must use the safe Demo Company owner helper')
 req('self.env["fleetone.demo.safety"].create_demo_company({' in enterprise_source_v19,'Enterprise profile must use the safe Demo Company owner helper')
 req('self.env["res.company"].create({' not in foundation_source_v19 and 'self.env["res.company"].create({' not in enterprise_source_v19,'Direct Demo Company create is forbidden after IAP firewall closure')
 validation_source_v19=(ROOT/'models/demo_validation_service.py').read_text(encoding='utf-8-sig')
 req('activate_for_dataset(dataset)' in validation_source_v19 and 'def _validate_dataset_scoped(self, dataset):' in validation_source_v19,'Validate Quick must run inside the Demo Company scope')
 req('QUICK-EXACT-REGISTRY-SHAPE' in validation_source_v19 and 'QUICK-RESET-SEMANTIC-PREFLIGHT' in validation_source_v19 and 'QUICK-RESET-OWNER-ROLES' in validation_source_v19,'Validate Quick complete reset-readiness evidence missing')
 req('SAFE-EXTERNAL-SIDE-EFFECT-FIREWALL' in validation_source_v19 and 'install_demo context' in validation_source_v19,'Validation must report the real Demo Company outbound firewall contract')
 preview_source_v19=(ROOT/'models/demo_reset_preview_terminal_phase25.py').read_text(encoding='utf-8-sig')
 req('activate_for_dataset(dataset)' in preview_source_v19 and 'assert_registry_shape_and_roles(dataset)' in preview_source_v19,'Reset Preview company/registry/role closure missing')
 req(preview_source_v19.find('activate_for_dataset(dataset)') < preview_source_v19.find('assert_demo_company_owned(dataset)'),
     'Reset Preview must establish Dataset company scope before Foundation ownership proof')
 req('except (ValidationError, AccessError) as exc:' in preview_source_v19,'Reset Preview must accumulate semantic owner blockers instead of stopping at the first row')
 req('def _assert_resettable_contract(self, row, record, adapter):' in e4reset and e4reset.count('self._assert_resettable_contract(row, record, adapter)') >= 2,'Quick Reset Preview/Execute must share one owner-semantic contract')
 req('Quick Inventory Master acquired stock or transaction history.' in e4reset and 'Quick Workshop Site is referenced by Workshop Orders.' in e4reset,'Quick Reset semantic preflight must cover Inventory/Workshop owner blockers')
 reset_source_v19=(ROOT/'models/demo_reset_service_phase24b.py').read_text(encoding='utf-8-sig')
 req(reset_source_v19.count('activate_for_dataset(dataset)') >= 3,'Reset/Verify must remain Demo-Company scoped')
 req(reset_source_v19.find('activate_for_dataset(dataset)') < reset_source_v19.find('assert_demo_company_owned(dataset)'),
     'Reset execution must establish Dataset company scope before Foundation ownership proof')
 req('assert_semantic_reset_ready(dataset)' in reset_source_v19,'Reset execution must re-run complete semantic preflight before mutation')
 rebuild_source_v19=(ROOT/'models/demo_rebuild_service_phase25.py').read_text(encoding='utf-8-sig')
 req('scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)' in rebuild_source_v19 and 'capture_binding_revisions(dataset, rebuild_mode)' in rebuild_source_v19 and 'assert_rebuild_rebound(dataset, before_revisions)' in rebuild_source_v19,'Rebuild company-scope/deterministic-rebind closure missing')
 req(rebuild_source_v19.find('activate_for_dataset(dataset)') < rebuild_source_v19.find('assert_demo_company_owned(dataset)'),
     'Rebuild must establish Dataset company scope before Foundation ownership proof')
 compatibility_v19=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
 req('"activate_for_generation","activate_for_dataset"' in compatibility_v19 and '"fleetone.demo.deterministic.identity"' in compatibility_v19 and '"fleetone.demo.quick.acceptance.contract"' in compatibility_v19,'Source Compatibility internal deterministic/acceptance service closure missing')
 # 19.0.1.0.20 — validation truth + ownership-distribution + re-generate guard closure.
 req('EXPECTED_ACTIVE_OWNED_CONTRACT = {' in acceptance_source,
     'Quick acceptance must use one authoritative ownership/delete-strategy contract')
 req('"standard.purchase.order.line": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"}' in acceptance_source,
     'Purchase Order Line must remain side-effect-owned/cascade-resettable in Quick acceptance')
 standard_registry_source=(ROOT/'models/demo_standard_owner_registry.py').read_text(encoding='utf-8-sig')
 req('model_key="standard.purchase.order.line"' in standard_registry_source and
     'ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE"' in standard_registry_source,
     'Purchase owner registry and Quick acceptance ownership classification drifted')
 standard_reset_source=(ROOT/'models/demo_standard_owner_reset.py').read_text(encoding='utf-8-sig')
 reset_adapter_source=(ROOT/'models/demo_reset_adapter_phase24b.py').read_text(encoding='utf-8-sig')
 req('"adapter_key":"standard_purchase_cancel_then_unlink"' in reset_adapter_source,
     'Quick Purchase root must use cancel-then-unlink owner lifecycle adapter')
 req('if key == "standard_purchase_cancel_then_unlink":' in standard_reset_source and
     'return self._execute_purchase_aggregate(row, rec)' in standard_reset_source and
     'purchase.button_cancel()' in standard_reset_source and
     'children.unlink()' in standard_reset_source and
     'purchase.unlink()' in standard_reset_source and
     standard_reset_source.find('purchase.button_cancel()') < standard_reset_source.find('children.unlink()') < standard_reset_source.find('purchase.unlink()'),
     'Quick Purchase bounded aggregate must cancel owner, delete exact registered children, then delete exact parent')
 req('("model_key", "=", "standard.purchase.order.line")' in standard_reset_source and
     'line_by_id[r.record_id].order_id.id == purchase.id' in standard_reset_source and
     'line.order_id.id != purchase.id' in standard_reset_source and
     'Purchase aggregate child ownership drift detected.' in standard_reset_source,
     'Quick Purchase aggregate must resolve exact child-to-parent ownership from current relation truth before mutation')
 req('Purchase aggregate line deletion did not complete.' in standard_reset_source and
     'Purchase aggregate parent deletion did not complete.' in standard_reset_source,
     'Quick Purchase aggregate must prove child and parent absence after reset')
 req('"purchase.order":("button_cancel",)' in compatibility_v19,
     'Source Compatibility must preflight Purchase Order button_cancel owner method')
 req('adapter.get("adapter_key") == "standard_purchase_cancel_then_unlink" and record.state != "cancel"' in standard_reset_source and
     'record.check_access("write")' in standard_reset_source,
     'Quick Purchase runtime readiness must preflight write authority before owner cancellation')
 req('            if purchase.state != "cancel":\n                raise ValidationError(_("Purchase Order did not reach Cancelled state before Demo unlink."))' in standard_reset_source,
     'Quick Purchase reset must verify Cancelled state before aggregate unlink')
 req('EXPECTED_ACTIVE_CREATED_TOTAL' in acceptance_source and
     'EXPECTED_ACTIVE_SIDE_EFFECT_TOTAL' in acceptance_source and
     'created_total:expected=' in acceptance_source and
     'side_effect_total:expected=' in acceptance_source,
     'Quick ownership distribution contract missing')
 req('side_effect_provenance:' in acceptance_source and
     'not row.parent_logical_key' in acceptance_source and
     'not row.provenance_model_key' in acceptance_source and
     'not row.provenance_record_id' in acceptance_source,
     'Quick side-effect provenance closure missing')
 req('row.delete_strategy != spec["delete_strategy"]' in acceptance_source and 'delete_strategy:' in acceptance_source,
     'Quick exact delete-strategy closure missing')
 req('def generation_guard_issues(self, dataset):' in acceptance_source and
     'def assert_generation_clean_slate(self, dataset):' in acceptance_source and
     'other_active_quick_dataset:' in acceptance_source and
     '("dataset_id", "!=", dataset.id)' in acceptance_source and
     '("dataset_id.profile", "=", "quick")' in acceptance_source and
     '("registry_state", "=", "active")' in acceptance_source and
     '("ownership_type", "in", ("created_owned", "side_effect_owned"))' in acceptance_source,
     'Quick direct re-generation/cross-Dataset collision guard missing')
 generation_log_source=(ROOT/'models/demo_generation_log.py').read_text(encoding='utf-8-sig')
 runtime_source_v304=(ROOT/'models/demo_operation_runtime_phase25.py').read_text(encoding='utf-8-sig')
 req('("journey","Journey")' in generation_log_source,
     'Model-by-Model Journey operation type missing from immutable Generation Journal')
 req('operation_type.startswith("journey:")' in runtime_source_v304 and
     'return "journey", "JOURNEY/%s" % journey_key' in runtime_source_v304 and
     '"operation_type": journal_operation_type' in runtime_source_v304 and
     '"step": journal_step' in runtime_source_v304,
     'Journey operation journal normalization contract missing')
 dataset_source_v20=(ROOT/'models/demo_dataset.py').read_text(encoding='utf-8-sig')
 req('assert_generation_clean_slate(self)' in dataset_source_v20 and
     'if self.state not in ("draft", "reset", "failed"):' in dataset_source_v20,
     'Dataset Generate must reject active/generated/ready Quick payloads before DOMAIN_PAYLOAD')
 req('search_default_fail' in dataset_source_v20 and
     'action = self.action_open_validation()' in dataset_source_v20 and
     'summary = self.env["fleetone.demo.validation.service"].validate_dataset(self)' in dataset_source_v20,
     'Validate Dataset must open current human-readable evidence instead of returning custom web-action properties')
 req('(\"validation_token\", \"=\", summary.get(\"validation_token\"))' in dataset_source_v20,
     'Validate Dataset evidence action must pin the exact token returned by the current validation run')
 req('blocking_detail = "\\n".join(' in validation_source_v19 and
     '"failure_step": (' in validation_source_v19 and
     '"failure_message": blocking_detail or False' in validation_source_v19 and
     'Validation blocked by %s mandatory check(s): %s' in validation_source_v19,
     'Validation failure summary/evidence projection missing')
 req('created_total:' in validation_source_v19 and 'side_effect_total:' in validation_source_v19 and
     'delete_strategy:' in validation_source_v19 and 'side_effect_provenance:' in validation_source_v19,
     'Validate Quick must classify all ownership-shape issue families as one dedicated evidence line')
 dataset_view_v20=(ROOT/'views/demo_dataset_views.xml').read_text(encoding='utf-8-sig')
 req('name="action_generate_full"' in dataset_view_v20 and
     'name="action_execute_current"' in dataset_view_v20 and
     'name="action_execute_next"' in dataset_view_v20 and
     'name="action_execute_next_10"' in dataset_view_v20 and
     'name="action_download_last_batch_diagnostic"' in dataset_view_v20 and
     'name="action_reconcile_existing_dataset"' in dataset_view_v20 and
     'name="action_open_journeys_progress"' in dataset_view_v20,
     'Model-by-Model Control Center actions must expose one shared Journey Engine path plus Journeys Progress')
 engine_batch_v317=(ROOT/'models/demo_journey_engine.py').read_text(encoding='utf-8-sig')
 dataset_batch_v317=(ROOT/'models/demo_dataset.py').read_text(encoding='utf-8-sig')
 req('def execute_next_batch(self, dataset, limit=10):' in engine_batch_v317 and
     'self.execute_key(dataset, journey_key)' in engine_batch_v317 and
     'if row.state != "pass":' in engine_batch_v317,
     'Execute Next 10 must be bounded fail-closed orchestration over the shared execute_key path')
 req(all(token in dataset_batch_v317 for token in ('last_batch_run_at','last_batch_executed_count','last_batch_pass_count','last_batch_result','last_batch_diagnostic_attachment_id')),
     'Execute Next 10 batch evidence fields missing')
 req('last_error_traceback = fields.Text(readonly=True)' in (ROOT/'models/demo_journey.py').read_text(encoding='utf-8-sig'),
     'Journey failure traceback evidence field missing')
 producer_v317=(ROOT/'models/demo_enterprise_journey_producer.py').read_text(encoding='utf-8-sig')
 req('_dataset_allowed_company_ids(dataset)' in producer_v317 and 'allowed_company_ids=allowed_company_ids' in producer_v317 and 'allowed_company_ids=[company.id]' not in producer_v317,
     'Enterprise owner runner must preserve Demo + control companies for ownership-registry rules')
 # 19.0.3.0.22 — Enterprise bounded Quick-reuse closure.
 master_v319=(ROOT/'models/demo_master_generator_phase24b.py').read_text(encoding='utf-8-sig')
 req('foundation = foundation_service.bootstrap_for_dataset(dataset, clock)' in engine_batch_v317 and
     'ensure_enterprise_support_master_supplement' in engine_batch_v317,
     'Enterprise Quick-reuse context must use Dataset-aware Foundation bootstrap and Enterprise support-master resolution')
 req('def ensure_enterprise_support_master_supplement(self, dataset, clock, foundation):' in master_v319 and
     'def _adopt_complete_enterprise_support_master_set(self, dataset, foundation):' in master_v319 and
     'register_reference(' in master_v319,
     'Enterprise support-master adoption/create contract missing')
 req('def _run_quick_domain_slice(self, dataset, domain):' in producer_v317 and
     'domain in {"fuel", "fluid", "transfer", "supplies", "tool_inventory", "tool"}' in producer_v317 and
     'slice_created, slice_reconciled = self._run_quick_domain_slice(dataset, domain)' in producer_v317 and
      'reconciled += slice_reconciled' in producer_v317,
     'Enterprise shared Quick aggregate domains must execute bounded domain slices instead of replaying whole aggregates')
 req(all(token in producer_v317 for token in (
     'ENTERPRISE/FUEL/TICKET/{i:02d}','ENTERPRISE/FLUID/TICKET/01','ENTERPRISE/TRANSFER/01',
     'ENTERPRISE/SUPPLIES/01','ENTERPRISE/TOOL/INVENTORY/{i:02d}','ENTERPRISE/TOOL/ASSIGNMENT/01')),
     'Enterprise split-domain deterministic registry keys missing')
 req('def _find_existing_quick_slice_record(' in producer_v317 and
     'def _adopt_or_create_quick_slice_record(' in producer_v317 and
     'QUICK_SLICE_REGISTRY_KEYS' in producer_v317,
     'Enterprise split-domain deterministic resolve/adopt-before-create contract missing')
 req('"supplies": ("ENTERPRISE/SUPPLIES/01",),' in producer_v317,
     'Supplies Enterprise exact alias registry mapping drift')
 req('def _validate_foreign_quick_owner_candidate(' in producer_v317 and
     'expected_legacy_key = logical_key.replace("ENTERPRISE/", "QUICK/", 1)' in producer_v317 and
     'owner_dataset.profile != "quick"' in producer_v317 and
     'source_engine._quick_context(owner_dataset)' in producer_v317 and
     'if foreign_owned:' in producer_v317 and
     'return candidate, 0' in producer_v317 and
     'actively owned by another Demo Dataset' not in producer_v317,
     'Enterprise split-domain migration must validate active foreign Quick ownership against its source Dataset payload and adopt it reference-only')
 req('foreign_references = scoped.env["fleetone.demo.record"].sudo().search([' in preview_source_v19 and
     '("ownership_type", "=", "reference_only")' in preview_source_v19 and
     'Owned target is referenced by another active Demo Dataset' in preview_source_v19,
     'Reset Preview must block deletion of an owned target referenced by another active Demo Dataset')
 supplies_slice = producer_v317.split('elif domain == "supplies":',1)[1].split('elif domain == "tool_inventory":',1)[0]
 req('_adopt_or_create_quick_slice_record(' in supplies_slice and
     'env["fleetone.supplies.tx"].create' not in supplies_slice,
     'Supplies slice must not perform unconditional owner create')
 req('def _reconcile_existing_quick_slice_record(' in producer_v317 and
     'QUICK_SLICE_RECONCILE_FIELDS' in producer_v317 and
     'def _prove_quick_slice_reconcile_ownership(' in producer_v317 and
     '("ownership_type", "in", ("created_owned", "side_effect_owned"))' in producer_v317,
     'Enterprise legacy semantic reconciliation must be owner-proven and bounded')
 req('"supplies": ("transaction_date", "recipient_id", "source_location_id", "consumption_location_id")' in producer_v317 and
     'expected_state="draft"' in supplies_slice,
     'Supplies legacy semantic drift must reconcile only owner-safe Draft business inputs')
 req('owner_record.write(write_vals)' in producer_v317 and '.sudo().write(write_vals)' not in producer_v317 and
     'def _prepare_quick_slice_reconcile_state(' in producer_v317 and
     'record.action_reset_to_draft()' in producer_v317 and 'owner_record.action_validate()' in producer_v317,
     'Legacy reconciliation must mutate through normal owner authority and public lifecycle actions')
 req('return {"created": int(created), "reconciled": int(reconciled)}' in producer_v317,
     'Enterprise split-domain reconciliation count must reach Journey metrics')
 # 19.0.3.0.26 — one-to-one Quick-group legacy adoption / collision closure.
 req('QUICK_GROUP_REUSE_SPECS = {' in producer_v317 and
     all(token in producer_v317 for token in ('"inventory": {','"purchase": {','"tire": {','"pm": {','"tickler": {','"assignment": {','"trip": {')),
     'Enterprise one-to-one Quick-group reuse specification incomplete')
 req('def _quick_group_alias_owner_count(' in producer_v317 and
     'group_alias_count = self._quick_group_alias_owner_count(dataset, short)' in producer_v317,
     'Enterprise one-to-one Quick-group exact owner evidence missing')
 req('if group in self.QUICK_GROUP_REUSE_SPECS:' in producer_v317 and
     'return group_alias_count if group_alias_count is not None else 0' in producer_v317,
     'One-to-one Quick-group domains must not bypass migration via broad owner heuristics')
 req('def _adopt_complete_foreign_quick_group(' in producer_v317 and
     'def _validate_foreign_quick_group_owner(' in producer_v317 and
     'source_engine._quick_context(source_dataset)' in producer_v317 and
     'registry.register_reference(' in producer_v317,
     'Enterprise one-to-one Quick group must validate source-owner payload and adopt reference-only')
 req('def _assert_no_unregistered_quick_group_collision(' in producer_v317 and
     'owner create is refused' in producer_v317,
     'Enterprise one-to-one Quick group must block legacy collisions before owner create')
 one_to_one_body = producer_v317.split('def _run_quick_group(self, dataset, group):',1)[1].split('def _run_quick_domain_slice',1)[0]
 req('if group in self.QUICK_GROUP_REUSE_SPECS:' in one_to_one_body and
     '_adopt_complete_foreign_quick_group(scoped_dataset, group)' in one_to_one_body and
     '_assert_no_unregistered_quick_group_collision(' in one_to_one_body and
     'Tx.generate_quick_group(' in one_to_one_body,
     'One-to-one Enterprise Quick reuse must adopt/collision-check before Quick create')
 req('"tire": "inventory"' in producer_v317 and 'QUICK/TIRE/{i:02d}' in producer_v317,
     'Tire complete-group baseline contract missing')
 # 19.0.3.0.26 — Repair/Workshop/Maintenance History owner-scope closure.
 req('def _enterprise_workshop_location(' in producer_v317 and
     '"LOC-NLD-WS"' in producer_v317 and 'location.location_type != "workshop"' in producer_v317 and 'not location.is_workshop' in producer_v317,
     'Repair/Workshop must resolve and validate the canonical Enterprise workshop location')
 repair_body = producer_v317.split('def _ensure_repair_evidence(self, dataset):',1)[1].split('def _ensure_workshop_evidence',1)[0]
 req('"repair_type": "inside",\n            "location_id": location.id,' in repair_body and '_enterprise_workshop_location(dataset)' in repair_body and '_find_repair_evidence(dataset)' in repair_body,
     'Inside Repair producer must explicitly bind NLD-WS and reconcile deterministic existing evidence')
 workshop_body = producer_v317.split('def _ensure_workshop_evidence(self, dataset):',1)[1].split('def _ensure_recall_evidence',1)[0]
 req('repair = self._ensure_repair_evidence(dataset)' in workshop_body and 'order="id desc"' not in workshop_body and 'site.location_id != location' in workshop_body,
     'Workshop producer must use DEMO-REPAIR-A001 and its canonical Workshop Site, never latest-company Repair')
 req('if short in {"repair", "workshop", "maintenance_history"}:' in producer_v317 and
     '("repair_order_id", "=", repair.id)' in producer_v317,
     'Maintenance family owner evidence must be rooted in the deterministic Repair aggregate')
 mh_block = producer_v317.split('if domain == "maintenance_history"',1)[1].split('return False',1)[0]
 req('runner._ensure_repair_evidence(dataset)' in mh_block and 'sync_from_repair_orders(repair)' in mh_block and
     '("company_id", "=", dataset.demo_company_id.id)' not in mh_block,
     'Maintenance History synchronization must be bounded to DEMO-REPAIR-A001, not all company Repair Orders')
 # 19.0.3.0.26 — canonical PM Repair Code / Recall owner-contract closure.
 req('fleetone.repair.code' not in producer_v317,
     'Demo producer must not reference non-canonical fleetone.repair.code')
 req('def _recall_repair_code(self, dataset):' in producer_v317 and
     '"QUICK/MASTER/PM-REPAIR-CODE"' in producer_v317 and
     '"fleetone.pm.repair.code"' in producer_v317 and
     'repair_code.code != "DEMO-PM-CHECK"' in producer_v317,
     'Recall must consume the deterministic PM Repair Code owner model')
 recall_body = producer_v317.split('def _ensure_recall_evidence(self, dataset):',1)[1].split('def _ensure_payroll_evidence',1)[0]
 req('repair_code = self._recall_repair_code(dataset)' in recall_body and
     'self.env["fleetone.pm.repair.code"].search([], limit=1)' not in recall_body and
     'existing.state not in ("draft", "ready")' in recall_body and
     '_recall_contract_drift(dataset, existing, repair_code=repair_code)' in recall_body,
     'Recall must forbid broad PM-code fallback and reconcile only owner-safe Draft/Ready identity drift')
 req('def _find_recall_evidence(self, dataset):' in producer_v317 and
     'Multiple DEMO Recall E001 campaigns exist' in producer_v317 and
     'def _recall_contract_drift(self, dataset, campaign, repair_code=False):' in producer_v317,
     'Recall deterministic candidate/relationship validation is missing')
 req('if short == "recall":' in producer_v317 and
     'campaign = self._find_recall_evidence(dataset)' in producer_v317 and
     'return 0 if self._recall_contract_drift(' in producer_v317,
     'Recall owner-count must validate canonical relationship semantics instead of subject-only existence')
 req('"fleetone.pm.repair.code"' in compatibility_v19 and
     '("fleetone.recall.campaign","repair_code_id"):"fleetone.pm.repair.code"' in compatibility_v19 and
     '"fleetone.recall.campaign":{' in compatibility_v19 and
     '"action_type":("repair_order",)' in compatibility_v19,
     'Source Compatibility must preflight canonical Recall PM Repair Code relation/selection before generation')
 # 19.0.3.0.26 — deterministic Alerts evidence + visible Journey progress.
 alert_body = producer_v317.split('def _ensure_alert_evidence(self, dataset):',1)[1].split('def _ensure_reporting_evidence',1)[0]
 req('def _find_alert_contract(self, dataset):' in producer_v317 and
     '"contract_code", "=", "DEMO-CONTRACT-001"' in producer_v317 and
     'def _find_alert_rule(self, dataset):' in producer_v317 and
     '"code", "=", "DEMO-CONTRACT-EXPIRY"' in producer_v317,
     'Alerts exact Contract/Rule resolvers missing')
 req('def _find_alert_event(self, dataset, contract=False, rule=False):' in producer_v317 and
     '("rule_id", "=", rule.id)' in producer_v317 and
     '("source_res_id", "=", contract.id)' in producer_v317,
     'Alerts exact Event identity resolver missing')
 req('rule._evaluate_single_source(' in alert_body and
     '"fleetone.contract", contract.id, notify=False' in alert_body and
     'action_run_now()' not in alert_body,
     'Alerts must evaluate only DEMO-CONTRACT-001 through the fixed owner adapter')
 req('def _alert_event_contract_drift(' in producer_v317 and
     'expected_dedupe = "%s:fleetone.contract:%s" % (rule.id, contract.id)' in producer_v317 and
     'event.state not in ("open", "acknowledged")' in producer_v317,
     'Alerts semantic evidence validator missing')
 req('if short == "alerts":' in producer_v317 and
     'event = self._find_alert_event(dataset, contract=contract, rule=rule)' in producer_v317 and
     'return 0 if self._alert_event_contract_drift(' in producer_v317,
     'Alerts owner-count must not accept unrelated Contract Alerts')
 req('"fleetone.alert.rule","fleetone.alert.event"' in compatibility_v19 and
     '("fleetone.alert.event","rule_id"):"fleetone.alert.rule"' in compatibility_v19 and
     '"fleetone.alert.rule":("_evaluate_single_source","_evaluate_record")' in compatibility_v19,
     'Source Compatibility must preflight Alerts owner model/relation/method contracts')
 dataset_journeys_v326=(ROOT/'models/demo_dataset_journeys.py').read_text(encoding='utf-8-sig')
 req(all(token in dataset_journeys_v326 for token in (
     'journey_remaining_count','journey_waiting_count','journey_ready_count',
     'journey_partial_count','journey_progress_label','journey_progress_summary',
     'current_journey_position','def action_open_journeys_progress(self):')),
     'Journeys Progress computed observability contract missing')
 req('"Journeys Progress — %(passed)s/%(total)s PASS · %(remaining)s Remaining"' in dataset_journeys_v326 and
     '"search_default_not_pass": 1' in dataset_journeys_v326,
     'Journeys Progress action summary/filter contract missing')
 req('name="action_open_journeys_progress"' in dataset_view_v20 and
     'string="Journeys Progress"' in dataset_view_v20 and
     'name="journey_progress_summary"' in dataset_view_v20 and
     'name="journey_remaining_count"' in dataset_view_v20,
     'Journeys Progress smart button/remaining summary missing from Control Center')
 # 19.0.1.0.21 — post-Reset → Rebuild acceptance handoff closure.
 req('def clean_reset_shape_issues(self, dataset):' in acceptance_source and
     'expected_state = (' in acceptance_source and
     '"cascade_deleted"' in acceptance_source and
     '"reset_deleted"' in acceptance_source and
     'terminal_target_still_exists:' in acceptance_source,
     'Quick clean-Reset terminal ownership contract missing')
 req('def rebuild_preview_shape_issues(self, dataset):' in acceptance_source and
     'mode = "active_payload"' in acceptance_source and
     'mode = "clean_reset"' in acceptance_source and
     'def assert_rebuild_preview_shape(self, dataset):' in acceptance_source,
     'Quick Rebuild dual-start preview contract missing')
 req('def assert_rebuild_source_ready(self, dataset):' in acceptance_source and
     'def capture_binding_revisions(self, dataset, rebuild_mode=None):' in acceptance_source and
     'rows = self._owned_rows(dataset)' in acceptance_source,
     'Quick post-Reset binding-revision baseline capture missing')
 req('if operation_type == "rebuild":' in preview_source_v19 and
     'quick_contract.assert_rebuild_preview_shape(dataset)' in preview_source_v19,
     'Rebuild Preview must accept the exact clean Reset terminal shape')
 req('"registry_state": registry_by_id[s["registry_row_id"]].registry_state' in preview_source_v19 and
     '"binding_revision": registry_by_id[s["registry_row_id"]].binding_revision' in preview_source_v19,
     'Reset/Rebuild Preview fingerprint must bind registry lifecycle state and binding revision')
 req('rebuild_mode = quick_contract.assert_rebuild_source_ready(dataset)' in rebuild_source_v19 and
     'capture_binding_revisions(dataset, rebuild_mode)' in rebuild_source_v19 and
     'rebuild_mode == "clean_reset"' in rebuild_source_v19 and
     'reset_result = reset_service.verify_reset(dataset)' in rebuild_source_v19,
     'Rebuild must verify—not destructively reset again—when explicit Quick Reset already completed')
 req('"clean_reset_shape_issues"' in compatibility_v19 and
     '"assert_rebuild_preview_shape"' in compatibility_v19 and
     '"assert_rebuild_source_ready"' in compatibility_v19 and
     '"capture_binding_revisions"' in compatibility_v19,
     'Source Compatibility internal post-Reset Rebuild contract closure missing')
 # 19.0.1.0.25 — destructive-path RPC/company-context closure.
 dataset_source_v25=(ROOT/'models/demo_dataset.py').read_text(encoding='utf-8-sig')
 wizard_source_v25=(ROOT/'wizards/demo_reset_rebuild.py').read_text(encoding='utf-8-sig')
 req('preview = scope.env["fleetone.demo.reset.preview.wizard"].build_preview(' in dataset_source_v25 and
     '"res_id": preview.id' in dataset_source_v25,
     'Reset Preview button must materialize a real scoped Preview before opening the modal')
 req('confirmation = scope.env["fleetone.demo.reset.rebuild.wizard"].create({' in dataset_source_v25 and
     '"res_id": confirmation.id' in dataset_source_v25,
     'Reset/Rebuild buttons must materialize confirmation server-side in Dataset scope')
 req(dataset_source_v25.count('action_context_for_dataset(') >= 2 and
     preview_source_v19.count('action_context_for_dataset(') >= 2 and
     wizard_source_v25.count('action_context_for_dataset(') >= 2,
     'Reset/Rebuild modal and return actions must preserve Dataset company context across RPCs')
 req('scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)' in wizard_source_v25 and
     'scope.env["fleetone.demo.reset.preview.wizard"].build_preview(' in wizard_source_v25,
     'Confirmation wizard fallback must rebuild Preview only after Dataset company scoping')
 # 19.0.1.0.26 — protected-child delete/access family closure.
 acceptance_tree=trees[ROOT/'models/demo_quick_acceptance_contract.py']
 acceptance_cls=next((x for x in acceptance_tree.body if isinstance(x,ast.ClassDef) and x.name=='FleetOneDemoQuickAcceptanceContract'),None)
 req(acceptance_cls is not None,'Quick acceptance class missing')
 acceptance_assign={}
 for node in acceptance_cls.body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
   acceptance_assign[node.targets[0].id]=lit(node.value)
 expected_protected_relations=(
  ('purchase.order.line','order_id','purchase.order'),
  ('fleetone.tickler.event','tickler_id','fleetone.vehicle.tickler'),
  ('fleetone.tool.event','tool_id','fleetone.tool.inventory'),
  ('fleetone.tool.assignment.event','assignment_id','fleetone.tool.assignment'),
  ('fleetone.assignment.history','assignment_id','fleetone.assignment'),
  ('fleetone.trip.event','trip_id','fleetone.trip'),
 )
 req(tuple(acceptance_assign.get('PROTECTED_CHILD_RELATIONS') or ())==expected_protected_relations,
     'Quick protected-child relation family must remain exact 6/6')
 req('PROTECTED_CHILD_RELATIONS = (' in acceptance_source and acceptance_source.count('ondelete') >= 2,
     'Quick protected-child relation family source validation missing')
 req('def protected_child_source_issues(self):' in acceptance_source and
     'getattr(field, "ondelete", None) != "cascade"' in acceptance_source and
     'fleetone_tickler.access_tickler_event_manager' in acceptance_source and
     'acl.perm_read' in acceptance_source and 'acl.perm_unlink' in acceptance_source and
     'acl.perm_write or acl.perm_create' in acceptance_source,
     'Protected-child source/ACL contract missing or not narrow')
 req('def reset_unlink_access_issues(self, dataset):' in acceptance_source and
     'adapters.check_exact_unlink_access(row)' in acceptance_source and
     'row.ownership_type == "created_owned"' in acceptance_source and
     'row.model_key == "quick.tickler.event.created"' in acceptance_source,
     'Quick all-root plus Tickler-child unlink access preflight missing')
 standard_reset_v26=(ROOT/'models/demo_standard_owner_reset.py').read_text(encoding='utf-8-sig')
 phase_reset_v26=(ROOT/'models/demo_quick_transaction_reset_phase25e4.py').read_text(encoding='utf-8-sig')
 adapter_base_v26=(ROOT/'models/demo_reset_adapter_phase24b.py').read_text(encoding='utf-8-sig')
 adapter_e4_v26=(ROOT/'models/demo_reset_adapter_quick_transaction_phase25e4.py').read_text(encoding='utf-8-sig')
 req('def check_exact_unlink_access(self, registry_row):' in adapter_base_v26 and
     'def check_exact_unlink_access(self,row):' in adapter_e4_v26 and
     'def check_unlink_access(self, row, adapter):' in standard_reset_v26 and
     'record.check_access("unlink")' in standard_reset_v26 and
     'def check_unlink_access(self, row, adapter):' in phase_reset_v26 and
     'record.check_access("unlink")' in phase_reset_v26,
     'Fixed-adapter current-user unlink access probes missing')
 req('row.model_key == "quick.tickler.event.created"' in phase_reset_v26 and
     'self.env["fleetone.tickler.event"].search([' in phase_reset_v26 and
     ').check_access("unlink")' in phase_reset_v26,
     'Tickler owner explicit child ORM-unlink ACL preflight missing')
 req('def finalize_deferred_cascades(self, dataset):' in standard_reset_v26 and
     '("ownership_type", "=", "side_effect_owned")' in standard_reset_v26 and
     'line.check_access("unlink")' in standard_reset_v26 and
     'line.unlink()' in standard_reset_v26 and
     'parent registry projection is not destructive authority' in standard_reset_v26,
     'Purchase exact side-effect closure must not depend on parent-registry projection')
 req('def finalize_deferred_cascades(self, dataset):' in phase_reset_v26 and
     '("ownership_type", "=", "side_effect_owned")' in phase_reset_v26 and
     'child.check_access("unlink")' in phase_reset_v26 and
     'child.unlink()' in phase_reset_v26,
     'Protected baseline side-effect closure must support exact fallback deletion after parent cascade fast-path')
 req('terminal_still_present = terminal_deleted.filtered(' in reset_source_v19 and
     'and not terminal_still_present' in reset_source_v19 and
     '"terminal_still_present": len(terminal_still_present)' in reset_source_v19,
     'Clean-state verification must prove terminal owned targets are actually absent before Rebuild')
 req('issues += quick_contract.protected_child_source_issues()' in compatibility_v19 and
     'fleetone_tickler.access_tickler_event_manager' in compatibility_v19 and
     '19.0.2.0.3' in compatibility_v19,
     'Source Compatibility must consume the full protected-child source/ACL closure')
 # 19.0.1.0.29 — Source Compatibility is a pure source/registry contract.
 # Current Dataset rows, current-user unlink rights, owner-role possession and
 # browser company selection belong to later runtime acceptance gates.
 req('def source_contract_issues(self, dataset=False):' in compatibility_v19,
     'Source Compatibility pure source-contract API missing')
 preflight_body = compatibility_v19.split('def run_preflight',1)[1].split('def assert_compatible',1)[0]
 req('SOURCE COMPATIBILITY PURITY (v34)' in compatibility_v19 and '"compatibility_message":msg,' in compatibility_v19 and '"state"' not in preflight_body and 'readiness_status' not in preflight_body and 'next_state' not in preflight_body,
     'Source Compatibility must not mutate Dataset lifecycle/readiness state; Ready is owned by Validate Dataset')
 req('def _dataset_runtime_scope' not in compatibility_v19 and
     'activate_for_dataset(dataset)' not in compatibility_v19,
     'Source Compatibility must not depend on Dataset company runtime scope')
 req('reset_unlink_access_issues(dataset)' not in compatibility_v19 and
     'owner_role:' not in compatibility_v19 and
     'check_access("unlink")' not in compatibility_v19,
     'Source Compatibility must not execute current-operator reset/access probes')
 req('issues=self.source_contract_issues(dataset)' in compatibility_v19 and
     compatibility_v19.count('self.source_contract_issues(dataset)') >= 2,
     'run_preflight/assert_compatible must consume the same pure source contract')
 req('Runtime actor/company/unlink readiness is validated separately' in compatibility_v19,
     'Source Compatibility must state the runtime-readiness boundary explicitly')
 req('def runtime_reset_authority_issues(self, dataset):' in acceptance_source and
     'issues.extend(self.owner_role_issues())' in acceptance_source and
     'issues.extend(self.reset_unlink_access_issues(dataset))' in acceptance_source and
     'issues.extend(self.runtime_reset_authority_issues(dataset))' in acceptance_source,
     'Runtime reset authority must remain explicit in Quick acceptance, outside Source Compatibility')
 # XML and Odoo 19 grammar.
 xmlids=[]; view_count=0; object_buttons=0
 for p in xml:
  root=ET.parse(p).getroot()
  for node in root.iter('tree'): raise Fail(f'Odoo 19 <tree> forbidden: {p.relative_to(ROOT)}')
  for g in root.findall('.//search//group'): req(not g.attrib,f'Odoo 19 search <group> must be plain: {p.relative_to(ROOT)}')
  for rec in root.findall('.//record'):
   if rec.get('id'): xmlids.append(rec.get('id'))
   if rec.get('model')=='ir.ui.view': view_count+=1
   object_buttons += len(rec.findall('.//button[@type="object"]'))
  for rec in root.findall('.//record[@model="res.groups"]'):
   req(not any(f.get('name')=='category_id' for f in rec.findall('field')),f'Odoo19 res.groups category_id forbidden: {rec.get("id")}')
 dup={x for x in xmlids if xmlids.count(x)>1}; req(not dup,f'Duplicate XML IDs: {sorted(dup)}')
 # ACL CSV syntactic model coverage.
 for p in csvs:
  with p.open(newline='',encoding='utf-8-sig') as fh:
   rows=list(csv.DictReader(fh)); req(rows,f'Empty CSV: {p.relative_to(ROOT)}')
 # Phase22 separation of duties + E4 explicit source-owner role requirement.
 sec=(ROOT/'security/fleetone_demo_security.xml').read_text()
 owner_roles=['fleetone_inventory.group_fleetone_inventory_manager','fleetone_fuel.group_fleetone_fuel_manager','fleetone_fluid.group_fleetone_fluid_manager','fleetone_supplies.group_fleetone_supplies_manager','fleetone_purchase.group_fleetone_purchase_manager','fleetone_tire.group_fleetone_tire_manager','fleetone_pm.group_fleetone_pm_manager','fleetone_tickler.group_fleetone_tickler_manager','fleetone_workshop.group_fleetone_workshop_manager','fleetone_assignment.group_fleetone_assignment_manager','fleetone_trip.group_fleetone_trip_manager','fleetone_tool_inventory.group_tool_inventory_manager','fleetone_tool.group_fleetone_tool_manager']
 for role in owner_roles:
  req(role in e4,f'E4 explicit source-owner role binding missing: {role}')
  req(role not in sec,f'Phase22 forbids Demo Manager predecessor-role escalation: {role}')
 req("[(6, 0, [ref('group_demo_viewer')])]" in sec,
     'Demo Manager must imply only Demo Viewer using exact replacement semantics')
 req("[(6, 0, [ref('fleetone_base.group_fleetone_viewer')])]" in sec,
     'Demo Viewer must imply FleetOne Viewer for canonical parent-menu reachability')
 compatibility=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
 req('INTERNAL_RUNTIME_CONTRACTS' in compatibility and 'fleetone.demo.clock' in compatibility and 'demo_model:' in compatibility,
     'Source Compatibility must verify FleetOne Demo internal runtime services')
 req('owner_role:' not in compatibility and
     'producer.source_contract_issues()' in compatibility and
     'quick_contract.protected_child_source_issues()' in compatibility,
     'Quick Source Compatibility must validate role/XML/source existence without current-user role possession')
 req('CRITICAL_FIELDS' in compatibility and '"stock.warehouse"' in compatibility and 'lot_stock_id' in compatibility,
     'Source Compatibility must preflight standard Stock warehouse field contract')
 req('"product.product"' in compatibility and '"uom_id"' in compatibility and '"product_tmpl_id"' in compatibility,
     'Source Compatibility must preflight standard Odoo 19 Product field contract')
 req('"stock.location":("active","usage","company_id")' in compatibility,
     'Source Compatibility must preflight Stock Location semantic fields for Quick Supplies')
 req('"purchase.order.line"' in compatibility and '"product_uom_id"' in compatibility,
     'Source Compatibility must preflight Odoo 19 Purchase Order Line UoM field contract')
 compat_tree=trees[ROOT/'models/demo_compatibility_service.py']
 compat_cls=next((x for x in compat_tree.body if isinstance(x,ast.ClassDef) and x.name=='FleetOneDemoCompatibilityService'),None)
 req(compat_cls is not None,'FleetOne Demo Compatibility Service class missing')
 compat_assign={}
 for node in compat_cls.body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
   compat_assign[node.targets[0].id]=lit(node.value)
 internal_contracts=compat_assign.get('INTERNAL_RUNTIME_CONTRACTS') or {}
 expected_journey_methods=('ensure_catalog','reconcile','execute_current','execute_next','execute_next_batch','generate_full','execute_key','_refresh_progress_chain')
 req(tuple(internal_contracts.get('fleetone.demo.journey.engine',()))==expected_journey_methods,
     'Source Compatibility self-preflight must require the complete Journey Engine runtime contract')
 critical_xmlids=tuple(compat_assign.get('CRITICAL_XMLIDS') or ())
 req('stock.stock_location_inventory' not in critical_xmlids,
     'Source Compatibility must not hard-require optional stock.stock_location_inventory')
 req('fleetone_tickler.access_tickler_event_manager' in critical_xmlids,
     'Source Compatibility must require the Tickler narrow Event delete ACL XML ID')
 req((compat_assign.get('MINIMUM_MODULE_VERSIONS') or {}).get('fleetone_tickler')=='19.0.2.0.3',
     'Source Compatibility must require fleetone_tickler >= 19.0.2.0.3')
 req((compat_assign.get('MINIMUM_MODULE_VERSIONS') or {}).get('fleetone_reporting')=='19.0.2.0.3',
     'Source Compatibility must require fleetone_reporting >= 19.0.2.0.3')
 req('"_assert_domain_sql_safe","_assert_order_sql_safe","_sort_live_date_records"' in compat_source,
     'Source Compatibility must require Reporting SQL domain/order/live-date safety owner methods')
 req('"_assert_kpi_domain_sql_safe","_count_live"' in compat_source,
     'Source Compatibility must require Reporting KPI live-evaluation owner methods')
 critical_fields=compat_assign.get('CRITICAL_FIELDS') or {}
 req('fleetone_supplies_consumption_location_id' in tuple(critical_fields.get('res.company',())),
     'Source Compatibility must preflight FleetOne Supplies company consumption-location field')
 purchase_line_required=("order_id","product_id","product_qty","product_uom_id","price_unit","date_planned")
 req(tuple(critical_fields.get('purchase.order.line',()))==purchase_line_required,
     'Source Compatibility must preflight exact Odoo 19 Purchase Order Line field contract')
 tire_required=("company_id","code","name","size","application","tread_uom","distance_uom")
 req(tuple((compat_assign.get('CRITICAL_FIELDS') or {}).get('fleetone.tire.definition',()))==tire_required,
     'Source Compatibility must preflight FleetOne Tire Definition required field contract')
 req(tuple((compat_assign.get('CRITICAL_REQUIRED_FIELDS') or {}).get('fleetone.tire.definition',()))==tire_required and 'field_required:' in compatibility,
     'Source Compatibility must verify Tire Definition requiredness contract')
 relation_contracts=compat_assign.get('CRITICAL_RELATIONS') or {}
 req(relation_contracts.get(('fleetone.fuel.ticket','driver_id'))=='hr.employee',
     'Source Compatibility must preflight Fuel Ticket driver_id as hr.employee')
 req(relation_contracts.get(('fleetone.driver','employee_id'))=='hr.employee' and 'relation:' in compatibility,
     'Source Compatibility must preflight FleetOne Driver employee bridge relation')
 req(relation_contracts.get(('purchase.order.line','product_uom_id'))=='uom.uom',
     'Source Compatibility must preflight Purchase Order Line product_uom_id relation')
 critical_fields=compat_assign.get('CRITICAL_FIELDS') or {}
 req('fleetone_fuel_require_meter' in tuple(critical_fields.get('res.company',())),
     'Source Compatibility must preflight the Demo Company Fuel meter-policy field')
 req('fleetone_fluid_require_meter' in tuple(critical_fields.get('res.company',())),
     'Source Compatibility must preflight the Demo Company Fluid meter-policy field')
 req(all(x in tuple(critical_fields.get('fleetone.fuel.type',())) for x in ('uom_id','require_meter')),
     'Source Compatibility must preflight Quick Fuel Type meter-policy fields')
 req(all(x in tuple(critical_fields.get('fleetone.fuel.ticket',())) for x in ('source_kind','external_unit_cost','driver_id','fuel_type_id','uom_id','quantity')),
     'Source Compatibility must preflight Quick Fuel Ticket external-vendor field contract')
 req(all(x in tuple(critical_fields.get('fleetone.fluid.type',())) for x in ('company_id','category','uom_id','integration_mode','meter_required')),
     'Source Compatibility must preflight Quick Fluid Type external/no-meter field contract')
 req(all(x in tuple(critical_fields.get('fleetone.fluid.ticket',())) for x in ('company_id','vehicle_id','fluid_type_id','uom_id','quantity','inventory_mode','external_unit_cost')),
     'Source Compatibility must preflight Quick Fluid Ticket external/non-stock field contract')
 critical_models=tuple(compat_assign.get('CRITICAL_MODELS') or ())
 req('fleetone.fluid.type' in critical_models,
     'Source Compatibility must require the canonical fleetone.fluid.type model')
 fuel_selections=(compat_assign.get('CRITICAL_SELECTIONS') or {}).get('fleetone.fuel.ticket',{})
 req(tuple(fuel_selections.get('source_kind',()))==('external_vendor',) and 'selection:' in compatibility,
     'Source Compatibility must verify external_vendor remains a valid Fuel Ticket source_kind')
 fluid_type_selections=(compat_assign.get('CRITICAL_SELECTIONS') or {}).get('fleetone.fluid.type',{})
 fluid_ticket_selections=(compat_assign.get('CRITICAL_SELECTIONS') or {}).get('fleetone.fluid.ticket',{})
 req(tuple(fluid_type_selections.get('integration_mode',()))==('external',),
     'Source Compatibility must verify external remains a valid Fluid Type integration_mode')
 req(tuple(fluid_ticket_selections.get('inventory_mode',()))==('external',) and 'selection:' in compatibility,
     'Source Compatibility must verify external remains a valid Fluid Ticket inventory_mode')
 tire_selections=(compat_assign.get('CRITICAL_SELECTIONS') or {}).get('fleetone.tire.definition',{})
 req(tuple(tire_selections.get('application',()))==('all_position',) and tuple(tire_selections.get('tread_uom',()))==('mm',) and tuple(tire_selections.get('distance_uom',()))==('kilometers',) and 'selection:' in compatibility,
     'Source Compatibility must verify Quick Tire Definition selection values')
 param_root=ET.parse(ROOT/'data/fleetone_demo_parameters.xml').getroot()
 param_keys={f.text.strip() for r in param_root.findall('.//record[@model="ir.config_parameter"]') for f in r.findall('field') if f.get('name')=='key' and f.text}
 for param in ['fleetone_demo.allow_generation','fleetone_demo.allow_destructive_actions']:
  req(param in param_keys,f'Safety parameter missing: {param}')
 for doc in REQUIRED_DOCS:req((ROOT/'docs'/doc).is_file(),f'Required documentation missing: {doc}')
 # Runtime/UI discoverability contract for 19.0.1.0.1.
 # Runtime-proven Settings reachability correction for 19.0.1.0.2.
 settings_path=ROOT/'views/res_config_settings_views.xml'
 settings_root=ET.parse(settings_path).getroot()
 settings_view=next((x for x in settings_root.findall('.//record') if x.get('id')=='res_config_settings_view_fleetone_demo'),None)
 req(settings_view is not None,'FleetOne Demo Settings inherited view missing')
 inherit_field=next((x for x in settings_view.findall('field') if x.get('name')=='inherit_id'),None)
 req(inherit_field is not None and inherit_field.get('ref')=='fleetone_base.res_config_settings_view_form_fleetone',
     'Demo Safety must inherit canonical FleetOne Settings view')
 arch=next((x for x in settings_view.findall('field') if x.get('name')=='arch'),None)
 req(arch is not None,'FleetOne Demo Settings view arch missing')
 settings_xpath=next((x for x in arch.findall('xpath') if x.get('position')=='inside'),None)
 req(settings_xpath is not None and settings_xpath.get('expr')=="//app[@name='fleetone']",
     'Demo Safety must be inserted inside canonical FleetOne Settings app')
 req(not any(x.get('name')=='fleetone_demo' for x in arch.iter('app')),
     'Sibling Demo Dataset Settings app is forbidden; use canonical FleetOne app')
 safety_block=next((x for x in settings_xpath.iter('block') if x.get('title')=='NON-PRODUCTION Demo Safety'),None)
 req(safety_block is not None,'NON-PRODUCTION Demo Safety block missing inside FleetOne Settings')
 req((safety_block.get('groups') or '')=='base.group_system',
     'Demo Safety Settings block must remain System Administrator-only')
 safety_fields={x.get('name') for x in safety_block.iter('field') if x.get('name')}
 req({'fleetone_demo_allow_generation','fleetone_demo_allow_destructive_actions'} <= safety_fields,
     'Demo Safety UI must expose both generation and destructive safety latches')
 settings_source=(ROOT/'models/res_config_settings.py').read_text(encoding='utf-8-sig')
 safety_source=(ROOT/'models/demo_safety_phase24b.py').read_text(encoding='utf-8-sig')
 dataset_source=(ROOT/'models/demo_dataset.py').read_text(encoding='utf-8-sig')
 req('"fleetone_demo.allow_generation",\n            "True" if self.fleetone_demo_allow_generation else "False",' in settings_source,
     'Settings must explicitly persist the Demo Generation latch')
 req('FleetOne Demo Generation safety latch did not persist.' in settings_source,
     'Settings must verify Demo Generation latch backend readback')
 req('def generation_enabled(self):' in safety_source and 'def destructive_enabled(self):' in safety_source,
     'Demo safety backend readback methods missing')
 req(all(token in dataset_source for token in ('demo_generation_enabled','demo_destructive_enabled','demo_safety_summary')),
     'Dataset live Demo safety readback fields missing')
 req('has_active_registry = bool(self.env["fleetone.demo.record"].search_count([' not in compatibility and 'next_state' not in compatibility,
     'Source Compatibility must not perform Dataset-owned recovery/state logic')
 req('Demo Generation backend latch is %s.' in compatibility,
     'Source Compatibility must report the backend generation-latch readback')
 dataset_view_text=(ROOT/'views/demo_dataset_views.xml').read_text(encoding='utf-8-sig')
 req('This red banner is a permanent safety notice, not a live failure indicator.' in dataset_view_text,
     'Permanent safety banner must be explicitly distinguished from live failure status')
 req('demo_generation_enabled' in dataset_view_text and 'demo_safety_summary' in dataset_view_text,
     'Dataset form must expose live Demo safety readback')
 menu_path=ROOT/'views/demo_menu.xml'
 menu=(menu_path).read_text(encoding='utf-8-sig')
 menu_root=ET.parse(menu_path).getroot()
 direct_menu_records=[]
 for xml_path in xml:
  xml_root=ET.parse(xml_path).getroot()
  for rec in xml_root.findall('.//record'):
   if rec.get('model')=='ir.ui.menu':
    record_fields={x.get('name') for x in rec.findall('field')}
    req('groups_id' not in record_fields,
        f"Odoo 19 ir.ui.menu invalid groups_id field: {xml_path.relative_to(ROOT)}#{rec.get('id')}")
    direct_menu_records.append((xml_path,rec))
 demo_menu=next((x for x in menu_root.findall('.//record')
                 if x.get('id')=='menu_fleetone_demo' and x.get('model')=='ir.ui.menu'),None)
 req(demo_menu is not None,'Dedicated FleetOne Demo root menu record missing')
 menu_fields={x.get('name'):x for x in demo_menu.findall('field')}
 req(menu_fields.get('name') is not None and (menu_fields['name'].text or '').strip()=='FleetOne Demo',
     'Dedicated root menu must be named FleetOne Demo')
 parent_field=menu_fields.get('parent_id')
 req(parent_field is not None and parent_field.get('ref')=='fleetone_base.menu_fleetone_domain_admin',
     'FleetOne Demo root must be deterministically attached to canonical Administration & Integration')
 action_field=menu_fields.get('action')
 req(action_field is not None and action_field.get('ref')=='action_demo_datasets',
     'FleetOne Demo root must open the Demo Datasets Control Center')
 req('groups_id' not in menu_fields,
     'Odoo 19 ir.ui.menu does not expose groups_id; use group_ids')
 groups_field=menu_fields.get('group_ids')
 groups_eval=(groups_field.get('eval') or '') if groups_field is not None else ''
 test_contract=(ROOT/'tests/test_demo_contracts.py').read_text(encoding='utf-8-sig')
 req('menu.groups_id' not in test_contract and 'menu.group_ids' in test_contract,
     'Prepared Odoo menu runtime test must use ir.ui.menu.group_ids')
 req("ref('base.group_system')" in groups_eval and "ref('fleetone_demo.group_demo_viewer')" in groups_eval,
     'FleetOne Demo root must be discoverable by System Administrator and Demo Viewer')
 req('parent="fleetone_base.menu_fleetone_configuration"' not in menu,
     'FleetOne Demo must not depend on FleetOne -> Configuration ancestor reachability')
 navigation_reconciler=(ROOT/'models/demo_navigation_reconciliation.py').read_text(encoding='utf-8-sig')
 req('"action": action.id if action else False' not in navigation_reconciler,
     'Odoo 19 ir.ui.menu.action is a Reference field; bare integer action.id is forbidden')
 req('"action": action if action else False' in navigation_reconciler,
     'Navigation reconciler must assign the referenced action record, not its integer id')
 req('"action": "fleetone_demo.action_demo_datasets"' in navigation_reconciler,
     'Navigation reconciler canonical root action must match demo_menu.xml')
 manifest_text=(ROOT/'__manifest__.py').read_text(encoding='utf-8-sig')
 req("'application': True" in manifest_text,
     'fleetone_demo must be an explicit dedicated Odoo application/control-plane entry')
 dataset_view_path=ROOT/'views/demo_dataset_views.xml'
 dataset_view=(dataset_view_path).read_text(encoding='utf-8-sig')
 for label in ('Validate Source Contract','Reconcile Existing Dataset','Execute Current','Execute Next','Generate Full','Validate Dataset','Reset Preview','Reset Dataset','Rebuild Dataset'):
  req(label in dataset_view,f'Model-by-Model Control Center label missing: {label}')
 req('name="action_open_reset"' in dataset_view,'Reset Dataset action button missing')
 dataset_root=ET.parse(dataset_view_path).getroot()
 def button(label):
  return next((x for x in dataset_root.findall('.//button') if x.get('string')==label),None)
 for label in ('Validate Source Contract','Reconcile Existing Dataset','Execute Current','Execute Next','Generate Full','Validate Dataset'):
  b=button(label); req(b is not None,f'Model-by-Model control button missing: {label}')
  groups=set((b.get('groups') or '').split(','))
  req({'base.group_system','fleetone_demo.group_demo_manager'} <= groups,
      f'{label} must allow System Administrator or Demo Manager')
 for label in ('Reset Preview','Reset Dataset','Rebuild Dataset'):
  b=button(label); req(b is not None,f'Destructive control button missing: {label}')
  req((b.get('groups') or '')=='fleetone_demo.group_demo_manager',
      f'{label} must remain explicit Demo Manager-only UI authority')
 dataset_py=(ROOT/'models/demo_dataset.py').read_text(encoding='utf-8-sig')
 req('def action_open_reset(self):' in dataset_py,'Dataset Reset action method missing')
 req('"default_operation_type": "reset"' in dataset_py,
     'Dataset Reset action must bind reset operation explicitly')
 req('require_destructive_authority(rebuild=False)' in dataset_py,
     'Reset Preview/Reset must enforce Phase22 destructive authority')
 req('require_destructive_authority(rebuild=rebuild)' in dataset_py,
     'Reset/Rebuild confirmation helper must enforce Phase22 destructive authority by operation')
 preview_py=(ROOT/'models/demo_reset_preview_terminal_phase25.py').read_text(encoding='utf-8-sig')
 req('def action_continue_to_confirmation(self):' in preview_py,
     'Reset Preview must expose governed continuation to confirmation')
 preview_view=(ROOT/'wizards/demo_reset_preview_views.xml').read_text(encoding='utf-8-sig')
 req('action_continue_to_confirmation' in preview_view,
     'Reset Preview continuation button missing')

 # v28 final acceptance cannot be deadlocked by historical validation residue.
 engine_v28=(ROOT/'models/demo_journey_engine.py').read_text(encoding='utf-8-sig')
 validation_v28=(ROOT/'models/demo_validation_service.py').read_text(encoding='utf-8-sig')
 req('self.with_context(_fleetone_demo_final_post_execution=True)' in engine_v28 and
     'Previous final-validation evidence is retained for audit' in engine_v28,
     'Final Validation retry/resumability contract missing')
 req('def _check_journey_and_reporting_readiness(self, dataset, token):' in validation_v28 and
     'JOURNEY-PREREQUISITES-PASS' in validation_v28 and
     'REPORTING-L1-L8-ALL-PASS' in validation_v28 and
     'REPORTING-POPULATION-SUMMARY' in validation_v28,
     'Final L1-L8 revalidation contract missing')
 req('_check_report_readiness(dataset, token)' not in validation_v28 and
     '_check_kpi_readiness(dataset, token)' not in validation_v28 and
     '_check_dashboard_readiness(dataset, token)' not in validation_v28,
     'Legacy pending-only final validation placeholders remain active')
 for token in ('REPORTING_GATE_CONTRACTS = {','REPORTING_EVIDENCE_PREFIX',
               'def _ensure_reporting_run(self, dataset, report_code):',
               'def _reporting_gate_runs(self, dataset, gate):',
               'DEMO_DASHBOARD_TILE_CONTRACTS = (', 'dashboard_refresh_snapshot'):
     req(token in producer_v317, f'Gate-specific Reporting/Dashboard closure missing: {token}')
 req('date_to - timedelta(days=729)' in producer_v317 and '"compare_previous": True' in producer_v317,
     '24-month deterministic Reporting owner-evidence contract missing')
 req('"unit_overview", "driver_overview", "inventory", "tire"' in producer_v317 and
     '"min_done": 7, "min_lines": 16, "min_source_models": 5, "min_categories": 5' in producer_v317,
     'L5 analytical cross-domain reporting sufficiency contract missing')
 req('"compliance", "vehicle_license", "driver_credential", "documents"' in producer_v317 and
     '"insurance_policy", "contract", "violation", "alerts",\n                "unit_overview", "driver_overview",' in producer_v317 and
     '"min_done": 7, "min_lines": 10' in producer_v317 and
     '"min_exceptions": 1, "min_non_exceptions": 1' in producer_v317 and
     '"min_source_models": 3, "min_categories": 3' in producer_v317,
     'L7 compliance/audit cross-domain positive+exception evidence contract missing')
 req('non_exception_lines = max(total_lines - exception_lines, 0)' in producer_v317 and
     'non_exceptions=%s<%s' in producer_v317,
     'L7 positive/non-exception evidence hard gate missing')
 req('Run.search_count(domain)' not in producer_v317.split('def reporting_metrics(self, dataset, spec):',1)[1].split('def execute_reporting_gate',1)[0],
     'Generic any-run Reporting sufficiency heuristic reintroduced')
 # v34 final acceptance must reconstruct current predecessor reality and avoid display-label heuristics.
 req('engine._refresh_progress_chain(dataset, rows=predecessors)' in validation_v28 and
     'predecessors.invalidate_recordset()' in validation_v28,
     'Final Validation predecessor progress reconstruction contract missing')
 req('expected_hero_keys = tuple("HERO-%s" % letter for letter in "ABCDEF")' in validation_v28 and
     '("logical_demo_key", "in", list(expected_hero_keys))' in validation_v28 and
     'row.model_name != "fleet.vehicle"' in validation_v28,
     'Final Validation exact Hero A-F identity/target contract missing')
 req('row.model_name == "res.company"' in validation_v28 and
     'row.model_name == "res.partner"' in validation_v28 and
     'row.model_name == "hr.employee"' in validation_v28 and
     'safety.assert_safe_email(email)' in validation_v28 and
     'display_label' not in validation_v28.split('def _check_safety(self, dataset, token):',1)[1].split('def _finalize',1)[0],
     'Final Validation must validate reserved email on exact owner fields, not display labels')
 req('"first_blocker": first_blocker.check_code if first_blocker else False' in validation_v28 and
     '"blocking_detail": blocking_detail or False' in validation_v28,
     'Final Validation exact blocker payload contract missing')
 req('Reason: %s' in engine_v28 and 'last_message' in engine_v28.split('def execute_next_batch',1)[1].split('def generate_full',1)[0],
     'Execute Next 10 must surface bounded Final/Journey blocker reason')


 print('FLEETONE_DEMO_SOURCE_STATIC_VALIDATION')
 print(f'VERSION: {VERSION}')
 print('SOURCE_STATIC_VALIDATION: PASS')
 print(f'PYTHON_FILES_CHECKED: {len(py)}')
 print(f'XML_FILES_CHECKED: {len(xml)}')
 print(f'CSV_FILES_CHECKED: {len(csvs)}')
 print(f'XML_IDS: {len(xmlids)}')
 print(f'ODOO_VIEWS: {view_count}')
 print(f'OBJECT_BUTTONS: {object_buttons}')
 print('OFFICIAL_FLEETONE_DEPENDENCIES: 40/40 PASS')
 print('SUPPLEMENTAL_RECALL_OPTIONAL: PASS')
 print('DEMO_EMAIL_SAFETY_CONTRACT: PASS')
 print('CORE247_DEPENDENCY: 0')
 print('LEGACY_SQL_CONSTRAINTS: 0')
 print('ARBITRARY_MODEL_DISPATCH: 0')
 print('PRIVATE_PREDECESSOR_TOKEN_IMPORTS: 0')
 print('MANUAL_COMMIT: 0')
 print('PHASE25_FINAL_TOKENS: PASS')
 print('PHASE25E4_FIXED_PREREQUISITE_BUCKETS: 15/15 PASS')
 print('PHASE25E5_COMPOSITE_BINDING: PASS')
 print(f'MODEL_MODULE_IMPORT_COVERAGE: {len(model_files)}/{len(model_files)} PASS')
 print('DETERMINISTIC_CLOCK_REGISTRY_CONTRACT: PASS')
 print('DETERMINISTIC_CLOCK_ENV_REBIND_CONTRACT: PASS')
 print('CONTROLLED_DEMO_COMPANY_SCOPE_CONTRACT: PASS')
 print('QUICK_COMPANY_SCOPE_PROPAGATION: PASS')
 print('ENTERPRISE_COMPANY_SCOPE_PROPAGATION: PASS')
 print('NO_COMPANY_SCOPE_SUDO_BYPASS: PASS')
 print('DEMO_INTERNAL_RUNTIME_PREFLIGHT: PASS')
 print('STANDARD_STOCK_WAREHOUSE_SOURCE_CONTRACT: PASS')
 print('REUSABLE_FOUNDATION_STOCK_WAREHOUSE_BOOTSTRAP: PASS')
 print('REUSABLE_FOUNDATION_STOCK_WAREHOUSE_VALIDATION: PASS')
 print('STANDARD_PRODUCT_UOM_SOURCE_CONTRACT: PASS')
 print('QUICK_PRODUCT_CREATE_ODOO19_CONTRACT: PASS')
 print('FLEETONE_TIRE_DEFINITION_SOURCE_CONTRACT: PASS')
 print('QUICK_TIRE_DEFINITION_REQUIRED_PAYLOAD: PASS')
 print('FLEETONE_TIRE_DEFINITION_REQUIREDNESS_PREFLIGHT: PASS')
 print('FLEETONE_TIRE_DEFINITION_SELECTION_PREFLIGHT: PASS')
 print('FUEL_DRIVER_HR_EMPLOYEE_RELATION_PREFLIGHT: PASS')
 print('QUICK_ACTOR_BRIDGE_CONTRACT: PASS')
 print('QUICK_FUEL_EXTERNAL_VENDOR_RESET_SAFE_CONTRACT: PASS')
 print('QUICK_FUEL_METER_POLICY_CONTRACT: PASS')
 print('QUICK_FUEL_COMPANY_METER_POLICY_CONTRACT: PASS')
 print('FUEL_EXTERNAL_VENDOR_SOURCE_PREFLIGHT: PASS')
 print('QUICK_FLUID_EXTERNAL_RESET_SAFE_CONTRACT: PASS')
 print('QUICK_FLUID_METER_POLICY_CONTRACT: PASS')
 print('QUICK_FLUID_COMPANY_METER_POLICY_CONTRACT: PASS')
 print('FLUID_EXTERNAL_SOURCE_PREFLIGHT: PASS')
 print('QUICK_SUPPLIES_CONSUMPTION_LOCATION_CONTRACT: PASS')
 print('QUICK_SUPPLIES_OWNER_FALLBACK_RESOLVER_CONTRACT: PASS')
 print('QUICK_PURCHASE_ORDER_LINE_ODOO19_UOM_CONTRACT: PASS')
 print('PURCHASE_ORDER_LINE_UOM_SOURCE_PREFLIGHT: PASS')
 print('QUICK_SEQUENCE_INDEPENDENT_IDENTITIES: 11/11 BUCKETS / 16 DIRECT RECORDS PASS')
 print('QUICK_DETERMINISTIC_EXACT_VALUE_CONTRACT: PASS')
 print('TRANSFER_SUPPLIES_INHERITED_SEQUENCE_HOOK_CLOSURE: PASS')
 print('PURCHASE_ORDER_EXPLICIT_IDENTITY_SEQUENCE_BYPASS: PASS')
 print('QUICK_TIRE_DETERMINISTIC_IDENTITY: PASS')
 print('QUICK_15_BUCKET_MODEL_FIELD_CLOSURE: PASS')
 print('QUICK_UNKNOWN_FIELD_RUNTIME_GATE: PASS')
 print('SOURCE_COMPAT_QUICK_CLOSURE: PASS')
 print('QUICK_USER_RELATION_SEMANTIC_CLOSURE: PASS')
 print('QUICK_IMPLIED_ROLE_SEMANTICS: PASS')
 print('SOURCE_COMPAT_TICKLER_ROLE_VERSION_GATE: PASS')
 print('SOURCE_COMPAT_TICKLER_OWNER_DELETE_VERSION_GATE: PASS')
 print('QUICK_PROTECTED_CHILD_RELATION_CLOSURE: 6/6 PASS')
 print('QUICK_RESET_PARENT_UNLINK_ACCESS_PREFLIGHT: PASS')
 print('QUICK_TICKLER_CHILD_UNLINK_ACCESS_PREFLIGHT: PASS')
 print('SOURCE_COMPAT_PROTECTED_CHILD_SOURCE_ACL_CLOSURE: PASS')
 print('QUICK_ACCEPTANCE_EXACT_REGISTRY_CARDINALITY: 54/54 PASS')
 print('QUICK_OWNERSHIP_DISTRIBUTION_CONTRACT: 47 CREATED / 7 SIDE_EFFECT PASS')
 print('QUICK_FOUNDATION_REFERENCE_CONTRACT: 20/20 PASS')
 print('QUICK_RESET_ROOT_SOURCE_CAPABILITY_GATE: PASS')
 print('QUICK_PURCHASE_LINE_SIDE_EFFECT_OWNERSHIP: PASS')
 print('QUICK_PURCHASE_CANCEL_THEN_UNLINK_OWNER_LIFECYCLE: PASS')
 print('PURCHASE_ORDER_CANCEL_OWNER_METHOD_PREFLIGHT: PASS')
 print('QUICK_PURCHASE_WRITE_AUTHORITY_PREFLIGHT: PASS')
 print('QUICK_PURCHASE_CANCELLED_STATE_VERIFY: PASS')
 print(f'RESET_PREVIEW_PLANNED_ACTION_SELECTION_CLOSURE: {len(expected_planned)}/{len(expected_planned)} PASS')
 print(f'RESET_PREVIEW_PRODUCER_ACTION_DOMAIN: {len(planned_emitters)}/{len(planned_emitters)} PASS')
 print('RESET_PREVIEW_RUNTIME_PLANNED_ACTION_GUARD: PASS')
 print('QUICK_DELETE_STRATEGY_PROVENANCE_CLOSURE: PASS')
 print('QUICK_DIRECT_REGENERATE_GUARD: PASS')
 print('VALIDATION_HUMAN_READABLE_EVIDENCE_ACTION: PASS')
 print('VALIDATION_CURRENT_TOKEN_EVIDENCE_DOMAIN: PASS')
 print('VALIDATION_FAILURE_SUMMARY_PROJECTION: PASS')
 print('QUICK_RESET_OWNER_ROLE_PREFLIGHT: PASS')
 print('QUICK_RESET_SEMANTIC_PREFLIGHT: PASS')
 print('QUICK_RESET_PREVIEW_BLOCKER_ACCUMULATION: PASS')
 print('VALIDATE_DEMO_COMPANY_SCOPE_CLOSURE: PASS')
 print('RESET_PREVIEW_DEMO_COMPANY_SCOPE_CLOSURE: PASS')
 print('DATASET_DUAL_COMPANY_ALLOWED_CONTEXT: PASS')
 print('DESTRUCTIVE_FOUNDATION_SCOPE_ORDERING: PASS')
 print('RESET_PREVIEW_REAL_MATERIALIZATION: PASS')
 print('RESET_REBUILD_RPC_CONTEXT_PROPAGATION: PASS')
 print('CONFIRMATION_WIZARD_SCOPED_FALLBACK: PASS')
 print('RESET_EXECUTION_DEMO_COMPANY_SCOPE_CLOSURE: PASS')
 print('REBUILD_DEMO_COMPANY_SCOPE_CLOSURE: PASS')
 print('QUICK_REBUILD_BINDING_REVISION_CLOSURE: PASS')
 print('QUICK_POST_RESET_TERMINAL_SHAPE_CLOSURE: PASS')
 print('QUICK_REBUILD_DUAL_START_MODE: ACTIVE_OR_CLEAN_RESET PASS')
 print('QUICK_POST_RESET_BINDING_REVISION_BASELINE: PASS')
 print('RESET_REBUILD_FINGERPRINT_STATE_REVISION_CLOSURE: PASS')
 print('QUICK_CLEAN_RESET_REBUILD_NO_SECOND_DESTRUCTIVE_PASS: PASS')
 print('PARTNER_AUTOCOMPLETE_IAP_FIREWALL: PASS')
 print('SUPPLIES_OPTIONAL_XMLID_COMPATIBILITY_CONTRACT: PASS')
 print(f'ODOO19_IR_UI_MENU_RECORDS_CHECKED: {len(direct_menu_records)}')
 print('ODOO19_IR_UI_MENU_GROUP_FIELD_CONTRACT: PASS')
 print('DEMO_DEDICATED_ROOT_MENU: PASS')
 print('DEMO_MENU_ANCESTOR_INDEPENDENCE: PASS')
 print('DEMO_APPLICATION_ENTRY: PASS')
 print('FLEETONE_SETTINGS_REACHABILITY: PASS')
 print('DEMO_SAFETY_BLOCK_INSIDE_FLEETONE_APP: PASS')
 print('GENERATION_LATCH_UI_REACHABILITY: PASS')
 print('DESTRUCTIVE_LATCH_UI_REACHABILITY: PASS')
 print('DEMO_SAFETY_PARAMETER_WRITE_READBACK: PASS')
 print('DEMO_SAFETY_BACKEND_READBACK_FIELDS: PASS')
 print('SOURCE_COMPAT_READY_OWNERSHIP_GUARD: PASS')
 print('PERMANENT_BANNER_LIVE_STATUS_CLARITY: PASS')
 print('ODOO_RUNTIME: NOT_RUN')
 print('SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES')
if __name__=='__main__':
 try:main()
 except Exception as e:
  print('FAIL:',e,file=sys.stderr);sys.exit(1)
