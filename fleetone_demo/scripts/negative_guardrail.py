#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
import os,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
VALID='scripts/validate_manifest.py'
def repl(p,a,b):
 s=p.read_text()
 if a not in s: raise RuntimeError(f'anchor missing: {a}')
 p.write_text(s.replace(a,b,1))
def add(p,text): p.write_text(p.read_text()+text)
def replall(p,a,b):
 s=p.read_text()
 if a not in s: raise RuntimeError(f'anchor missing: {a}')
 p.write_text(s.replace(a,b))
def run(name,mut):
 with tempfile.TemporaryDirectory(prefix='fleetone_demo_neg_') as td:
  d=Path(td)/'fleetone_demo'; shutil.copytree(ROOT,d,ignore=shutil.ignore_patterns('__pycache__','*.pyc','SOURCE_STATIC_VALIDATION.txt','NEGATIVE_GUARDRAIL_VALIDATION.txt'))
  mut(d)
  p=subprocess.run([sys.executable,str(d/VALID)],cwd=d,text=True,capture_output=True)
  if p.returncode==0: print('FAIL:',name,'not rejected'); raise SystemExit(1)
  line=(p.stderr or p.stdout).strip().splitlines()[-1] if (p.stderr or p.stdout).strip() else 'validator rejected'
  print(f'{name}: PASS — {line}')

def reintroduce_sibling_settings_app(d):
 p=d/'views/res_config_settings_views.xml'
 s=p.read_text()
 start='<xpath expr="//app[@name=\'fleetone\']" position="inside">'
 if start not in s: raise RuntimeError('settings sibling mutation anchor missing')
 s=s.replace(start, start+'\n        <app string="Demo Dataset" name="fleetone_demo">', 1)
 marker='          </setting>\n        </block>\n      </xpath>'
 if marker not in s: raise RuntimeError('settings sibling closing anchor missing')
 s=s.replace(marker, '          </setting>\n        </block>\n        </app>\n      </xpath>', 1)
 p.write_text(s)
cases=[
 ('DIGIT_BACKUP',lambda d:(d/'0_backup.py').write_text('# backup')),
 ('CORE247_DEPENDENCY',lambda d:repl(d/'__manifest__.py',"'base', 'web'","'base', 'web', 'core247_base'")),
 ('OFFICIAL_40_LOSS',lambda d:repl(d/'__manifest__.py',", 'fleetone_ai_predictive'","")),
 ('SUPPLEMENTAL_HARD_DEPENDENCY',lambda d:repl(d/'__manifest__.py',"'fleetone_ai_predictive']","'fleetone_ai_predictive', 'fleetone_maintenance_recall']")),
 ('LEGACY_SQL_CONSTRAINT',lambda d:add(d/'models/demo_record.py','\n_sql_constraints=[]\n')),
 ('SAFE_EVAL',lambda d:add(d/'models/demo_internal.py','\nfrom odoo.tools.safe_eval import safe_eval\ndef bad_safe_eval(): return safe_eval(\"1\")\n')),
 ('DYNAMIC_REGISTRY_DISPATCH',lambda d:add(d/'models/demo_registry_rebind_phase25.py','\ndef bad(self,row): return self.env[row.model_name]\n')),
 ('PRIVATE_AI_TOKEN',lambda d:add(d/'models/demo_internal.py','\n_AI_INTERNAL_TOKEN = object()\n')),
 ('MANUAL_COMMIT',lambda d:add(d/'models/demo_operation_runtime_phase25.py','\ndef bad(self): self.env.cr.commit()\n')),
 ('PHASE7_SAVEPOINT_LOSS',lambda d:repl(d/'models/demo_operation_runtime_phase25.py','with self.env.cr.savepoint():','if True:')),
 ('FOUNDATION_BOOTSTRAP_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','def bootstrap_for_quick','def removed_bootstrap_for_quick')),
 ('FOUNDATION_BINDING_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','def assert_dataset_binding','def removed_assert_dataset_binding')),
 ('FOUNDATION_STOCK_WAREHOUSE_BOOTSTRAP_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','def _ensure_standard_stock_warehouse(self, company):','def removed_ensure_standard_stock_warehouse(self, company):')),
 ('FOUNDATION_STOCK_WAREHOUSE_OWNER_API_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','self.env["stock.warehouse"].create({','self.env["stock.location"].create({')),
 ('FOUNDATION_STOCK_WAREHOUSE_ANCHOR_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','(15,"FND-STOCK-WAREHOUSE","foundation.stock.warehouse",warehouse,"stock"','(15,"FND-STOCK-WAREHOUSE-REMOVED","foundation.stock.warehouse",warehouse,"stock"')),
 ('FOUNDATION_STOCK_WAREHOUSE_VALIDATION_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','def _validate_standard_stock_warehouse(self, warehouse, company):','def removed_validate_standard_stock_warehouse(self, warehouse, company):')),
 ('SOURCE_COMPAT_STOCK_WAREHOUSE_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"lot_stock_id",','')),
 ('QUICK_PRODUCT_LEGACY_PURCHASE_UOM_FIELD',lambda d:repl(d/'models/demo_master_generator_phase24b.py','"uom_id":unit_uom.id})','"uom_id":unit_uom.id,"uom_po_id":unit_uom.id})')),
 ('SOURCE_COMPAT_PRODUCT_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"product_tmpl_id")','"product_tmpl_id_removed")')),
 ('QUICK_TIRE_DEFINITION_SIZE_LOSS',lambda d:repl(d/'models/demo_master_generator_phase24b.py','"size":"11R22.5",','')),
 ('QUICK_TIRE_DEFINITION_REQUIRED_SELECTION_LOSS',lambda d:repl(d/'models/demo_master_generator_phase24b.py','"application":"all_position",','')),
 ('SOURCE_COMPAT_TIRE_DEFINITION_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"size","application"','"application"')),
 ('SOURCE_COMPAT_TIRE_REQUIREDNESS_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','CRITICAL_REQUIRED_FIELDS={','CRITICAL_REQUIRED_FIELDS_REMOVED={')),
 ('SOURCE_COMPAT_TIRE_SELECTION_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"all_position",','"removed_all_position",')),
 ('REGISTRY_REBIND_TOKEN_LOSS',lambda d:repl(d/'models/demo_registry_rebind_phase25.py','_REBIND_TOKEN = object()','_REBIND_TOKEN = None')),
 ('REGISTER_EXACT_LOSS',lambda d:repl(d/'models/demo_registry_rebind_phase25.py','def register_exact','def removed_register_exact')),
 ('REBUILD_GENERATE_LOSS',lambda d:repl(d/'models/demo_rebuild_service_phase25.py','dataset.action_generate()','dataset.action_run_source_preflight()')),
 ('REBUILD_VALIDATE_LOSS',lambda d:repl(d/'models/demo_rebuild_service_phase25.py','dataset.action_validate_dataset()','dataset.invalidate_recordset()')),
 ('E4_RESERVED_REGISTER_COLLISION',lambda d:(repl(d/'models/demo_quick_transaction_phase25e4.py','def _register_demo_record(self,','def _register(self,'),repl(d/'models/demo_quick_transaction_phase25e4.py','self._register_demo_record(','self._register('))),
 ('E4_REGISTRY_HELPER_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','def _register_demo_record(self,','def removed_register_demo_record(self,')),
 ('E4_CONTRACT_VERSION_DRIFT',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','2026.09.09.27E4','2026.BAD')),
 ('E4_BUCKET_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','"trip_vals":1','"trip_vals":2')),
 ('E4_FUEL_OWNER_VALIDATE_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','r.action_validate()','r.write({"state":"validated"})')),
 ('E4_RESET_OWNER_LOSS',lambda d:repl(d/'models/demo_quick_transaction_reset_phase25e4.py','record.action_reset_to_draft()','record.write({"state":"draft"})',)),
 ('E4_TIRE_MOVE_GUARD_LOSS',lambda d:repl(d/'models/demo_quick_transaction_reset_phase25e4.py','("fleetone.tire.move", [("tire_id", "=", record.id)], "Tire Move"),','')),
 ('E5_CONTRACT_VERSION_DRIFT',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','2026.09.09.30E5','2026.BAD')),
 ('E5_FUEL_DRIVER_MODEL_DRIFT',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"driver_id":employee.id','"driver_id":driver.id')),
 ('E5_QUICK_ACTOR_BRIDGE_GUARD_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','def _assert_quick_actor_bridge(self, company, driver, employee):','def removed_assert_quick_actor_bridge(self, company, driver, employee):')),
 ('SOURCE_COMPAT_FUEL_DRIVER_RELATION_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','("fleetone.fuel.ticket","driver_id"):"hr.employee"','("fleetone.fuel.ticket","driver_id"):"fleetone.driver"')),
 ('QUICK_FUEL_MANUAL_TANK_PATH_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"source_kind":"external_vendor"','"source_kind":"manual"')),
 ('QUICK_FUEL_EXTERNAL_COST_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"external_unit_cost":1.50+i*0.05','"external_unit_cost_removed":1.50+i*0.05')),
 ('QUICK_FUEL_METER_POLICY_DRIFT',lambda d:repl(d/'models/demo_master_generator_phase24b.py','"require_meter":False','"require_meter":True')),
 ('QUICK_FUEL_COMPANY_METER_POLICY_DRIFT',lambda d:repl(d/'models/demo_foundation_service.py','"fleetone_fuel_require_meter":False','"fleetone_fuel_require_meter":True')),
 ('SOURCE_COMPAT_FUEL_COMPANY_POLICY_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"res.company":("fleetone_fuel_require_meter","fleetone_fluid_require_meter","fleetone_supplies_consumption_location_id"),','"res.company":("fleetone_fluid_require_meter","fleetone_supplies_consumption_location_id"),')),
 ('SOURCE_COMPAT_FUEL_EXTERNAL_VENDOR_SELECTION_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"source_kind":("external_vendor",)','"source_kind":("manual",)')),
 ('QUICK_FLUID_TYPE_METER_POLICY_DRIFT',lambda d:repl(d/'models/demo_master_generator_phase24b.py','"integration_mode":"external","meter_required":False','"integration_mode":"external","meter_required":True')),
 ('QUICK_FLUID_COMPANY_METER_POLICY_DRIFT',lambda d:repl(d/'models/demo_foundation_service.py','"fleetone_fluid_require_meter":False','"fleetone_fluid_require_meter":True')),
 ('QUICK_FLUID_MASTER_MODE_DRIFT',lambda d:repl(d/'models/demo_master_generator_phase24b.py','"integration_mode":"external"','"integration_mode":"stock"')),
 ('QUICK_FLUID_TICKET_MODE_DRIFT',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"inventory_mode":"external","external_unit_cost":12.50','"inventory_mode":"stock","external_unit_cost":12.50')),
 ('SOURCE_COMPAT_FLUID_COMPANY_POLICY_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone_fuel_require_meter","fleetone_fluid_require_meter"','"fleetone_fuel_require_meter",')),
 ('SOURCE_COMPAT_FLUID_EXTERNAL_SELECTION_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"inventory_mode":("external",)','"inventory_mode":("stock",)')),
 ('QUICK_SUPPLIES_INTERNAL_CONSUMPTION_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"consumption_location_id":supplies_consumption.id','"consumption_location_id":f["stock_b"].id')),
 ('QUICK_SUPPLIES_OWNER_FALLBACK_RESOLVER_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','def _resolve_quick_supplies_consumption_location(self, company):','def removed_resolve_quick_supplies_consumption_location(self, company):')),
 ('QUICK_SUPPLIES_COMPANY_CONFIG_PRECEDENCE_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','company.fleetone_supplies_consumption_location_id','company.fleetone_supplies_default_source_location_id')),
 ('QUICK_SUPPLIES_OPTIONAL_XMLID_STRICT_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','self.env.ref("stock.stock_location_inventory",raise_if_not_found=False)','self.env.ref("stock.stock_location_inventory")')),
 ('QUICK_SUPPLIES_FALLBACK_SEARCH_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','("usage","=","inventory")','("usage","=","internal")')),
 ('SOURCE_COMPAT_SUPPLIES_LOCATION_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"stock.location":("active","usage","company_id"),','')),
 ('SOURCE_COMPAT_SUPPLIES_COMPANY_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone_supplies_consumption_location_id"','"fleetone_supplies_consumption_location_id_removed"')),
 ('SOURCE_COMPAT_SUPPLIES_OPTIONAL_XMLID_HARD_GATE_REINTRODUCED',lambda d:repl(d/'models/demo_compatibility_service.py','CRITICAL_XMLIDS=("fleetone_base.menu_fleetone_root"','CRITICAL_XMLIDS=("stock.stock_location_inventory","fleetone_base.menu_fleetone_root"')),
 ('QUICK_PURCHASE_LEGACY_UOM_FIELD_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"product_uom_id":f["unit_uom"].id','"product_uom":f["unit_uom"].id')),
 ('QUICK_TIRE_MUTABLE_SEQUENCE_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"tire_id":f"NLDQTIRE{i:06d}"','"tire_id":"New"')),
 ('QUICK_FUEL_DETERMINISTIC_IDENTITY_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"name":f"NLD-Q-FUEL-{i+1:02d}",','')),
 ('E4_BUCKET_FIELD_CLOSURE_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','BUCKET_FIELD_CONTRACTS={','BUCKET_FIELD_CONTRACTS_REMOVED={')),
 ('E4_DETERMINISTIC_IDENTITY_GATE_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','DETERMINISTIC_IDENTITY_FIELDS={','DETERMINISTIC_IDENTITY_FIELDS_REMOVED={')),
 ('E4_UNKNOWN_FIELD_GATE_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','unknown=set(vals)-set(model_fields)','unknown=set()')),
 ('SOURCE_COMPAT_QUICK_CLOSURE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','issues += producer.source_contract_issues()','issues += []')),
 ('SOURCE_COMPAT_PURCHASE_UOM_FIELD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"product_uom_id","price_unit"','"price_unit"')),
 ('QUICK_USER_RELATION_SEMANTIC_MAP_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','USER_FIELD_CONTRACTS={','USER_FIELD_CONTRACTS_REMOVED={')),
 ('QUICK_USER_IMPLIED_ROLE_CHECK_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','user.has_group(required_group)','required_group in user.group_ids')),
 ('QUICK_PM_HIDDEN_RESPONSIBLE_DEFAULT_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py',',"responsible_user_id":False','')),
 ('SOURCE_COMPAT_TICKLER_ROLE_VERSION_GATE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','MINIMUM_MODULE_VERSIONS={"fleetone_tickler":"19.0.2.0.3"}','MINIMUM_MODULE_VERSIONS={}')),
 ('QUICK_PROTECTED_CHILD_RELATION_CLOSURE_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','("fleetone.tickler.event", "tickler_id", "fleetone.vehicle.tickler")','("fleetone.tickler.event", "tickler_id", "fleetone.trip")')),
 ('QUICK_PROTECTED_CHILD_SOURCE_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','def protected_child_source_issues(self):','def removed_protected_child_source_issues(self):')),
 ('QUICK_RESET_PARENT_UNLINK_ACCESS_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_standard_owner_reset.py','record.check_access("unlink")','True  # removed exact unlink ACL check')),
 ('QUICK_TICKLER_CHILD_UNLINK_ACCESS_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_quick_transaction_reset_phase25e4.py',').check_access("unlink")',')  # removed Tickler child unlink ACL check')),
 ('SOURCE_COMPAT_PROTECTED_CHILD_DELETE_ACCESS_CLOSURE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','issues += quick_contract.protected_child_source_issues()','issues += []')),
 ('DETERMINISTIC_IDENTITY_SERVICE_IMPORT_LOSS',lambda d:repl(d/'models/__init__.py','from . import demo_deterministic_identity\n','')),
 ('DETERMINISTIC_IDENTITY_SERVICE_MODEL_LOSS',lambda d:repl(d/'models/demo_deterministic_identity.py','_name = "fleetone.demo.deterministic.identity"','_name = "fleetone.demo.deterministic.identity.removed"')),
 ('QUICK_TRANSFER_DETERMINISTIC_IDENTITY_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"name":"NLD-Q-TRF-01",','')),
 ('QUICK_SUPPLIES_DETERMINISTIC_IDENTITY_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"name":"NLD-Q-SUP-01",','')),
 ('QUICK_PURCHASE_ORDER_DETERMINISTIC_IDENTITY_LOSS',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','"name":"NLD-Q-RFQ-01",','')),
 ('QUICK_DETERMINISTIC_EXACT_VALUE_DRIFT',lambda d:repl(d/'models/demo_deterministic_identity.py','"NLD-Q-RFQ-01",','"NLD-Q-RFQ-RANDOM",')),
 ('QUICK_INHERITED_SEQUENCE_HOOK_CONTRACT_DRIFT',lambda d:repl(d/'models/demo_deterministic_identity.py','"fleetone.inventory.transfer": "fleetone.inventory.transfer",','"fleetone.inventory.transfer": "fleetone.inventory.transfer.removed",')),
 ('E4_DETERMINISTIC_EXACT_GATE_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','self.env["fleetone.demo.deterministic.identity"].assert_prerequisites(prerequisites)','True  # removed exact deterministic identity gate')),
 ('SOURCE_COMPAT_DETERMINISTIC_IDENTITY_SERVICE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone.demo.deterministic.identity":("identity_fields","contract_snapshot","source_contract_issues","assert_prerequisites"),','')),
 ('ODOO19_TREE',lambda d:repl(d/'views/demo_record_views.xml','<list','<tree')),
 ('ODOO19_RES_GROUP_CATEGORY_ID',lambda d:repl(d/'security/fleetone_demo_security.xml','<field name="privilege_id" ref="res_groups_privilege_fleetone_demo"/>','<field name="category_id" ref="module_category_fleetone_demo"/>')),
 ('PREDECESSOR_ROLE_ESCALATION',lambda d:repl(d/'security/fleetone_demo_security.xml',"[(6, 0, [ref('group_demo_viewer')])]","[(6, 0, [ref('group_demo_viewer'), ref('fleetone_tool.group_fleetone_tool_manager')])]")),
 ('GENERATION_LATCH_LOSS',lambda d:repl(d/'data/fleetone_demo_parameters.xml','fleetone_demo.allow_generation','fleetone_demo.allow_generation_removed')),
 ('DESTRUCTIVE_LATCH_LOSS',lambda d:repl(d/'data/fleetone_demo_parameters.xml','fleetone_demo.allow_destructive_actions','fleetone_demo.allow_destructive_actions_removed')),
 ('ODOO19_IR_UI_MENU_LEGACY_GROUPS_ID',lambda d:repl(d/'views/demo_menu.xml','<field name="group_ids"','<field name="groups_id"')),
 ('ODOO19_IR_UI_MENU_RUNTIME_TEST_FIELD_DRIFT',lambda d:repl(d/'tests/test_demo_contracts.py','menu.group_ids','menu.groups_id')),
 ('DEMO_MENU_SYSTEM_DISCOVERABILITY_LOSS',lambda d:repl(d/'views/demo_menu.xml',"ref('base.group_system'), ref('fleetone_demo.group_demo_viewer')","ref('fleetone_demo.group_demo_viewer')")),
 ('DEMO_MENU_ANCESTOR_INDEPENDENCE_LOSS',lambda d:repl(d/'views/demo_menu.xml','<field name="parent_id" eval="False"/>','<field name="parent_id" ref="fleetone_base.menu_fleetone_configuration"/>')),
 ('DEMO_MENU_ROOT_ACTION_LOSS',lambda d:repl(d/'views/demo_menu.xml','<field name="action" ref="action_demo_datasets"/>','<field name="action" eval="False"/>')),
 ('DEMO_APPLICATION_ENTRY_LOSS',lambda d:repl(d/'__manifest__.py',"'application': True","'application': False")),
 ('QUICK_RESET_ACTION_LOSS',lambda d:repl(d/'models/demo_dataset.py','def action_open_reset(self):','def removed_action_open_reset(self):')),
 ('QUICK_WORKFLOW_LABEL_LOSS',lambda d:repl(d/'views/demo_dataset_views.xml','5. Reset Quick','5. Hidden Reset')),
 ('DESTRUCTIVE_UI_AUTHORITY_BROADENED',lambda d:repl(d/'views/demo_dataset_views.xml','groups="fleetone_demo.group_demo_manager"/>','groups="base.group_system,fleetone_demo.group_demo_manager"/>')),
 ('FLEETONE_SETTINGS_CANONICAL_APP_ANCHOR_LOSS',lambda d:repl(d/'views/res_config_settings_views.xml',"//app[@name='fleetone']",'//form')),
 ('DEMO_SETTINGS_SIBLING_APP_REINTRODUCED',reintroduce_sibling_settings_app),
 ('DEMO_SAFETY_SYSTEM_ADMIN_SCOPE_LOSS',lambda d:repl(d/'views/res_config_settings_views.xml','<block title="NON-PRODUCTION Demo Safety" groups="base.group_system">','<block title="NON-PRODUCTION Demo Safety" groups="fleetone_demo.group_demo_manager">')),
 ('GENERATION_LATCH_UI_FIELD_LOSS',lambda d:repl(d/'views/res_config_settings_views.xml','name="fleetone_demo_allow_generation"','name="fleetone_demo_allow_generation_removed"')),
 ('GENERATION_LATCH_EXPLICIT_WRITEBACK_LOSS',lambda d:repl(d/'models/res_config_settings.py','"fleetone_demo.allow_generation",\n            "True" if self.fleetone_demo_allow_generation else "False",','"fleetone_demo.allow_generation_removed",\n            "True" if self.fleetone_demo_allow_generation else "False",')),
 ('GENERATION_LATCH_READBACK_VERIFY_LOSS',lambda d:repl(d/'models/res_config_settings.py','FleetOne Demo Generation safety latch did not persist.','FleetOne Demo Generation safety latch check removed.')),
 ('DEMO_SAFETY_BACKEND_READBACK_METHOD_LOSS',lambda d:repl(d/'models/demo_safety_phase24b.py','def generation_enabled(self):','def removed_generation_enabled(self):')),
 ('SOURCE_COMPAT_EMPTY_FAILED_RECOVERY_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','has_active_registry = bool(self.env["fleetone.demo.record"].search_count([','has_active_registry = True or bool(self.env["fleetone.demo.record"].search_count([')),
 ('PERMANENT_BANNER_CLARITY_LOSS',lambda d:repl(d/'views/demo_dataset_views.xml','This red banner is a permanent safety notice, not a live failure indicator.','This banner is an error.')),
 ('DEMO_CLOCK_IMPORT_LOSS',lambda d:repl(d/'models/__init__.py','from . import demo_clock\n','')),
 ('DEMO_CLOCK_MODEL_CONTRACT_LOSS',lambda d:repl(d/'models/demo_clock.py','_name = "fleetone.demo.clock"','_name = "fleetone.demo.clock.removed"')),
 ('DEMO_CLOCK_METHOD_CONTRACT_LOSS',lambda d:repl(d/'models/demo_clock.py','def for_dataset(self, dataset):','def removed_for_dataset(self, dataset):')),
 ('DEMO_CLOCK_ENV_REBIND_LOSS',lambda d:repl(d/'models/demo_clock.py','def with_env(self, env):','def removed_with_env(self, env):')),
 ('DEMO_INTERNAL_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','INTERNAL_RUNTIME_CONTRACTS={"fleetone.demo.clock":("for_dataset",),"fleetone.demo.company.scope":("activate_for_generation","activate_for_dataset"),"fleetone.demo.deterministic.identity":("identity_fields","contract_snapshot","source_contract_issues","assert_prerequisites"),"fleetone.demo.quick.acceptance.contract":("registry_shape_issues","clean_reset_shape_issues","semantic_reset_issues","protected_child_source_issues","reset_root_source_capability_issues","reset_unlink_access_issues","runtime_reset_authority_issues","assert_rebuild_preview_shape","assert_rebuild_source_ready","capture_binding_revisions","assert_rebuild_rebound")}','INTERNAL_RUNTIME_CONTRACTS={}')),
 ('DEMO_COMPANY_SCOPE_IMPORT_LOSS',lambda d:repl(d/'models/__init__.py','from . import demo_company_scope\n','')),
 ('DEMO_COMPANY_SCOPE_METHOD_LOSS',lambda d:repl(d/'models/demo_company_scope.py','def activate_for_generation(self, company):','def removed_activate_for_generation(self, company):')),
 ('DEMO_COMPANY_SCOPE_USER_ENROLLMENT_LOSS',lambda d:repl(d/'models/demo_company_scope.py','user.write({"company_ids": [(4, company.id)]})','pass  # removed user company enrollment')),
 ('DEMO_COMPANY_SCOPE_WITH_COMPANY_LOSS',lambda d:repl(d/'models/demo_company_scope.py','scoped = self.with_company(company)','scoped = self')),
 ('DEMO_COMPANY_SCOPE_SUDO_BYPASS',lambda d:repl(d/'models/demo_company_scope.py','return self.env["res.users"].browse(self.env.uid)','return self.env["res.users"].sudo().browse(self.env.uid)')),
 ('QUICK_COMPANY_SCOPE_PROPAGATION_LOSS',lambda d:repl(d/'models/demo_profile_generator.py','scope.env["fleetone.demo.quick.composite"]','self.env["fleetone.demo.quick.composite"]')),
 ('ENTERPRISE_COMPANY_SCOPE_PROPAGATION_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','partners = service._generate_partners','partners = self._generate_partners')),
 ('PARTNER_AUTOCOMPLETE_IAP_FIREWALL_LOSS',lambda d:repl(d/'models/demo_safety_phase24b.py','with_context(install_demo=True).create(vals)','create(vals)')),
 ('QUICK_ACCEPTANCE_REGISTRY_SHAPE_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','"quick.tire": {"count": 4','"quick.tire": {"count": 3')),
 ('QUICK_RESET_OWNER_ROLE_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','generator.REQUIRED_ROLES','()')),
 ('QUICK_RESET_SEMANTIC_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_quick_transaction_reset_phase25e4.py','def _assert_resettable_contract(self, row, record, adapter):','def removed_assert_resettable_contract(self, row, record, adapter):')),
 ('QUICK_RESET_PREVIEW_BLOCKER_ACCUMULATION_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','except (ValidationError, AccessError) as exc:','except RuntimeError as exc:')),
 ('SOURCE_COMPAT_CURRENT_UNLINK_REINTRODUCED',lambda d:repl(d/'models/demo_compatibility_service.py','issues += quick_contract.protected_child_source_issues()','issues += quick_contract.protected_child_source_issues()\n            issues += quick_contract.reset_unlink_access_issues(dataset)')),
 ('SOURCE_COMPAT_CURRENT_ROLE_REINTRODUCED',lambda d:repl(d/'models/demo_compatibility_service.py','issues += producer.source_contract_issues()','issues += producer.source_contract_issues()\n            issues += ["owner_role:"+x for x in producer.REQUIRED_ROLES if not self.env.user.has_group(x)]')),
 ('SOURCE_COMPAT_DATASET_SCOPE_REINTRODUCED',lambda d:repl(d/'models/demo_compatibility_service.py','issues=self.source_contract_issues(dataset)','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)\n        issues=self.with_env(scope.env).source_contract_issues(dataset.with_env(scope.env))')),
 ('SOURCE_COMPAT_OWNER_ACCESS_PROBE_REINTRODUCED',lambda d:repl(d/'models/demo_compatibility_service.py','issues=self.source_contract_issues(dataset)','self.env["fleetone.trip"].search([]).check_access("unlink")\n        issues=self.source_contract_issues(dataset)')),
 ('QUICK_RUNTIME_AUTHORITY_SPLIT_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','issues.extend(self.runtime_reset_authority_issues(dataset))','issues.extend([])')),
 ('VALIDATE_COMPANY_SCOPE_CLOSURE_LOSS',lambda d:repl(d/'models/demo_validation_service.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','scope = self.env["fleetone.demo.company.scope"]')),
 ('RESET_PREVIEW_COMPANY_SCOPE_CLOSURE_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','scope = self.env["fleetone.demo.company.scope"]')),
 ('RESET_EXECUTION_COMPANY_SCOPE_CLOSURE_LOSS',lambda d:repl(d/'models/demo_reset_service_phase24b.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','scope = self.env["fleetone.demo.company.scope"]')),
 ('REBUILD_COMPANY_SCOPE_CLOSURE_LOSS',lambda d:repl(d/'models/demo_rebuild_service_phase25.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','scope = self.env["fleetone.demo.company.scope"]')),
 ('QUICK_REBUILD_BINDING_REVISION_LOSS',lambda d:repl(d/'models/demo_rebuild_service_phase25.py','quick_contract.assert_rebuild_rebound(dataset, before_revisions)','quick_contract.assert_registry_shape_and_roles(dataset)')),
 ('QUICK_PURCHASE_LINE_SIDE_EFFECT_CLASSIFICATION_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','"standard.purchase.order.line": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"}','"standard.purchase.order.line": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "CASCADE_RESETTABLE"}')),
 ('QUICK_PURCHASE_LINE_DELETE_STRATEGY_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','"standard.purchase.order.line": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "CASCADE_RESETTABLE"}','"standard.purchase.order.line": {"count": 1, "ownership_type": "side_effect_owned", "delete_strategy": "DIRECT_RESETTABLE"}')),
 ('QUICK_SIDE_EFFECT_PROVENANCE_GATE_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','not row.parent_logical_key','False')),
 ('QUICK_DIRECT_REGENERATE_GUARD_LOSS',lambda d:repl(d/'models/demo_dataset.py','self.env["fleetone.demo.quick.acceptance.contract"].assert_generation_clean_slate(self)','True  # removed Quick clean-slate generation guard')),
 ('QUICK_CROSS_DATASET_ACTIVE_GUARD_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','("dataset_id.profile", "=", "quick"),','("dataset_id.profile", "=", "removed"),')),
 ('VALIDATION_HUMAN_EVIDENCE_ACTION_LOSS',lambda d:repl(d/'models/demo_dataset.py','action = self.action_open_validation()','action = dict(summary)')),
 ('VALIDATION_CURRENT_TOKEN_DOMAIN_LOSS',lambda d:repl(d/'models/demo_dataset.py','("validation_token", "=", summary.get("validation_token")),','("validation_token", "=", self.validation_token),')),
 ('VALIDATION_FAILURE_SUMMARY_PROJECTION_LOSS',lambda d:repl(d/'models/demo_validation_service.py','"failure_message": blocking_detail or False','"failure_message": False')),
 ('QUICK_POST_RESET_TERMINAL_SHAPE_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','def clean_reset_shape_issues(self, dataset):','def removed_clean_reset_shape_issues(self, dataset):')),
 ('QUICK_REBUILD_DUAL_START_MODE_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','mode = "clean_reset"','mode = "removed_clean_reset"')),
 ('REBUILD_PREVIEW_POST_RESET_HANDOFF_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','quick_contract.assert_rebuild_preview_shape(dataset)','quick_contract.assert_registry_shape_and_roles(dataset)')),
 ('RESET_REBUILD_FINGERPRINT_BINDING_REVISION_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','"binding_revision": registry_by_id[s["registry_row_id"]].binding_revision,','')),
 ('QUICK_CLEAN_RESET_REBUILD_NOOP_VERIFY_LOSS',lambda d:repl(d/'models/demo_rebuild_service_phase25.py','reset_result = reset_service.verify_reset(dataset)','reset_result = reset_service._execute_reset(dataset, fresh, operation_type="rebuild")')),
 ('RESET_PREVIEW_FOUNDATION_PRESCOPE_REGRESSION',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','self.env["fleetone.demo.safety"].assert_demo_company_owned(dataset)\n        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)')),
 ('RESET_EXECUTION_FOUNDATION_PRESCOPE_REGRESSION',lambda d:repl(d/'models/demo_reset_service_phase24b.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','safety.assert_demo_company_owned(dataset)\n        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)')),
 ('REBUILD_FOUNDATION_PRESCOPE_REGRESSION',lambda d:repl(d/'models/demo_rebuild_service_phase25.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','safety.assert_demo_company_owned(dataset)\n        scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)')),
 ('DATASET_DUAL_COMPANY_CONTEXT_LOSS',lambda d:repl(d/'models/demo_company_scope.py','control_id = dataset.control_company_id.id if dataset.control_company_id else False','control_id = False')),
 ('RESET_PREVIEW_REAL_MATERIALIZATION_LOSS',lambda d:repl(d/'models/demo_dataset.py','"res_id": preview.id,','"res_id": False,')),
 ('RESET_REBUILD_RPC_CONTEXT_LOSS',lambda d:repl(d/'models/demo_dataset.py','action_context = scope_service.action_context_for_dataset(','action_context = dict(')),
 ('CONFIRMATION_SCOPED_FALLBACK_LOSS',lambda d:repl(d/'wizards/demo_reset_rebuild.py','scope = self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','scope = self.env["fleetone.demo.company.scope"]')),
 ('QUICK_WORKSHOP_FOUNDATION_ANCHOR_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','WORKSHOP_ANCHOR_CODE = "FND-LOC-WORKSHOP"','WORKSHOP_ANCHOR_CODE = "FND-LOC-WORKSHOP-REMOVED"')),
 ('QUICK_WORKSHOP_LOCATION_OWNED_REINTRODUCED',lambda d:repl(d/'models/demo_quick_composite_phase25e5.py','workshop_loc=a["FND-LOC-WORKSHOP"]','workshop_loc=self.env["fleetone.location"].create({"company_id":company.id,"code":"NLD-QWS","name":"Bad","location_type":"workshop","active":True})\n        # quick.foundationless.workshop.location QUICK/MASTER/WORKSHOP-LOCATION')),
 ('QUICK_WORKSHOP_RESET_ADAPTER_REINTRODUCED',lambda d:repl(d/'models/demo_reset_adapter_phase24b.py','        "standard.purchase.order":','        "quick.foundationless.workshop.location": {"model_name":"fleetone.location","adapter_key":"standard_exact_unlink","binding_status":"BAD","delete_priority":8990},\n        "standard.purchase.order":')),
 ('QUICK_WORKSHOP_ACCEPTANCE_SLOT_REINTRODUCED',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','        "standard.purchase.order":','        "quick.foundationless.workshop.location": {"count": 1, "ownership_type": "created_owned", "delete_strategy": "DIRECT_RESETTABLE"},\n        "standard.purchase.order":')),
 ('V29_WORKSHOP_REGISTRY_MIGRATION_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','def migrate_v30_workshop_anchor(self):','def removed_migrate_v30_workshop_anchor(self):')),
 ('V30_WORKSHOP_MIGRATION_ENTRYPOINT_LOSS',lambda d:repl(d/'migrations/19.0.1.0.30/post-migrate.py','env["fleetone.demo.foundation.service"].migrate_v30_workshop_anchor()','True  # removed migration invocation')),
 ('V30_WORKSHOP_MIGRATION_BUSINESS_UNLINK_BYPASS',lambda d:(d/'migrations/19.0.1.0.30/post-migrate.py').write_text((d/'migrations/19.0.1.0.30/post-migrate.py').read_text()+'\n# forbidden mutation probe\nenv["fleetone.location"].browse(1).unlink()\n')),
 ('QUICK_CLEAN_RESET_FOUNDATION_REFERENCE_GATE_LOSS',lambda d:repl(d/'models/demo_quick_acceptance_contract.py','        issues = []\n        # v30 clean-reset must preserve the exact reusable Foundation binding too;\n        # Rebuild may not accept missing or unexpected reference-only rows.\n        issues.extend(self.foundation_reference_shape_issues(dataset))\n        rows = self._owned_rows(dataset)','        issues = []\n        rows = self._owned_rows(dataset)')),
 ('QUICK_RESET_ROOT_SOURCE_CAPABILITY_GATE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','issues += quick_contract.reset_root_source_capability_issues()','issues += []')),
 ('QUICK_PURCHASE_CANCEL_BEFORE_UNLINK_LOSS',lambda d:repl(d/'models/demo_standard_owner_reset.py','                rec.button_cancel()','                True  # owner cancel removed')),
 ('PURCHASE_ORDER_CANCEL_METHOD_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','CRITICAL_METHODS={"purchase.order":("button_cancel",),','CRITICAL_METHODS={')),
 ('QUICK_PURCHASE_WRITE_AUTHORITY_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_standard_owner_reset.py','                record.check_access("write")','                True  # write access preflight removed')),
 ('QUICK_PURCHASE_CANCELLED_STATE_VERIFY_LOSS',lambda d:repl(d/'models/demo_standard_owner_reset.py','                if rec.state != \"cancel\":\n                    raise ValidationError(_(\"Purchase Order did not reach Cancelled state before Demo unlink.\"))','                if False:\n                    raise ValidationError(_(\"Purchase Order did not reach Cancelled state before Demo unlink.\"))')),
 ('RESET_PREVIEW_OWNER_CANCEL_SELECTION_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','        ("owner_cancel_then_unlink", "Owner Cancel then Unlink"),\n','')),
 ('RESET_PREVIEW_PLANNED_ACTION_RUNTIME_GUARD_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','        self._assert_planned_action_contract(specs)','        True  # removed planned-action runtime contract guard')),
 ('RESET_PREVIEW_PRODUCER_SELECTION_DRIFT',lambda d:repl(d/'models/demo_standard_owner_reset.py','"planned_action":"owner_cancel_then_unlink" if rec.state != "cancel" else "exact_unlink"','"planned_action":"owner_cancel_then_delete" if rec.state != "cancel" else "exact_unlink"')),
]
start = int(os.environ.get('FLEETONE_NEGATIVE_START', '0'))
end = int(os.environ.get('FLEETONE_NEGATIVE_END', str(len(cases))))
selected = cases[start:end]
print('FLEETONE_DEMO_NEGATIVE_GUARDRAIL_VALIDATION')
print(f'NEGATIVE_SLICE: {start}:{end} of {len(cases)}')
for n,m in selected: run(n,m)
print('NEGATIVE_FAILURE_CLASSES_SLICE:',len(selected))
print('NEGATIVE_GUARDRAIL_VALIDATION: PASS')







