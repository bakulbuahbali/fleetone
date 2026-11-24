#!/usr/bin/env python3
from pathlib import Path
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
VALID='scripts/validate_model_by_model.py'

def repl(path,a,b):
    s=path.read_text(encoding='utf-8')
    if a not in s: raise RuntimeError('anchor missing: '+a)
    path.write_text(s.replace(a,b,1),encoding='utf-8')

def run(name, mutate):
    with tempfile.TemporaryDirectory(prefix='fo_mbm_neg_') as td:
        d=Path(td)/'fleetone_demo'
        shutil.copytree(ROOT,d,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.pyo'))
        mutate(d)
        p=subprocess.run([sys.executable,str(d/VALID)],cwd=d,text=True,capture_output=True)
        if p.returncode==0:
            return name, False, 'not rejected'
        line=(p.stderr or p.stdout).strip().splitlines()[-1]
        return name, True, line

cases=[
 ('JOURNEY_STATE_LOSS',lambda d:repl(d/'models/demo_journey.py','("blocked", "BLOCKED"),','')),
 ('LEGACY_CLASSIFICATION_LOSS',lambda d:repl(d/'models/demo_journey.py','("adopt", "ADOPT"),','')),
 ('QUICK_JOURNEY_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','key="quick.purchase"','key="quick.purchase.removed"')),
 ('QUICK_54_CARDINALITY_DRIFT',lambda d:repl(d/'models/demo_journey_engine.py','expected=23,','expected=22,')),
 ('SHARED_ENGINE_GENERATE_BYPASS',lambda d:repl(d/'models/demo_dataset_journeys.py','return self.action_generate_full()','return super().action_generate()')),
 ('EXECUTE_NEXT_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','def execute_next(self, dataset):','def removed_execute_next(self, dataset):')),
 ('ENTERPRISE_PRODUCER_WIRING_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','handler="enterprise_domain:%s" % short','handler="pending"')),
 ('COMPONENT_OWNER_LIFECYCLE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','technical_component._action_install_component(','technical_component._removed_install_component(')),
 ('COMPONENT_PM_INTERVAL_CONTRACT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"pm_interval_km": 20000','"pm_interval_km": 0')),
 ('COMPONENT_EVENT_SEQUENCE_CLOSURE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','code="fleetone.component.event"','code="fleetone.component.event.removed"')),
 ('RETAINED_INFRASTRUCTURE_DELETE_STRATEGY_DRIFT',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','delete_strategy="IMMUTABLE_RETAINED"','delete_strategy="RETAINED_INFRASTRUCTURE"')),
 ('COMPONENT_SEQUENCE_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','self._ensure_component_owner_sequences(dataset)','self._removed_component_owner_sequences(dataset)')),
 ('CUSTOM_OWNER_SEQUENCE_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','runner._ensure_domain_owner_sequences(dataset, domain)','runner._removed_domain_owner_sequences(dataset, domain)')),
 ('ODOO19_FORCE_COMPANY_REGRESSION',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','allowed_company_ids=allowed_company_ids','allowed_company_ids=allowed_company_ids, force_company=company.id')),
 ('OWNER_ALLOWED_COMPANY_CONTROL_SCOPE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','allowed_company_ids=allowed_company_ids','allowed_company_ids=[company.id]')),
 ('EXECUTE_NEXT_10_SHARED_ENGINE_BYPASS',lambda d:repl(d/'models/demo_journey_engine.py','self.execute_key(dataset, journey_key)','self._execute_handler(dataset, journey_key)')),
 ('EXECUTE_NEXT_10_FAIL_CLOSED_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','items.append(self._batch_journey_snapshot(row))\n                if row.state != "pass":','items.append(self._batch_journey_snapshot(row))\n                if False and row.state != "pass":')),
 ('COMPONENT_OWNER_EXPLICIT_COMPANY_CONTEXT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','technical_component = component.sudo().with_company(company).with_context(','technical_component = component.sudo().with_context(')),
 ('COMPONENT_EVENT_DETERMINISTIC_IDENTITY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','_fleetone_demo_component_event_identity=True','_fleetone_demo_component_event_identity=False')),
 ('MOBILE_OWNER_SEQUENCE_FAMILY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','DEMO/MOBDEV/%(year)s/','DEMO/MOBDEV-REMOVED/%(year)s/')),
 ('CUSTOM_DOMAIN_DISPATCH_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"license_cert": runner._ensure_license_cert_evidence','"license_cert_removed": runner._ensure_license_cert_evidence')),
 ('L8_REPORTING_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','("l8_stakeholder", "L8 Stakeholder / External"),','')),
 ('QUICK_GROUP_DISPATCH_LOSS',lambda d:repl(d/'models/demo_quick_transaction_phase25e4.py','def generate_quick_group(self, dataset, clock, group_key, prerequisites):','def removed_generate_quick_group(self, dataset, clock, group_key, prerequisites):')),
 ('ENTERPRISE_STAGE_DISPATCH_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','def generate_enterprise_stage(self, dataset, clock, stage):','def removed_generate_enterprise_stage(self, dataset, clock, stage):')),
 ('CONTROL_CENTER_RECONCILE_LOSS',lambda d:repl(d/'views/demo_dataset_views.xml','name="action_reconcile_existing_dataset"','name="action_removed_reconcile"')),
 ('JOURNEY_SECURITY_RULE_LOSS',lambda d:repl(d/'security/fleetone_demo_rules.xml','model_fleetone_demo_journey','model_fleetone_demo_record')),
 ('JOURNEY_ENGINE_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone.demo.journey.engine":("ensure_catalog","reconcile","execute_current","execute_next","execute_next_batch","generate_full","execute_key","_refresh_progress_chain")','"fleetone.demo.journey.engine":("ensure_catalog",)')),
 ('JOURNEY_DATASET_SCOPE_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','def _dataset_scope_pair(self, dataset):','def removed_dataset_scope_pair(self, dataset):')),
 ('JOURNEY_SCOPE_SUDO_BYPASS',lambda d:repl(d/'models/demo_journey_engine.py','self.env["fleetone.demo.company.scope"].activate_for_dataset(dataset)','self.env["fleetone.demo.company.scope"].sudo().activate_for_dataset(dataset)')),
 ('POST_PASS_PROGRESS_PROPAGATION_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','after_sequence=row.sequence,','after_sequence=0,')),
 ('CREATED_METRIC_ORDERING_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','"created_count": created,','"created_count": 0,')),
 ('JOURNEY_LOG_SELECTION_LOSS',lambda d:repl(d/'models/demo_generation_log.py','("journey","Journey"),','')),
 ('JOURNEY_LOG_NORMALIZATION_LOSS',lambda d:repl(d/'models/demo_operation_runtime_phase25.py','return "journey", "JOURNEY/%s" % journey_key','return operation_type, "DOMAIN_PAYLOAD"')),
 ('ENTERPRISE_BASELINE_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','def enterprise_baseline_source_issues(self):','def removed_enterprise_baseline_source_issues(self):')),
 ('ENTERPRISE_COMPUTED_PARTNER_WRITE_REINTRODUCED',lambda d:repl(d/'models/demo_enterprise_profile.py','"company_id": company.id, "country_id": refs["country"].id,','"company_id": company.id, "country_id": refs["country"].id, "fleetone_is_fleet_partner": True,')),
 ('ENTERPRISE_COMPANY_SAFE_EMAIL_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','company = self.env["fleetone.demo.safety"].create_demo_company({\n            "name": "PT Nusantara Logistics Demo",\n            "email": "office@example.invalid",','company = self.env["fleetone.demo.safety"].create_demo_company({\n            "name": "PT Nusantara Logistics Demo",\n            "email": "office@nusantara-logistics.example.invalid",')),
 ('FOUNDATION_COMPANY_SAFE_EMAIL_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','office@example.invalid','office@nusantara-logistics.example.invalid')),
 ('ENTERPRISE_FOUNDATION_CONTEXT_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','def _foundation_context(self, dataset):','def removed_foundation_context(self, dataset):')),
 ('ENTERPRISE_FOUNDATION_SAME_RPC_SCOPE_REFRESH_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','dataset.invalidate_recordset(["foundation_id", "demo_company_id"])','dataset.flush_recordset(["foundation_id", "demo_company_id"])')),
 ('ENTERPRISE_FOUNDATION_OVERLAP_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','FND-HERO-A','FND-HERO-A-REMOVED')),
 ('ENTERPRISE_UNPROVEN_COMPANY_GUARD_LOSS',lambda d:repl(d/'models/demo_enterprise_profile.py','Automatic name-based adoption is refused','Automatic adoption allowed')),
 ('LEGACY_FOUNDATION_COMPANY_RECONCILIATION_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','def reconcile_legacy_company_contract(self, foundation):','def removed_reconcile_legacy_company_contract(self, foundation):')),
 ('LEGACY_FOUNDATION_COMPANY_EXACT_GUARD_LOSS',lambda d:repl(d/'models/demo_foundation_service.py','if current_email != self.LEGACY_COMPANY_EMAIL:','if False:')),
 ('JOURNEY_TRACEBACK_LOGGING_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','_logger.exception(','_logger.error(')),
 ('ENTERPRISE_RESERVED_REGISTER_DEF_REINTRODUCED',lambda d:repl(d/'models/demo_enterprise_profile.py','def _register_demo_record(self,','def _register(self,')),
 ('ENTERPRISE_RESERVED_REGISTER_CALL_REINTRODUCED',lambda d:repl(d/'models/demo_enterprise_profile.py','self._register_demo_record(','self._register(')),
 ('RECONCILED_METRIC_PROPAGATION_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','"reconciled": int(result.get("reconciled", 0)),','"reconciled": 0,')),
 ('RECONCILED_ADOPT_SEPARATION_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','metrics["existing"] - row.created_count - row.reconciled_count','metrics["existing"] - row.created_count')),
 ('JOURNEY_SUCCESS_FINAL_STATE_STALE_FAILED',lambda d:repl(d/'models/demo_journey_engine.py','                    "generated",\n                )','                    dataset.state,\n                )')),
 ('STALE_CONTROLLER_FAILURE_REPAIR_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','def _repair_stale_failed_controller_state(self, dataset, rows):','def removed_repair_stale_failed_controller_state(self, dataset, rows):')),
 ('ENTERPRISE_RESET_PROBE_MODEL_LOSS',lambda d:repl(d/'models/demo_standard_owner_reset.py','if model_name == "fleet.vehicle.model": return self.env["fleet.vehicle.model"].browse(rid)','if model_name == "fleet.vehicle.model.removed": return self.env["fleet.vehicle.model"].browse(rid)')),
 ('RESET_UNSUPPORTED_MUTATION_BLOCK_LOSS',lambda d:repl(d/'models/demo_standard_owner_reset.py','if adapter.get("adapter_key") == "reset_unsupported":','if adapter.get("adapter_key") == "removed_reset_unsupported":')),
 ('ENTERPRISE_QUICK_CONTEXT_DATASET_BOOTSTRAP_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','foundation = foundation_service.bootstrap_for_dataset(dataset, clock)','foundation = foundation_service.bootstrap_for_quick(dataset, clock)')),
 ('ENTERPRISE_SUPPORT_MASTER_CONTRACT_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','master_service.ensure_enterprise_support_master_supplement(','master_service.resolve_quick_master_supplement(')),
 ('ENTERPRISE_SHARED_GROUP_SLICE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','slice_created, slice_reconciled = self._run_quick_domain_slice(dataset, domain)','created += self._run_quick_group(dataset, group)')),
 ('ENTERPRISE_SUPPLIES_SLICE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"ENTERPRISE/SUPPLIES/01"','"ENTERPRISE/SUPPLIES-REMOVED/01"')),
 ('ENTERPRISE_SLICE_RECONCILE_METHOD_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _reconcile_existing_quick_slice_record(','def _removed_reconcile_existing_quick_slice_record(')),
 ('ENTERPRISE_SLICE_RECONCILE_PROVENANCE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _prove_quick_slice_reconcile_ownership(','def _removed_prove_quick_slice_reconcile_ownership(')),
 ('ENTERPRISE_SUPPLIES_RECONCILE_FIELD_POLICY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"supplies": ("transaction_date", "recipient_id", "source_location_id", "consumption_location_id")','"supplies": ()')),
 ('ENTERPRISE_SLICE_SUDO_MUTATION_REINTRODUCED',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','owner_record.write(write_vals)','owner_record.sudo().write(write_vals)')),
 ('ENTERPRISE_OWNER_LIFECYCLE_RECONCILE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _prepare_quick_slice_reconcile_state(','def _removed_prepare_quick_slice_reconcile_state(')),
 ('ENTERPRISE_SLICE_DETERMINISTIC_RESOLVER_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _find_existing_quick_slice_record(','def _removed_find_existing_quick_slice_record(')),
 ('ENTERPRISE_FOREIGN_QUICK_VALIDATOR_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _validate_foreign_quick_owner_candidate(','def _removed_validate_foreign_quick_owner_candidate(')),
 ('ENTERPRISE_FOREIGN_QUICK_SOURCE_PAYLOAD_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','source_engine._quick_context(owner_dataset)','source_engine._quick_context(dataset)')),
 ('ENTERPRISE_FOREIGN_QUICK_PROFILE_GUARD_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','if owner_dataset.profile != "quick":','if False:')),
 ('ENTERPRISE_ONE_TO_ONE_GROUP_SPEC_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','QUICK_GROUP_REUSE_SPECS = {','QUICK_GROUP_REUSE_SPECS_REMOVED = {')),
 ('ENTERPRISE_ONE_TO_ONE_GROUP_ADOPTION_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _adopt_complete_foreign_quick_group(','def _removed_adopt_complete_foreign_quick_group(')),
 ('ENTERPRISE_ONE_TO_ONE_COLLISION_GUARD_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _assert_no_unregistered_quick_group_collision(','def _removed_assert_no_unregistered_quick_group_collision(')),
 ('ENTERPRISE_ONE_TO_ONE_ALIAS_OWNER_COUNT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _quick_group_alias_owner_count(','def _removed_quick_group_alias_owner_count(')),
 ('ENTERPRISE_ONE_TO_ONE_HEURISTIC_FALLTHROUGH',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','return group_alias_count if group_alias_count is not None else 0','return group_alias_count if group_alias_count is not None else None')),
 ('ENTERPRISE_TIRE_BASELINE_STATE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"tire": "inventory",','"tire": "mounted",')),
 ('ENTERPRISE_REPAIR_WORKSHOP_LOCATION_RESOLVER_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _enterprise_workshop_location(','def _removed_enterprise_workshop_location(')),
 ('ENTERPRISE_REPAIR_EXPLICIT_LOCATION_BINDING_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"repair_type": "inside",\n            "location_id": location.id,','"repair_type": "inside",\n            "location_id": False,')),
 ('ENTERPRISE_WORKSHOP_DETERMINISTIC_REPAIR_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','repair = self._ensure_repair_evidence(dataset)','repair = self._find_repair_evidence(dataset)')),
 ('ENTERPRISE_MAINTENANCE_HISTORY_BOUNDED_SYNC_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','sync_from_repair_orders(repair)','sync_from_repair_orders(self.env["fleetone.repair.order"].search([]))')),
 ('ENTERPRISE_MAINTENANCE_FAMILY_EXACT_OWNER_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','if short in {"repair", "workshop", "maintenance_history"}:','if short in {"repair"}:')),
 ('CROSS_DATASET_REFERENCE_RESET_GUARD_LOSS',lambda d:repl(d/'models/demo_reset_preview_terminal_phase25.py','Owned target is referenced by another active Demo Dataset','Reference ignored during reset')),
 ('ENTERPRISE_RECALL_PM_CODE_MODEL_DRIFT',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','            "fleetone.pm.repair.code",','            "fleetone.repair.code",')),
 ('ENTERPRISE_RECALL_GLOBAL_CODE_FALLBACK',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','vehicle = self._hero_vehicle(dataset, "E")\n        repair_code = self._recall_repair_code(dataset)\n        Recall =','vehicle = self._hero_vehicle(dataset, "E")\n        repair_code = self.env["fleetone.pm.repair.code"].search([], limit=1)\n        Recall =')),
 ('ENTERPRISE_RECALL_SUBJECT_ONLY_OWNER_EVIDENCE',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','if short == "recall":','if False and short == "recall":')),
 ('ENTERPRISE_RECALL_WORKFLOW_GUARD_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','if existing.state not in ("draft", "ready"):','if False:')),
 ('ENTERPRISE_RECALL_PM_CODE_IDENTITY_GUARD_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','repair_code.code != "DEMO-PM-CHECK"','False')),
 ('ENTERPRISE_ALERT_RULE_RESOLVER_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _find_alert_rule(self, dataset):','def _removed_find_alert_rule(self, dataset):')),
 ('ENTERPRISE_ALERT_EVENT_RESOLVER_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','def _find_alert_event(self, dataset, contract=False, rule=False):','def _removed_find_alert_event(self, dataset, contract=False, rule=False):')),
 ('ENTERPRISE_ALERT_SINGLE_SOURCE_OWNER_API_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','event = rule._evaluate_single_source(','event = rule.action_run_now(')),
 ('ENTERPRISE_ALERT_EXACT_OWNER_COUNT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','if short == "alerts":','if False and short == "alerts":')),
 ('SOURCE_COMPAT_ALERT_OWNER_METHOD_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone.alert.rule":("_evaluate_single_source","_evaluate_record")','"fleetone.alert.rule":("action_run_now",)')),
 ('JOURNEYS_PROGRESS_ACTION_LOSS',lambda d:repl(d/'models/demo_dataset_journeys.py','def action_open_journeys_progress(self):','def removed_action_open_journeys_progress(self):')),
 ('JOURNEYS_PROGRESS_BUTTON_LOSS',lambda d:repl(d/'views/demo_dataset_views.xml','name="action_open_journeys_progress"','name="action_open_journeys"')),
 ('REPORTING_MINIMUM_VERSION_GATE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone_reporting":"19.0.2.0.3"','"fleetone_reporting":"19.0.2.0.0"')),
 ('REPORTING_LIVE_DATE_SORT_API_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"_assert_order_sql_safe","_sort_live_date_records"','"_assert_order_sql_safe","_sort_live_date_records_removed"')),
 ('REPORTING_SQL_SAFETY_METHOD_GATE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"_assert_domain_sql_safe","_assert_order_sql_safe"','"_assert_domain_sql_safe_removed","_assert_order_sql_safe_removed"')),
 ('REPORTING_KPI_LIVE_METHOD_GATE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"_assert_kpi_domain_sql_safe","_count_live"','"_assert_kpi_domain_sql_safe_removed","_count_live_removed"')),
 ('AI_PREDICTIVE_MINIMUM_VERSION_GATE_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone_ai_predictive":"19.0.2.0.3"','"fleetone_ai_predictive":"19.0.2.0.2"')),
 ('AI_FEATURE_OWNER_METHOD_PREFLIGHT_LOSS',lambda d:repl(d/'models/demo_compatibility_service.py','"fleetone.ai.service":("build_feature_snapshot","score_vehicle","_feature_assert_searchable_domain","_feature_count_searchable","_feature_count_live")','"fleetone.ai.service":("build_feature_snapshot","score_vehicle")')),
 ('FINAL_VALIDATION_RETRY_CONTEXT_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','self.with_context(_fleetone_demo_final_post_execution=True)','self.with_context(_fleetone_demo_final_post_execution=False)')),
 ('FINAL_L1_L8_REVALIDATION_LOSS',lambda d:repl(d/'models/demo_validation_service.py','def _check_journey_and_reporting_readiness(self, dataset, token):','def removed_check_journey_and_reporting_readiness(self, dataset, token):')),
 ('REPORTING_GATE_CONTRACT_FAMILY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','REPORTING_GATE_CONTRACTS = {','REPORTING_GATE_CONTRACTS_REMOVED = {')),
 ('REPORTING_L5_CROSS_DOMAIN_DENSITY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"unit_overview", "driver_overview", "inventory", "tire",','"cost_analytics",')),
 ('REPORTING_L7_COMPLIANCE_CROSS_DOMAIN_DENSITY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"compliance", "vehicle_license", "driver_credential", "documents",','"compliance",')),
 ('REPORTING_L7_GOVERNANCE_SUMMARY_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"insurance_policy", "contract", "violation", "alerts",\n                "unit_overview", "driver_overview",','"insurance_policy", "contract", "violation", "alerts",\n                "unit_overview_removed", "driver_overview_removed",')),
 ('REPORTING_L7_POSITIVE_EVIDENCE_GATE_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','"min_exceptions": 1, "min_non_exceptions": 1','"min_exceptions": 1')),
 ('REPORTING_NON_EXCEPTION_METRIC_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','non_exception_lines = max(total_lines - exception_lines, 0)','non_exception_lines = 0')),
 ('REPORTING_GENERIC_ANY_RUN_REINTRODUCED',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','runs = self._reporting_gate_runs(dataset, gate)','runs = self._reporting_gate_runs(dataset, gate); Run.search_count(domain)')),
 ('FINAL_PREDECESSOR_RECONSTRUCTION_LOSS',lambda d:repl(d/'models/demo_validation_service.py','engine._refresh_progress_chain(dataset, rows=predecessors)','predecessors = predecessors')),
 ('FINAL_HERO_EXACT_KEYS_LOSS',lambda d:repl(d/'models/demo_validation_service.py','expected_hero_keys = tuple("HERO-%s" % letter for letter in "ABCDEF")','expected_hero_keys = ("HERO-A",)')),
 ('FINAL_SAFETY_OWNER_FIELD_LOSS',lambda d:repl(d/'models/demo_validation_service.py','safety.assert_safe_email(email)','safety.assert_safe_email(row.display_label)')),
 ('FINAL_BLOCKER_PAYLOAD_LOSS',lambda d:repl(d/'models/demo_validation_service.py','"blocking_detail": blocking_detail or False','"blocking_detail": False')),
 ('EXECUTE_NEXT_DIRECT_REASON_LOSS',lambda d:repl(d/'models/demo_journey_engine.py','(" Reason: %s" % reason) if reason else ""','""')),
 ('DASHBOARD_SUFFICIENCY_TILE_CONTRACT_LOSS',lambda d:repl(d/'models/demo_enterprise_journey_producer.py','DEMO_DASHBOARD_TILE_CONTRACTS = (','DEMO_DASHBOARD_TILE_CONTRACTS_REMOVED = (')),
]
start = int(os.environ.get("FLEETONE_MBM_NEGATIVE_START", "0"))
end = int(os.environ.get("FLEETONE_MBM_NEGATIVE_END", str(len(cases))))
selected = cases[start:end]
print('FLEETONE_DEMO_MODEL_BY_MODEL_NEGATIVE_GUARDRAIL')
print(f'NEGATIVE_SLICE: {start}:{end} of {len(cases)}')
workers = min(int(os.environ.get("FLEETONE_MBM_NEGATIVE_WORKERS", "6")), max(1, len(selected)))
with ThreadPoolExecutor(max_workers=workers) as pool:
    results = list(pool.map(lambda item: run(*item), selected))
failed = []
for name, ok, line in results:
    if ok:
        print(f'{name}: PASS — {line}')
    else:
        print(f'FAIL: {name} {line}')
        failed.append(name)
if failed:
    raise SystemExit('negative mutations not rejected: ' + ', '.join(failed))
print('NEGATIVE_FAILURE_CLASSES_SLICE:',len(selected))
print('MODEL_BY_MODEL_NEGATIVE_GUARDRAIL: PASS')
