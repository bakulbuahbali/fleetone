#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
import ast, csv, re, sys, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
VERSION = "19.0.3.0.44"
CATALOG_VERSION = "2026.09.21.MBM3"
REQUIRED_STATES = {"waiting","ready","running","pass","partial","blocked","failed"}
REQUIRED_CLASSIFICATIONS = {"not_checked","adopt","reconcile","rebuild","block","missing","created"}
REQUIRED_ACTIONS = {
    "action_run_source_preflight","action_reconcile_existing_dataset",
    "action_open_journeys_progress","action_execute_current","action_execute_next","action_execute_next_10",
    "action_download_last_batch_diagnostic","action_generate_full",
    "action_validate_dataset","action_open_reset_preview","action_open_reset","action_open_rebuild",
}
REPORTING_KEYS = {
    "l1_operational","l2_exception","l3_management","l4_kpi",
    "l5_analytical","l6_executive","l7_compliance","l8_stakeholder",
}

class Fail(Exception): pass

def req(cond, msg):
    if not cond: raise Fail(msg)

def manifest():
    tree=ast.parse((ROOT/'__manifest__.py').read_text(encoding='utf-8-sig'))
    return ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Dict)))

def assigned_literal(path, name):
    tree=ast.parse(path.read_text(encoding='utf-8-sig'))
    for node in ast.walk(tree):
        if isinstance(node,(ast.Assign,ast.AnnAssign)):
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t,ast.Name) and t.id==name:
                    try:return ast.literal_eval(node.value)
                    except Exception:return None
    return None

def class_assignment(path, class_name, name):
    tree=ast.parse(path.read_text(encoding='utf-8-sig'))
    for cls in tree.body:
        if isinstance(cls,ast.ClassDef) and cls.name==class_name:
            for node in cls.body:
                if isinstance(node,ast.Assign):
                    for t in node.targets:
                        if isinstance(t,ast.Name) and t.id==name:
                            return node.value
    return None

def dict_call_specs(tuple_node):
    out=[]
    req(isinstance(tuple_node,(ast.Tuple,ast.List)), 'Journey catalog must be an explicit tuple/list')
    for item in tuple_node.elts:
        req(isinstance(item,ast.Call) and isinstance(item.func,ast.Name) and item.func.id=='dict', 'Journey catalog rows must use explicit dict(...) metadata')
        row={}
        for kw in item.keywords:
            try: row[kw.arg]=ast.literal_eval(kw.value)
            except Exception: row[kw.arg]=None
        out.append(row)
    return out

def main():
    man=manifest()
    req(man.get('version')==VERSION, 'Manifest version mismatch')
    req('views/demo_journey_views.xml' in man.get('data',[]), 'Journey Registry views missing from manifest')
    req('fleetone_maintenance_recall' not in man.get('depends',[]), 'Supplemental maintenance recall must remain optional')
    official=[x for x in man.get('depends',[]) if str(x).startswith('fleetone_') and x not in {'fleetone_demo'}]
    req(len([x for x in official if x!='fleetone_maintenance_recall'])>=40, 'Official FleetOne dependency coverage lost')

    init=(ROOT/'models/__init__.py').read_text(encoding='utf-8-sig')
    for mod in ('demo_journey','demo_journey_engine','demo_dataset_journeys'):
        req(f'from . import {mod}' in init, f'Model-by-Model module not imported: {mod}')
    req(init.index('from . import demo_dataset_journeys') > init.index('from . import demo_dataset'), 'Journey dataset override must load after base Dataset model')

    journey=(ROOT/'models/demo_journey.py').read_text(encoding='utf-8-sig')
    states=assigned_literal(ROOT/'models/demo_journey.py','JOURNEY_STATES')
    classes=assigned_literal(ROOT/'models/demo_journey.py','JOURNEY_CLASSIFICATIONS')
    req(states and REQUIRED_STATES=={x[0] for x in states}, 'Journey state machine drift')
    req(classes and REQUIRED_CLASSIFICATIONS=={x[0] for x in classes}, 'Legacy classification vocabulary drift')
    for fld in ('sequence','journey_key','journey_name','owner_addon','primary_model','dependent_models','prerequisite_keys','master_prompt_refs','requirement_summary','business_key_contract','company_scope_policy','generation_callable','validation_callable','reconciliation_callable','reset_ownership','workflow_policy','idempotency_policy','expected_count','existing_count','adopted_count','created_count','reconciled_count','invalid_count','missing_count','duplicate_count','last_execution_at','last_validation_at','last_exception_class','last_exception_message','last_error_traceback'):
        req(f'{fld} =' in journey or f'{fld}=' in journey, f'Journey evidence field missing: {fld}')
    req('models.Constraint(' in journey and 'UNIQUE(dataset_id, journey_key)' in journey, 'Journey identity uniqueness contract missing')

    ep=ROOT/'models/demo_journey_engine.py'
    engine=ep.read_text(encoding='utf-8-sig')
    req(f'CATALOG_VERSION = "{CATALOG_VERSION}"' in engine, 'Journey catalog version drift')
    quick=dict_call_specs(class_assignment(ep,'FleetOneDemoJourneyEngine','QUICK_CATALOG'))
    req(len(quick)==15, f'Quick journey count drift: {len(quick)} != 15')
    req([r['sequence'] for r in quick]==list(range(10,151,10)), 'Quick journey ordering drift')
    req(quick[0]['key']=='source.compatibility' and quick[-1]['key']=='final.validation', 'Quick graph endpoints drift')
    by={r['key']:r for r in quick}
    req(by['quick.foundation']['expected']==20, 'Quick Foundation 20-reference contract drift')
    req(by['quick.master.supplement']['expected']==23, 'Quick supporting-master cardinality drift')
    tx_keys=['quick.inventory.master','quick.fuel_fluid','quick.inventory_movement','quick.purchase','quick.tire','quick.pm','quick.workshop','quick.tickler','quick.tools','quick.assignment','quick.trip']
    req(sum(by[k]['expected'] for k in tx_keys)==31, 'Quick transaction/side-effect journey cardinality drift')
    req(by['quick.master.supplement']['expected'] + sum(by[k]['expected'] for k in tx_keys)==54, 'Quick exact owned/side-effect 54 contract drift')
    for i,row in enumerate(quick):
        for key in ('key','name','owner','primary','deps','expected','handler','validation','reconcile','reset','workflow','identity','prompt'):
            req(key in row and row[key] is not None, f'Quick Journey metadata missing: {row.get("key")}::{key}')
        if i:
            req(row['deps'], f'Quick Journey dependency missing: {row["key"]}')

    domain=assigned_literal(ep,'DOMAIN_CATALOG') or class_assignment(ep,'FleetOneDemoJourneyEngine','DOMAIN_CATALOG')
    if isinstance(domain,ast.AST): domain=ast.literal_eval(domain)
    report=assigned_literal(ep,'REPORTING_GATES') or class_assignment(ep,'FleetOneDemoJourneyEngine','REPORTING_GATES')
    if isinstance(report,ast.AST): report=ast.literal_eval(report)
    req(domain and len(domain)>=30, 'Enterprise downstream requirement registry is incomplete')
    req(report and {x[0] for x in report}==REPORTING_KEYS, 'L1-L8 reporting sufficiency registry drift')
    for token in ('implementation_state','handler="enterprise_domain:%s" % short','handler="reporting_gate:%s" % short','implemented=True'):
        req(token in engine, f'Implemented enterprise journey contract missing: {token}')
    req('handler="pending"' not in engine and 'implemented=False,' not in engine, 'Enterprise catalog must not contain pending bounded producers')
    producer=(ROOT/'models/demo_enterprise_journey_producer.py').read_text(encoding='utf-8-sig')
    compat=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
    req('"fleetone_reporting":"19.0.2.0.3"' in compat, 'Reporting minimum runtime version 19.0.2.0.3 missing')
    req('"_assert_domain_sql_safe","_assert_order_sql_safe","_sort_live_date_records"' in compat, 'Reporting SQL/order/live-date safety runtime method contract missing')
    req('"_assert_kpi_domain_sql_safe","_count_live"' in compat, 'Reporting KPI live-evaluation runtime method contract missing')
    req('"fleetone_ai_predictive":"19.0.2.0.3"' in compat, 'AI Predictive minimum runtime version 19.0.2.0.3 missing')
    req('"fleetone.ai.service":("build_feature_snapshot","score_vehicle","_feature_assert_searchable_domain","_feature_count_searchable","_feature_count_live")' in compat, 'AI feature-source owner API preflight missing')
    reset_preview=(ROOT/'models/demo_reset_preview_terminal_phase25.py').read_text(encoding='utf-8-sig')
    req('foreign_references = scoped.env["fleetone.demo.record"].sudo().search([' in reset_preview and
        '("ownership_type", "=", "reference_only")' in reset_preview and
        'Owned target is referenced by another active Demo Dataset' in reset_preview,
        'Reset Preview must block deletion of owner targets referenced by another active Demo Dataset')
    for token in ('QUICK_GROUP','execute_domain','metrics','execute_reporting_gate','reporting_metrics','action_sync_missing_from_vehicle_master','sync_from_repair_orders','action_refresh_now','score_vehicle'):
        req(token in producer, f'Enterprise bounded producer wiring missing: {token}')
    custom_producers = (
        '_ensure_component_owner_evidence', '_ensure_license_cert_evidence',
        '_ensure_vehicle_license_evidence', '_ensure_document_evidence',
        '_ensure_meter_evidence', '_ensure_repair_evidence', '_ensure_workshop_evidence',
        '_ensure_recall_evidence', '_ensure_payroll_evidence', '_ensure_violation_evidence',
        '_ensure_contract_evidence', '_ensure_insurance_evidence', '_ensure_compliance_evidence',
        '_ensure_alert_evidence', '_ensure_reporting_evidence', '_ensure_dashboard_evidence',
        '_ensure_integration_evidence', '_ensure_mobile_evidence', '_ensure_ai_evidence',
    )
    for method in custom_producers:
        req(f'def {method}(' in producer, f'Custom bounded owner producer missing: {method}')
    for dispatch in (
        '"component": runner._ensure_component_owner_evidence',
        '"license_cert": runner._ensure_license_cert_evidence',
        '"license": runner._ensure_vehicle_license_evidence',
        '"documents": runner._ensure_document_evidence',
        '"meter": runner._ensure_meter_evidence',
        '"repair": runner._ensure_repair_evidence',
        '"workshop": runner._ensure_workshop_evidence',
        '"recall": runner._ensure_recall_evidence',
        '"payroll_time": runner._ensure_payroll_evidence',
        '"violation": runner._ensure_violation_evidence',
        '"contract": runner._ensure_contract_evidence',
        '"insurance": runner._ensure_insurance_evidence',
        '"compliance": runner._ensure_compliance_evidence',
        '"alerts": runner._ensure_alert_evidence',
        '"reporting": runner._ensure_reporting_evidence',
        '"dashboard": runner._ensure_dashboard_evidence',
        '"integration": runner._ensure_integration_evidence',
        '"mobile": runner._ensure_mobile_evidence',
        '"ai_predictive": runner._ensure_ai_evidence',
    ):
        req(dispatch in producer, f'Custom bounded producer dispatch missing: {dispatch}')
    for token in ('DEMO-COMP-A-001','action_set_in_stock','_action_install_component','create_reading_from_source','_queue_outbound_record','_issue_for_device','_enqueue'):
        req(token in producer, f'Owner lifecycle/API contract missing from enterprise producer: {token}')

    # Runtime-proven Component Template contract closure. fleetone_component
    # rejects PM-enabled Kilometer templates unless pm_interval_km is strictly positive.
    # Keep this as a static hard gate so the same owner-constraint family cannot regress.
    producer_tree = ast.parse(producer)
    component_template_payloads = []
    for node in ast.walk(producer_tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute) or node.func.attr != 'create':
            continue
        if not node.args or not isinstance(node.args[0], ast.Dict):
            continue
        payload = {}
        for key_node, value_node in zip(node.args[0].keys, node.args[0].values):
            if not isinstance(key_node, ast.Constant) or not isinstance(key_node.value, str):
                continue
            try:
                payload[key_node.value] = ast.literal_eval(value_node)
            except Exception:
                payload[key_node.value] = None
        if payload.get('code') == 'DEMO-ENGINE-A':
            component_template_payloads.append(payload)
    req(len(component_template_payloads) == 1, 'Deterministic Component Template create payload missing/ambiguous')
    component_payload = component_template_payloads[0]
    req(component_payload.get('pm_enabled') is True, 'Deterministic Component Template must keep PM enabled')
    req(component_payload.get('pm_interval_type') == 'km', 'Deterministic Component Template PM interval type drift')
    req(isinstance(component_payload.get('pm_interval_km'), (int, float)) and component_payload['pm_interval_km'] > 0,
        'PM-enabled Kilometer Component Template requires pm_interval_km > 0')
    req(component_payload.get('pm_interval_hours', 0) >= 0 and component_payload.get('pm_interval_days', 0) >= 0,
        'Component Template PM interval values must be non-negative')

    # Runtime-proven Component lifecycle sequence closure.  Receive + install create
    # two immutable events; owner fallback ``New`` violates UNIQUE(company_id,name)
    # when the component-event sequence is absent from an older database.
    req('def _ensure_demo_company_sequence' in producer, 'Bounded owner-sequence reconciler missing')
    req('def _ensure_component_owner_sequences' in producer, 'Component sequence-family reconciler missing')
    req('runner._ensure_domain_owner_sequences(dataset, domain)' in producer and 'self._ensure_component_owner_sequences(dataset)' in producer, 'Component/custom owner producers must reconcile sequences before owner mutation')
    for token in (
        'code="fleetone.component.registry"', 'prefix="COM-DEMO-"',
        'code="fleetone.component.event"', 'prefix="CME-DEMO-"',
        'logical_key="SUPPORT/SEQ/COMPONENT-REGISTRY"',
        'logical_key="SUPPORT/SEQ/COMPONENT-EVENT"',
        'ownership_type="retained_immutable"',
        'model_key="support.ir.sequence"',
    ):
        req(token in producer, f'Component owner-sequence closure missing token: {token}')
    req('("company_id", "=", company.id)' in producer, 'Owner sequence reconciliation must be Demo-company scoped')
    req('if len(company_sequences) > 1:' in producer, 'Ambiguous company sequence configuration must fail closed')
    # Runtime-proven 19.0.3.0.17 defect family: Odoo 19 rejects/deprecates
    # ``force_company`` and Component lifecycle events can still fall back to
    # ``New``.  Company execution must use with_company(), while Demo lifecycle
    # events receive deterministic display identity through the owner create path.
    req('force_company=' not in producer and '"force_company"' not in producer, 'Odoo 19 custom owner producer must not use deprecated force_company context')
    req('_dataset_allowed_company_ids(dataset)' in producer, 'Owner sequence/producer scope must preserve Demo + control companies')
    req('runner = self.with_context(' in producer and ').with_company(company)' in producer, 'Custom owner execution must use a Demo-company runner')
    req('allowed_company_ids=allowed_company_ids' in producer, 'Custom owner runner must preserve Demo + control companies while Demo remains env.company')
    req('allowed_company_ids=[company.id]' not in producer, 'Custom owner runner must not drop the Dataset control company from Allowed Companies')
    req('"component": runner._ensure_component_owner_evidence' in producer, 'Component producer must be bound to Demo-company runner')
    req('technical_component = component.sudo().with_company(company).with_context(' in producer, 'Component lifecycle recordset must remain explicitly bound to Demo company after sudo')
    req('_fleetone_demo_component_event_identity=True' in producer, 'Component lifecycle must enable deterministic Demo event identity')
    demo_event_identity = (ROOT/'models/demo_component_event_identity.py').read_text(encoding='utf-8-sig')
    req('DEMO-CME-%s-%s' in demo_event_identity, 'Deterministic Component event display identity contract missing')
    req('_inherit = "fleetone.component.event"' in demo_event_identity, 'Component event identity must extend the owner event model')
    req('return super().create(prepared)' in demo_event_identity, 'Component event identity must continue through owner create semantics')
    req('force_company' not in demo_event_identity, 'Demo Component event identity must not use deprecated force_company')
    req('runner._ensure_domain_owner_sequences(dataset, domain)' in producer, 'Owner sequence preflight must execute on the same Demo-company runner')

    # 19.0.3.0.22 — Enterprise reuse of Quick transaction payloads must enter
    # through Dataset-aware Foundation bootstrap and must never replay a shared
    # Quick aggregate across already-PASS sibling Enterprise domains.
    master_source = (ROOT/'models/demo_master_generator_phase24b.py').read_text(encoding='utf-8-sig')
    req('foundation = foundation_service.bootstrap_for_dataset(dataset, clock)' in engine,
        'Enterprise/Quick shared context must use Dataset-aware Foundation bootstrap')
    req('ensure_enterprise_support_master_supplement(' in engine,
        'Enterprise shared transaction context must ensure/adopt its support-master contract')
    req('def ensure_enterprise_support_master_supplement(' in master_source and
        'def _adopt_complete_enterprise_support_master_set(' in master_source,
        'Enterprise support-master resolve/adopt/create contract missing')
    req('ownership_type="reference_only"' not in master_source or 'register_reference(' in master_source,
        'Enterprise support-master adoption must use reference-only registry semantics')
    req('if domain in {"fuel", "fluid", "transfer", "supplies", "tool_inventory", "tool"}:' in producer,
        'Enterprise split-domain dispatch for shared Quick aggregates missing')
    req('slice_created, slice_reconciled = self._run_quick_domain_slice(dataset, domain)' in producer and
        'reconciled += slice_reconciled' in producer,
        'Enterprise split-domain execution must avoid replaying whole Quick aggregates and must project reconciliation metrics')
    req('def _run_quick_domain_slice(self, dataset, domain):' in producer,
        'Enterprise shared-aggregate domain slicer missing')
    for token in (
        'ENTERPRISE/FUEL/TICKET/', 'ENTERPRISE/FLUID/TICKET/01',
        'ENTERPRISE/TRANSFER/01', 'ENTERPRISE/SUPPLIES/01',
        'ENTERPRISE/TOOL/INVENTORY/', 'ENTERPRISE/TOOL/ASSIGNMENT/01',
    ):
        req(token in producer, f'Enterprise deterministic split-domain evidence missing: {token}')
    req('def _find_existing_quick_slice_record(' in producer and
        'def _adopt_or_create_quick_slice_record(' in producer,
        'Enterprise split-domain execution must resolve/adopt deterministic legacy evidence before create')
    req('register_reference(' in producer and
        'QUICK_SLICE_REGISTRY_KEYS' in producer and
        'QUICK_SLICE_BUCKETS' in producer,
        'Enterprise split-domain adoption/reference evidence contract missing')
    req('"supplies": ("ENTERPRISE/SUPPLIES/01",),' in producer,
        'Supplies Enterprise alias registry mapping drift')
    req('def _validate_foreign_quick_owner_candidate(' in producer and
        'expected_legacy_key = logical_key.replace("ENTERPRISE/", "QUICK/", 1)' in producer and
        'owner_dataset.profile != "quick"' in producer and
        'source_engine._quick_context(owner_dataset)' in producer and
        'self._assert_payload_match(' in producer,
        'Enterprise split-domain migration must validate active foreign Quick ownership against the source Dataset deterministic payload before reference adoption')
    req('if foreign_owned:' in producer and
        'return candidate, 0' in producer and
        'actively owned by another Demo Dataset' not in producer,
        'Active foreign Quick ownership must use validated reference adoption rather than unconditional BLOCK')
    req('record = env[model_name].create(vals)' in producer,
        'Enterprise split-domain create path must remain available only after deterministic absence is proven')
    supplies_body = producer.split('elif domain == "supplies":',1)[1].split('elif domain == "tool_inventory":',1)[0]
    req('_adopt_or_create_quick_slice_record(' in supplies_body and
        'env["fleetone.supplies.tx"].create' not in supplies_body,
        'Supplies Enterprise Journey must adopt-or-create exact deterministic evidence; unconditional create is forbidden')
    req('def _reconcile_existing_quick_slice_record(' in producer and
        'def _prove_quick_slice_reconcile_ownership(' in producer and
        'QUICK_SLICE_RECONCILE_FIELDS' in producer,
        'Enterprise split-domain migration must support bounded owner-proven RECONCILE, not only ADOPT/CREATE')
    req('("ownership_type", "in", ("created_owned", "side_effect_owned"))' in producer,
        'Enterprise legacy mutation requires historical Demo ownership provenance')
    req('"supplies": ("transaction_date", "recipient_id", "source_location_id", "consumption_location_id")' in producer and
        'expected_state="draft"' in supplies_body,
        'Supplies migration must reconcile only owner-safe Draft business inputs')
    req('owner_record.write(write_vals)' in producer and '.sudo().write(write_vals)' not in producer,
        'Enterprise legacy reconciliation must not sudo-mutate owner records')
    req('def _prepare_quick_slice_reconcile_state(' in producer and 'record.action_reset_to_draft()' in producer and 'owner_record.action_validate()' in producer,
        'Fuel/Fluid legacy drift must traverse owner reset/validate lifecycle actions')
    req('return {"created": int(created), "reconciled": int(reconciled)}' in producer,
        'Enterprise split-domain RECONCILE count must reach Journey metrics')
    # 19.0.3.0.26 — remaining one-to-one Quick-group reuse must be legacy-aware
    # before any owner create, and exact group bindings must drive owner evidence.
    req('QUICK_GROUP_REUSE_SPECS = {' in producer and
        all(token in producer for token in ('"inventory": {','"purchase": {','"tire": {','"pm": {','"tickler": {','"assignment": {','"trip": {')),
        'Enterprise one-to-one Quick-group reuse specification is incomplete')
    req('def _quick_group_alias_owner_count(' in producer and
        'group_alias_count = self._quick_group_alias_owner_count(dataset, short)' in producer,
        'Enterprise one-to-one Quick-group exact alias owner evidence is missing')
    req('if group in self.QUICK_GROUP_REUSE_SPECS:' in producer and
        'return group_alias_count if group_alias_count is not None else 0' in producer,
        'One-to-one Quick-group domains must not fall through to broad owner heuristics before adoption')
    req('def _adopt_complete_foreign_quick_group(' in producer and
        'def _validate_foreign_quick_group_owner(' in producer and
        'source_engine._quick_context(source_dataset)' in producer and
        'registry.register_reference(' in producer,
        'Enterprise one-to-one Quick groups must validate/adopt one complete foreign Quick-owned group reference-only')
    req('def _assert_no_unregistered_quick_group_collision(' in producer and
        'owner create is refused' in producer,
        'Enterprise one-to-one Quick groups must block deterministic collisions before owner create')
    run_quick_group = producer.split('def _run_quick_group(self, dataset, group):',1)[1].split('def _run_quick_domain_slice',1)[0]
    req('if group in self.QUICK_GROUP_REUSE_SPECS:' in run_quick_group and
        '_adopt_complete_foreign_quick_group(scoped_dataset, group)' in run_quick_group and
        '_assert_no_unregistered_quick_group_collision(' in run_quick_group and
        'Tx.generate_quick_group(' in run_quick_group,
        'Enterprise one-to-one Quick-group execution must adopt/collision-check before Quick owner create')
    req('"tire": "inventory"' in producer and
        'QUICK/TIRE/{i:02d}' in producer and
        'quick_tire' not in run_quick_group.lower(),
        'Tire family must be handled by generic complete-group legacy adoption, not a one-off create bypass')
    # 19.0.3.0.26 — maintenance owner-contract family closure.
    req('def _enterprise_workshop_location(' in producer and '"LOC-NLD-WS"' in producer and
        'location.location_type != "workshop"' in producer and 'not location.is_workshop' in producer,
        'Repair/Workshop canonical Workshop Location resolver is missing')
    repair_body = producer.split('def _ensure_repair_evidence(self, dataset):',1)[1].split('def _ensure_workshop_evidence',1)[0]
    req('_enterprise_workshop_location(dataset)' in repair_body and '"repair_type": "inside",\n            "location_id": location.id,' in repair_body and
        '_find_repair_evidence(dataset)' in repair_body and 'existing.state != "draft"' in repair_body,
        'Repair producer must explicitly bind NLD-WS and only reconcile owner-safe Draft location drift')
    workshop_body = producer.split('def _ensure_workshop_evidence(self, dataset):',1)[1].split('def _ensure_recall_evidence',1)[0]
    req('repair = self._ensure_repair_evidence(dataset)' in workshop_body and 'order="id desc"' not in workshop_body and
        'site.location_id != location' in workshop_body,
        'Workshop must consume the same deterministic Repair aggregate and Workshop Location')
    req('if short in {"repair", "workshop", "maintenance_history"}:' in producer,
        'Repair/Workshop/Maintenance History owner metrics must be deterministic aggregate-specific')
    mh_block = producer.split('if domain == "maintenance_history"',1)[1].split('return False',1)[0]
    req('runner._ensure_repair_evidence(dataset)' in mh_block and 'sync_from_repair_orders(repair)' in mh_block and
        '("company_id", "=", dataset.demo_company_id.id)' not in mh_block,
        'Maintenance History owner API must sync only DEMO-REPAIR-A001')
    # 19.0.3.0.26 — PM/Repair/Recall canonical work-code contract closure.
    req('fleetone.repair.code' not in producer,
        'Recall/maintenance producer must never reference the non-canonical fleetone.repair.code model')
    req('def _recall_repair_code(self, dataset):' in producer and
        '"QUICK/MASTER/PM-REPAIR-CODE"' in producer and
        '"fleetone.pm.repair.code"' in producer and
        'repair_code.code != "DEMO-PM-CHECK"' in producer,
        'Recall must resolve the canonical deterministic fleetone.pm.repair.code support master')
    recall_body = producer.split('def _ensure_recall_evidence(self, dataset):',1)[1].split('def _ensure_payroll_evidence',1)[0]
    req('repair_code = self._recall_repair_code(dataset)' in recall_body and
        'self.env["fleetone.pm.repair.code"].search([], limit=1)' not in recall_body and
        'existing.state not in ("draft", "ready")' in recall_body and
        '_recall_contract_drift(dataset, existing, repair_code=repair_code)' in recall_body,
        'Recall producer must reconcile only workflow-safe deterministic identity drift and forbid global repair-code fallback')
    req('def _find_recall_evidence(self, dataset):' in producer and
        'Multiple DEMO Recall E001 campaigns exist' in producer and
        'def _recall_contract_drift(self, dataset, campaign, repair_code=False):' in producer,
        'Recall deterministic identity/relationship validator is missing')
    req('if short == "recall":' in producer and
        'campaign = self._find_recall_evidence(dataset)' in producer and
        'return 0 if self._recall_contract_drift(' in producer,
        'Recall Journey owner evidence must validate exact relationships, not subject-only existence')
    # 19.0.3.0.26 — Alerts exact-source owner contract + observable progress closure.
    alert_body = producer.split('def _ensure_alert_evidence(self, dataset):',1)[1].split('def _ensure_reporting_evidence',1)[0]
    req('def _find_alert_contract(self, dataset):' in producer and
        '"contract_code", "=", "DEMO-CONTRACT-001"' in producer and
        'def _find_alert_rule(self, dataset):' in producer and
        '"code", "=", "DEMO-CONTRACT-EXPIRY"' in producer,
        'Alerts must resolve the deterministic Demo Contract and exact Demo Alert Rule')
    req('def _find_alert_event(self, dataset, contract=False, rule=False):' in producer and
        '("rule_id", "=", rule.id)' in producer and
        '("source_res_id", "=", contract.id)' in producer,
        'Alerts owner evidence must resolve the exact rule/source Event aggregate')
    req('rule._evaluate_single_source(' in alert_body and
        '"fleetone.contract", contract.id, notify=False' in alert_body and
        'action_run_now()' not in alert_body,
        'Alerts producer must use the bounded single-source owner adapter, never scan every Contract candidate')
    req('def _alert_event_contract_drift(' in producer and
        'expected_dedupe = "%s:fleetone.contract:%s" % (rule.id, contract.id)' in producer and
        'event.state not in ("open", "acknowledged")' in producer,
        'Alerts semantic owner validation must include dedupe/source/workflow evidence')
    req('if short == "alerts":' in producer and
        'event = self._find_alert_event(dataset, contract=contract, rule=rule)' in producer and
        'return 0 if self._alert_event_contract_drift(' in producer,
        'Alerts owner-count must reject unrelated Contract alerts')
    compat=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
    req('"fleetone.alert.rule","fleetone.alert.event"' in compat and
        '("fleetone.alert.event","rule_id"):"fleetone.alert.rule"' in compat and
        '"fleetone.alert.rule":("_evaluate_single_source","_evaluate_record")' in compat,
        'Source Compatibility must preflight Alerts rule/event owner API contract')

    dataset_journeys=(ROOT/'models/demo_dataset_journeys.py').read_text(encoding='utf-8-sig')
    dataset_view=(ROOT/'views/demo_dataset_views.xml').read_text(encoding='utf-8-sig')
    for token in (
        'journey_remaining_count','journey_waiting_count','journey_ready_count',
        'journey_partial_count','journey_progress_label','journey_progress_summary',
        'current_journey_position',
    ):
        req(token in dataset_journeys, f'Journeys Progress field missing: {token}')
    req('def action_open_journeys_progress(self):' in dataset_journeys and
        '"Journeys Progress — %(passed)s/%(total)s PASS · %(remaining)s Remaining"' in dataset_journeys and
        '"search_default_not_pass": 1' in dataset_journeys,
        'Journeys Progress action must expose PASS/total/remaining over the active catalog')
    req('name="action_open_journeys_progress"' in dataset_view and
        'string="Journeys Progress"' in dataset_view and
        'name="journey_progress_summary"' in dataset_view and
        'name="journey_remaining_count"' in dataset_view,
        'Control Center Journeys Progress smart button/summary is missing')
    transfer_body = producer.split('elif domain == "transfer":',1)[1].split('elif domain == "supplies":',1)[0]
    req('_adopt_or_create_quick_slice_record(' in transfer_body and
        'env["fleetone.inventory.transfer"].create' not in transfer_body,
        'Transfer Enterprise Journey must remain independent and adopt-or-create deterministically')
    req('def _ensure_domain_owner_sequences' in producer, 'Custom owner sequence-family reconciler missing')
    for token in (
        'fleetone.driver.certification', 'fleetone.vehicle.license', 'fleetone.repair.order',
        'fleetone.workshop.order', 'fleetone.recall.campaign', 'fleetone.payroll.period',
        'fleetone.payroll.time.line', 'fleetone.driver.violation', 'fleetone.compliance.task',
        'fleetone.alert.event', 'fleetone.alert.execution', 'fleetone.reporting.run',
        'fleetone.integration.event', 'fleetone.mobile.device', 'fleetone.mobile.session',
        'fleetone.mobile.sync', 'fleetone.ai.feature.snapshot', 'fleetone.ai.prediction',
        'DEMO/MOBDEV/%(year)s/', 'DEMO/MOBSES/%(year)s/', 'DEMO/MOBSYNC/%(year)s/',
    ):
        req(token in producer, f'Custom owner sequence family missing source-proven code/prefix: {token}')
    req('.sudo().with_company(company).score_vehicle' in producer, 'AI owner scoring must execute in Demo-company context')
    req('fleetone.payroll.time.line' in engine, 'Payroll owner model contract drift')
    req('fleetone.driver.violation' in engine, 'Violation owner model contract drift')
    # Runtime-proven Demo Registry enum closure.  Every literal ownership/delete
    # strategy passed by production source must belong to the actual Selection
    # vocabulary declared by fleetone.demo.record.  This prevents a helper from
    # inventing a semantic label that Odoo rejects at ORM conversion time.
    record_path = ROOT/'models/demo_record.py'
    record_tree = ast.parse(record_path.read_text(encoding='utf-8-sig'))
    declared_registry_values = {}
    for cls in record_tree.body:
        if not isinstance(cls, ast.ClassDef) or cls.name != 'FleetOneDemoRecord':
            continue
        for node in cls.body:
            if not isinstance(node, ast.Assign):
                continue
            target_names = [x.id for x in node.targets if isinstance(x, ast.Name)]
            if not target_names or not isinstance(node.value, ast.Call):
                continue
            call = node.value
            if not (isinstance(call.func, ast.Attribute) and call.func.attr == 'Selection' and call.args):
                continue
            try:
                selection = ast.literal_eval(call.args[0])
            except Exception:
                continue
            for target_name in target_names:
                if target_name in {'ownership_type', 'delete_strategy'}:
                    declared_registry_values[target_name] = {item[0] for item in selection}
    req(declared_registry_values.get('ownership_type'), 'Demo Registry ownership_type Selection contract unreadable')
    req(declared_registry_values.get('delete_strategy'), 'Demo Registry delete_strategy Selection contract unreadable')
    literal_registry_usages = {'ownership_type': [], 'delete_strategy': []}
    for model_file in sorted((ROOT/'models').glob('*.py')):
        tree = ast.parse(model_file.read_text(encoding='utf-8-sig'))
        for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
            for kw in call.keywords:
                if kw.arg not in literal_registry_usages or not isinstance(kw.value, ast.Constant) or not isinstance(kw.value.value, str):
                    continue
                literal_registry_usages[kw.arg].append((model_file.name, getattr(kw, 'lineno', 0), kw.value.value))
    for field_name, usages in literal_registry_usages.items():
        allowed = declared_registry_values[field_name]
        invalid = [(f, line, value) for f, line, value in usages if value not in allowed]
        req(not invalid, f'Demo Registry {field_name} literal outside Selection contract: {invalid}')
    req('ownership_type="retained_immutable", delete_strategy="IMMUTABLE_RETAINED"' in producer,
        'Created retained sequence infrastructure must use canonical IMMUTABLE_RETAINED strategy')

    registry=(ROOT/'models/demo_registry_rebind_phase25.py').read_text(encoding='utf-8-sig')
    req('("reference_only", "retained_immutable")' in registry, 'Retained immutable registry contract missing')
    foundation=(ROOT/'models/demo_foundation_service.py').read_text(encoding='utf-8-sig')
    req('def bootstrap_for_dataset(self, dataset, clock):' in foundation, 'Controlled Enterprise Foundation bootstrap missing')
    for method in ('ensure_catalog','reconcile','execute_selected','execute_key','execute_current','execute_next','execute_next_batch','generate_full','_refresh_progress_chain'):
        req(f'def {method}(' in engine, f'Shared Journey Engine method missing: {method}')
    req('def _dataset_scope_pair(self, dataset):' in engine, 'Journey Dataset company-scope helper missing')
    req('activate_for_dataset(dataset)' in engine, 'Journey Dataset company-scope activation missing')
    req('_fleetone_demo_journey_scope_dataset_id' in engine, 'Journey Dataset company-scope recursion marker missing')
    req('return scoped_service.reconcile(scoped_dataset)' in engine, 'Reconcile Existing Dataset must delegate into explicit Dataset company scope')
    req('return scoped_service.execute_key(scoped_dataset, journey_key)' in engine, 'Per-Journey execution must delegate into explicit Dataset company scope')
    req('def _scope_block(self, dataset, exc, journey_key=False):' in engine, 'Journey company-scope BLOCK evidence projection missing')
    req('Dataset company scope blocked Journey reconciliation' in engine, 'Journey company-scope diagnostic missing')
    req('.sudo(' not in engine, 'Journey Engine must not sudo-bypass Dataset company security')
    req('def execute_next_batch(self, dataset, limit=10):' in engine, 'Execute Next 10 bounded batch method missing')
    batch_body = engine.split('def execute_next_batch(self, dataset, limit=10):', 1)[1].split('def generate_full(self, dataset):', 1)[0]
    req('self.execute_key(dataset, journey_key)' in batch_body, 'Execute Next 10 must reuse execute_key shared execution engine')
    req('if row.state != "pass":' in batch_body and 'break' in batch_body, 'Execute Next 10 must stop fail-closed at first non-PASS journey')
    req('fleetone.demo.execute_next_batch.v1' in batch_body and 'last_error_traceback' in engine, 'Execute Next 10 JSON diagnostic/traceback contract missing')
    req('run_atomic_payload(' in engine and '"journey:%s" % journey_key' in engine, 'Journey atomic runtime contract missing')
    req('"journey:%s" % journey_key,\n                    payload,\n                    "generated",' in engine,
        'Successful Journey execution must project Dataset controller state to Generated')
    req('"journey:%s" % journey_key,\n                    payload,\n                    dataset.state,' not in engine,
        'Journey execution must not preserve stale Dataset.failed as its success final state')
    req('def _repair_stale_failed_controller_state(self, dataset, rows):' in engine and
        'active_failures = rows.filtered(lambda row: row.state in ("blocked", "failed"))' in engine and
        'failure_step.startswith("VALIDATE/")' in engine and
        'validation_blocking_gap_count' in engine and
        'failure_step.startswith("JOURNEY/")' in engine and
        '"state": "generated"' in engine and
        '"validation_status": "not_validated"' in engine,
        'Stale FAILED controller reconciliation repair contract missing')
    req('self._repair_stale_failed_controller_state(dataset, rows)' in engine,
        'Explicit Reconcile must repair stale controller FAILED state after Journey recovery')
    generation_log=(ROOT/'models/demo_generation_log.py').read_text(encoding='utf-8-sig')
    runtime=(ROOT/'models/demo_operation_runtime_phase25.py').read_text(encoding='utf-8-sig')
    req('("journey","Journey")' in generation_log, 'Generation Journal canonical Journey operation type missing')
    req('def _journal_contract(self, operation_type):' in runtime and 'operation_type.startswith("journey:")' in runtime,
        'Dynamic Journey operation identity normalization missing')
    req('return "journey", "JOURNEY/%s" % journey_key' in runtime,
        'Journey operation must journal canonical operation_type + journey-specific step')
    req('"operation_type": journal_operation_type' in runtime and '"step": journal_step' in runtime,
        'Generation Journal writes must use normalized Journey contract')
    req('"failure_step": journal_step' in runtime,
        'Journey failure evidence must retain the exact JOURNEY/<key> step')
    req('if row.state == "pass"' in engine and 'no duplicate was created' in engine, 'Journey idempotency short-circuit missing')
    req('if row.state == "partial"' in engine and 'fail-closed to BLOCKED' in engine, 'PARTIAL fail-closed reconciliation contract missing')
    req('def _refresh_progress_chain(self, dataset, rows=None, after_sequence=0):' in engine,
        'Post-execution dependency-state propagation helper missing')
    req('rows = self._refresh_progress_chain(dataset, rows=rows)' in engine,
        'Explicit Reconcile must reuse the shared progress reconstruction chain')
    req('after_sequence=row.sequence' in engine and 'This removes stale WAITING UI states.' in engine,
        'PASS Journey must immediately propagate downstream PASS/READY/WAITING state')
    created_anchor='"created_count": created'
    reconciled_anchor='"reconciled_count": reconciled'
    apply_anchor='metrics = metrics_service._metrics(dataset, spec)\n        self._apply_reconciled_row(row, spec, metrics)'
    req(created_anchor in engine and reconciled_anchor in engine and apply_anchor in engine and
        engine.index(created_anchor) < engine.rindex(apply_anchor) and
        engine.index(reconciled_anchor) < engine.rindex(apply_anchor),
        'Created/Reconciled metrics must be persisted before post-execution Journey validation')
    req('last_exception_class' in engine and 'last_exception_message' in engine and 'last_error_dependency' in engine, 'Bounded failure evidence projection missing')


    # v28 Final Validation resumability + gate-specific reporting sufficiency.
    validation=(ROOT/'models/demo_validation_service.py').read_text(encoding='utf-8-sig')
    for token in (
        'self.with_context(_fleetone_demo_final_post_execution=True)',
        'Previous final-validation evidence is retained for audit',
        'def _check_journey_and_reporting_readiness(self, dataset, token):',
        'JOURNEY-PREREQUISITES-PASS',
        'REPORTING-L1-L8-ALL-PASS',
        'REPORTING-POPULATION-SUMMARY',
    ):
        req(token in (engine + validation), f'v28 final acceptance contract missing: {token}')
    req('_check_report_readiness(dataset, token)' not in validation and
        '_check_kpi_readiness(dataset, token)' not in validation and
        '_check_dashboard_readiness(dataset, token)' not in validation,
        'Legacy PROFILE-PENDING final placeholders must not remain active')
    for token in (
        'REPORTING_GATE_CONTRACTS = {', 'REPORTING_EVIDENCE_PREFIX',
        'def _ensure_reporting_run(self, dataset, report_code):',
        'def _reporting_gate_runs(self, dataset, gate):',
        'min_done', 'min_lines', 'min_exceptions', 'min_non_exceptions', 'min_source_models',
        'min_categories', 'min_kpis', 'min_stakeholders',
        'DEMO_DASHBOARD_TILE_CONTRACTS = (', 'dashboard_refresh_snapshot',
    ):
        req(token in producer, f'v28 reporting sufficiency hard gate missing: {token}')
    req('date_to - timedelta(days=729)' in producer and '"compare_previous": True' in producer,
        'v28 deterministic 24-month reporting window/compare evidence missing')
    req('for code in contract["codes"]:' in producer and 'self._ensure_reporting_run(dataset, code)' in producer,
        'L1-L8 must generate fixed owner Reporting evidence per gate')
    req('"unit_overview", "driver_overview", "inventory", "tire"' in producer and
    '"min_done": 7, "min_lines": 16, "min_source_models": 5, "min_categories": 5' in producer,
    'L5 analytical cross-domain reporting sufficiency contract missing')
    req('"compliance", "vehicle_license", "driver_credential", "documents"' in producer and
        '"insurance_policy", "contract", "violation", "alerts",\n                "unit_overview", "driver_overview",' in producer and
        '"min_done": 7, "min_lines": 10' in producer and
        '"min_exceptions": 1, "min_non_exceptions": 1' in producer and
        '"min_source_models": 3, "min_categories": 3' in producer,
        'L7 compliance/audit cross-domain positive+exception evidence contract missing')
    req('non_exception_lines = max(total_lines - exception_lines, 0)' in producer and
        'non_exceptions=%s<%s' in producer,
        'L7 positive/non-exception evidence hard gate missing')
    req('Run.search_count(domain)' not in producer.split('def reporting_metrics(self, dataset, spec):',1)[1].split('def execute_reporting_gate',1)[0],
        'Generic any-run Reporting sufficiency heuristic reintroduced')
    # v34 Final Validation current-reality reconstruction and direct blocker observability.
    req('engine._refresh_progress_chain(dataset, rows=predecessors)' in validation and
        'predecessors.invalidate_recordset()' in validation,
        'Final Validation predecessor progress reconstruction contract missing')
    req('expected_hero_keys = tuple("HERO-%s" % letter for letter in "ABCDEF")' in validation and
        '("logical_demo_key", "in", list(expected_hero_keys))' in validation and
        'row.model_name != "fleet.vehicle"' in validation,
        'Final Validation exact Hero A-F identity/target contract missing')
    safety_body = validation.split('def _check_safety(self, dataset, token):',1)[1].split('def _finalize',1)[0]
    req('row.model_name == "res.company"' in safety_body and
        'row.model_name == "res.partner"' in safety_body and
        'row.model_name == "hr.employee"' in safety_body and
        'safety.assert_safe_email(email)' in safety_body and
        'display_label' not in safety_body,
        'Final Validation must validate reserved email on exact owner fields, not display labels')
    req('"first_blocker": first_blocker.check_code if first_blocker else False' in validation and
        '"blocking_detail": blocking_detail or False' in validation,
        'Final Validation exact blocker payload contract missing')
    batch_body = engine.split('def execute_next_batch(self, dataset, limit=10):',1)[1].split('def generate_full(self, dataset):',1)[0]
    req('Reason: %s' in batch_body and 'last_message' in batch_body,
        'Execute Next 10 must surface bounded Journey blocker reason directly')


    ds=(ROOT/'models/demo_dataset_journeys.py').read_text(encoding='utf-8-sig')
    for method in ('action_reconcile_existing_dataset','action_execute_current','action_execute_next','action_generate_full'):
        req(f'def {method}(' in ds, f'Control Center Journey action missing: {method}')
    req('def action_generate(self):' in ds and 'return self.action_generate_full()' in ds, 'Legacy Generate API is not retired into shared Journey Engine')
    req('def action_run_source_preflight(self):' in ds and 'validate_source_contract(self)' in ds, 'Legacy Source Compatibility API is not retired into Journey 01')

    e4=(ROOT/'models/demo_quick_transaction_phase25e4.py').read_text(encoding='utf-8-sig')
    req('QUICK_GROUP_ORDER' in e4 and 'def generate_quick_group(' in e4, 'Quick E4 bounded group dispatcher missing')
    for group in ('inventory','fuel_fluid','inventory_movement','purchase','tire','pm','workshop','tickler','tools','assignment','trip'):
        req(f'def _group_{group}(' in e4, f'Quick bounded producer missing: {group}')
    req('def generate_quick_transactions(' in e4 and 'for group_key in self.QUICK_GROUP_ORDER' in e4, 'Backward-compatible Quick aggregate must reuse bounded group engine')

    ent=(ROOT/'models/demo_enterprise_profile.py').read_text(encoding='utf-8-sig')

    # All explicit demo email identities must use the exact reserved host example.invalid.
    # This closes the full safety-contract family rather than validating only the Company call site.
    demo_email_literals = []
    for py_path in (ROOT/'models').glob('*.py'):
        tree = ast.parse(py_path.read_text(encoding='utf-8-sig'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value.strip().lower()
                if re.fullmatch(r'[^@\s]+@[^@\s]+', value):
                    demo_email_literals.append((py_path.name, value))
    unsafe_demo_emails = [
        f"{name}:{value}" for name, value in demo_email_literals
        if not value.endswith('@example.invalid')
    ]
    req(not unsafe_demo_emails, 'Unsafe demo email literal(s): ' + ', '.join(unsafe_demo_emails))
    req('"email": "office@example.invalid"' in ent,
        'Enterprise Demo Company must use exact reserved example.invalid host')
    foundation_email=(ROOT/'models/demo_foundation_service.py').read_text(encoding='utf-8-sig')
    req('"email":"office@example.invalid"' in foundation_email,
        'Reusable Quick Foundation Demo Company must use exact reserved example.invalid host')
    req('CANONICAL_COMPANY_EMAIL = "office@example.invalid"' in foundation_email and
        'LEGACY_COMPANY_EMAIL = "office@" + "nusantara-logistics.example.invalid"' in foundation_email and
        'def reconcile_legacy_company_contract(self, foundation):' in foundation_email,
        'Runtime-proven retained Foundation Company email migration contract missing')
    req('current_email != self.LEGACY_COMPANY_EMAIL' in foundation_email and
        'company.write({"email": self.CANONICAL_COMPANY_EMAIL})' in foundation_email,
        'Legacy Company email reconciliation must remain exact-value gated and bounded')
    # Odoo reserves `_register` as boolean model metadata. A helper with this name
    # becomes non-callable at runtime even if Python source declares a method.
    for py_path in (ROOT/'models').glob('*.py'):
        model_text = py_path.read_text(encoding='utf-8-sig')
        req('def _register(' not in model_text,
            f'Odoo ORM reserved _register helper name forbidden: {py_path.name}')
        req('self._register(' not in model_text,
            f'Odoo ORM reserved self._register call forbidden: {py_path.name}')
    req('def _register_demo_record(self,' in ent and
        'self._register_demo_record(' in ent,
        'Enterprise registry helper must use non-reserved _register_demo_record')
    execute_key_body = engine.split('def execute_key(self, dataset, journey_key):', 1)[1].split('def _first_non_pass(self, dataset):', 1)[0]
    req(
        '_logger.exception(' in execute_key_body and
        'failed during shared-engine execution' in execute_key_body,
        'Journey failures must emit full traceback to odoo.log while remaining bounded')
    req('Reusable Demo Company email drift is not the recognized legacy contract' in foundation_email,
        'Unknown Foundation Company email drift must fail closed')

    req('def _foundation_context(self, dataset):' in ent and
        'foundation_service.FOUNDATION_CODE' in ent and
        'validate_foundation(scoped_foundation)' in ent and
        'reconcile_legacy_company_contract' in ent and
        'bind_dataset_references' in ent,
        'Enterprise reusable Foundation adoption/reconciliation context missing')
    req('            dataset.invalidate_recordset(["foundation_id", "demo_company_id"])' in ent,
        'Enterprise Foundation binding must refresh caller Dataset scope in the same Generate Full RPC')
    req('def _assert_no_unproven_company_collision(self):' in ent and
        'Automatic name-based adoption is refused' in ent,
        'Enterprise unproven Company collision must fail closed')
    for token in (
        'FND-CUSTOMER-EAST', 'FND-LOC-YARD', 'FND-LOC-CUST-E',
        'FND-VEHICLE-BRAND', 'FND-VEHICLE-MODEL-A',
        'FND-DRIVER-PARTNER-A', 'FND-DRIVER-EMPLOYEE-A',
        'FND-DRIVER-A', 'FND-DRIVER-ACTIVATION-A', 'FND-HERO-A',
    ):
        req(f'"{token}"' in ent, f'Enterprise reusable Foundation overlap mapping missing: {token}')
    req('ownership_type="reference_only", strategy="REFERENCE_ONLY"' in ent,
        'Enterprise adopted Foundation masters must remain reference-only')
    req('return company, 0, reconciled_company' in ent and 'return company, 1, 0' in ent,
        'Enterprise Company Created/Reconciled/Adopted metric contract missing')
    req('"reconciled": reconciled' in ent,
        'Enterprise Company bounded reconciliation metric is not returned by the stage dispatcher')
    req('"reconciled": int(result.get("reconciled", 0))' in engine,
        'Shared Journey Engine does not propagate bounded reconciliation counts')
    req('"reconciled_count": reconciled' in engine and
        'metrics["existing"] - row.created_count - row.reconciled_count' in engine,
        'Journey reconciled/adopted metric separation contract missing')
    req('"reconcile"\n            if state == "pass" and row.reconciled_count' in engine,
        'PASS Journey with bounded reconciliation must classify as RECONCILE')

    standard_reset=(ROOT/'models/demo_standard_owner_reset.py').read_text(encoding='utf-8-sig')
    reset_registry=(ROOT/'models/demo_reset_adapter_phase24b.py').read_text(encoding='utf-8-sig')
    enterprise_reset_models = {
        'res.company', 'res.partner', 'fleetone.location', 'fleet.vehicle.model.brand',
        'fleet.vehicle.model', 'hr.employee', 'fleetone.driver',
        'fleetone.driver.status.history', 'fleet.vehicle',
    }
    for model_name in sorted(enterprise_reset_models):
        req(f'if model_name == "{model_name}"' in standard_reset,
            f'Enterprise reset-unsupported existence probe missing literal model: {model_name}')
    req('adapter.get("adapter_key") == "reset_unsupported"' in standard_reset and
        '"planned_action": "blocked"' in standard_reset and
        'Enterprise master is intentionally retained until an explicit owner-safe reset contract exists.' in standard_reset,
        'reset_unsupported must be probeable for identity but mutation-blocked')
    req('Demo reset is intentionally unsupported for enterprise master model' in standard_reset,
        'reset_unsupported access/execution must fail closed')
    for key in ('enterprise.company','enterprise.partner','enterprise.location','enterprise.vehicle.brand',
                'enterprise.vehicle.model','enterprise.employee','enterprise.driver',
                'enterprise.driver.activation','enterprise.vehicle'):
        req(f'"{key}"' in reset_registry and '"adapter_key":"reset_unsupported"' in reset_registry,
            f'Enterprise reset-unsupported adapter contract missing: {key}')

    req('def generate_enterprise_stage(' in ent, 'Enterprise stage dispatcher missing')
    req('def generate_enterprise_baseline(' in ent and 'for stage in ("company", "partners", "locations", "vehicle_models", "people", "heroes")' in ent, 'Legacy Enterprise baseline must reuse bounded stages')
    req('is PARTIAL' in ent and 'cannot be auto-completed safely' not in ent, 'Enterprise bounded-stage partial guard missing')

    view=ET.parse(ROOT/'views/demo_dataset_views.xml').getroot()
    buttons={b.get('name') for b in view.findall('.//button') if b.get('name')}
    req(REQUIRED_ACTIONS <= buttons, f'Control Center actions missing: {sorted(REQUIRED_ACTIONS-buttons)}')
    vtext=(ROOT/'views/demo_dataset_views.xml').read_text(encoding='utf-8-sig')
    for fld in ('journey_engine_version','current_journey_id','journey_progress_percent','journey_pass_count','journey_blocked_count','journey_failed_count','journey_ids'):
        req(f'name="{fld}"' in vtext, f'Control Center Journey field missing: {fld}')

    jroot=ET.parse(ROOT/'views/demo_journey_views.xml').getroot()
    models=[(r.get('id'), next((f.text for f in r.findall('field') if f.get('name')=='model'),None)) for r in jroot.findall('.//record') if r.get('model')=='ir.ui.view']
    req(sum(1 for _,m in models if m=='fleetone.demo.journey')>=3, 'Journey Search/List/Form coverage incomplete')

    access=list(csv.DictReader((ROOT/'security/ir.model.access.csv').open(newline='',encoding='utf-8-sig')))
    jaccess=[r for r in access if r['model_id:id']=='model_fleetone_demo_journey']
    req(any(r['group_id:id']=='fleetone_demo.group_demo_viewer' and r['perm_read']=='1' for r in jaccess), 'Journey Viewer ACL missing')
    req(any(r['group_id:id']=='fleetone_demo.group_demo_manager' and r['perm_create']=='1' and r['perm_write']=='1' for r in jaccess), 'Journey Manager ACL missing')
    rules=(ROOT/'security/fleetone_demo_rules.xml').read_text(encoding='utf-8-sig')
    req('model_fleetone_demo_journey' in rules and "dataset_id.control_company_id" in rules, 'Journey multi-company record rule missing')

    compat=(ROOT/'models/demo_compatibility_service.py').read_text(encoding='utf-8-sig')
    req('"fleetone.demo.journey.engine":("ensure_catalog","reconcile","execute_current","execute_next","execute_next_batch","generate_full","execute_key","_refresh_progress_chain")' in compat, 'Source Compatibility self-preflight does not include Journey Engine progression contract')
    req('def enterprise_baseline_source_issues(self):' in compat and
        'ENTERPRISE_BASELINE_FIELDS' in compat and
        'ENTERPRISE_BASELINE_RELATIONS' in compat and
        'ENTERPRISE_BASELINE_SELECTIONS' in compat and
        'ENTERPRISE_BASELINE_XMLIDS' in compat and
        'dataset.profile in ("sales", "full", "training")' in compat,
        'Enterprise stages 20-80 source-compatibility closure missing')
    req('"fleetone.pm.repair.code"' in compat and
        '("fleetone.recall.campaign","repair_code_id"):"fleetone.pm.repair.code"' in compat and
        '"fleetone.recall.campaign":{' in compat and
        '"action_type":("repair_order",)' in compat,
        'Source Compatibility must preflight canonical Recall → PM Repair Code relation and repair_order selection')
    req('"fleetone_is_fleet_partner": True' not in ent,
        'Enterprise partner producer must not direct-write computed fleetone_is_fleet_partner')

    menu=(ROOT/'views/demo_menu.xml').read_text(encoding='utf-8-sig')
    req('menu_fleetone_demo_journeys' in menu and 'action="action_demo_journeys"' in menu, 'Journey Registry menu missing')
    req('fleetone_base.menu_fleetone_domain_admin' in menu, 'Canonical Administration & Integration parent drift')

    print('FLEETONE_DEMO_MODEL_BY_MODEL_STATIC_VALIDATION')
    print(f'VERSION: {VERSION}')
    print(f'CATALOG_VERSION: {CATALOG_VERSION}')
    print('MODEL_BY_MODEL_ARCHITECTURE: PASS')
    print('QUICK_JOURNEYS: 15/15 PASS')
    print('QUICK_FOUNDATION_REFERENCES: 20/20 PASS')
    print('QUICK_OWNED_SIDE_EFFECT_CARDINALITY: 54/54 PASS')
    print('QUICK_TRANSACTION_JOURNEY_CARDINALITY: 31/31 PASS')
    print(f'ENTERPRISE_BOUNDED_DOMAIN_PRODUCERS_REGISTERED: {len(domain)}')
    print('ENTERPRISE_REPORTING_L1_L8_REGISTRY: 8/8 PASS')
    print('SINGLE_SHARED_EXECUTION_ENGINE: PASS')
    print('LEGACY_GENERATOR_API_RETIREMENT: PASS')
    print('LEGACY_RECONCILIATION_PROGRESS_RECONSTRUCTION: PASS')
    print('JOURNEY_STATE_MACHINE: 7/7 PASS')
    print('LEGACY_CLASSIFICATION_VOCABULARY: 7/7 PASS')
    print('JOURNEY_FAILURE_EVIDENCE: PASS')
    print('JOURNEY_GENERATION_LOG_CONTRACT: PASS')
    print('ENTERPRISE_STAGES_20_80_SOURCE_PREFLIGHT: PASS')
    print('ENTERPRISE_PARTNER_COMPUTED_ROLE_OWNERSHIP: PASS')
    print('DEMO_EMAIL_SAFETY_CONTRACT: PASS')
    print('CONTROL_CENTER_OBSERVABILITY: PASS')
    print('JOURNEY_MULTI_COMPANY_SECURITY: PASS')
    print('RESET_REBUILD_EXISTING_OWNER_ENGINE_PRESERVED: PASS')
    print('ENTERPRISE_PRODUCER_WIRING: PASS')
    print('ODOO_RUNTIME: NOT_RUN')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print('FAIL:',exc,file=sys.stderr); raise SystemExit(1)
