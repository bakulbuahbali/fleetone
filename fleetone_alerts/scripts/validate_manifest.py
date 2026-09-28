#!/usr/bin/env python3
from __future__ import annotations
import ast, csv, re, sys
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
VERSION='19.0.2.0.0'
ORDER=['fleetone_base','fleetone_security','fleetone_vendor','fleetone_cost','fleetone_vehicle','fleetone_component','fleetone_driver','fleetone_license_cert','fleetone_license','fleetone_documents','fleetone_tracker','fleetone_meter','fleetone_inventory','fleetone_fluid','fleetone_fuel','fleetone_transfer','fleetone_supplies','fleetone_purchase','fleetone_tire','fleetone_pm','fleetone_tickler','fleetone_repair','fleetone_workshop','fleetone_maintenance_history','fleetone_recall','fleetone_assignment','fleetone_trip','fleetone_payroll_time','fleetone_violation','fleetone_tool_inventory','fleetone_tool','fleetone_contract','fleetone_insurance','fleetone_compliance','fleetone_alerts','fleetone_reporting','fleetone_dashboard','fleetone_integration','fleetone_mobile','fleetone_ai_predictive']
OWNED={'fleetone.alert.channel','fleetone.alert.subscription','fleetone.alert.rule','fleetone.alert.event','fleetone.alert.delivery','fleetone.alert.execution','fleetone.alert.digest'}
TRANSIENT={'fleetone.alert.run.rules.wizard','fleetone.alert.acknowledge.wizard','fleetone.alert.resolve.wizard','fleetone.alert.send.digest.wizard'}
EXTENSIONS={'fleetone.tracker.history','fleetone.tracker.unit','fleet.vehicle','fleetone.driver','fleetone.compliance.task','fleetone.compliance.certification','fleetone.insurance.policy','fleetone.contract','fleetone.repair.order','res.config.settings'}
HIST_FIELDS={'alerts_bridge_enabled','alert_candidate_state','alert_candidate_note'}
HIST_METHODS={'_compute_alert_candidate_state','_compute_alert_candidate_note','_prepare_alert_bridge_payload'}
HIST_KEYS={'history_id','history_code','company_id','tracker_unit_id','location_id','state','duration_hours','close_reason','earnings_computation_state','alert_candidate_state','alert_candidate_note'}
UNIT_KEYS={'tracker_unit_id','vehicle_id','company_id','status','tracker_enabled','billing_enabled','current_location_id','current_start_datetime','last_transfer_datetime'}
SOURCE_TYPES={'tracker_history','unit_license','driver_license','driver_certification','document','pm_schedule','tickler','fuel_ticket','fluid_ticket','meter_reading','repair_order','recall_campaign','tire','trip','driver_violation','contract','insurance_policy','insurance_claim','compliance_task','compliance_finding','compliance_incident','compliance_certification'}
REQUIRED_DOCS={'FLEETONE_ALERTS_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md','FLEETONE_ALERTS_FULL_STRUCTURAL_INVENTORY.md','FLEETONE_ALERTS_FEATURE_PRESERVATION_MATRIX.md','FLEETONE_ALERTS_UI_UX_MATRIX.md','FLEETONE_ALERTS_FLEETWISE_PARITY_MATRIX.md','FLEETONE_ALERTS_SECURITY_MATRIX.md','FLEETONE_ALERTS_SOURCE_RECONCILIATION.md','FLEETONE_ALERTS_DOWNSTREAM_CONTRACTS.md','FLEETONE_ALERTS_RUNTIME_TESTING.md','FLEETONE_ALERTS_ENTERPRISE_COMPLETENESS_MATRIX.md'}
REQUIRED_ROOT={'.codex','README.md','SECURITY.md','CHANGELOG.md','CODEX_REPORT.md','LICENSE','__init__.py','__manifest__.py'}

class Fail(Exception): pass
def fail(msg): raise Fail(msg)
def literal(node):
    try:return ast.literal_eval(node)
    except Exception:return None

def class_assignments(cls):
    out={}
    for node in cls.body:
        if isinstance(node,ast.Assign):
            for t in node.targets:
                if isinstance(t,ast.Name): out[t.id]=node.value
        elif isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name): out[node.target.id]=node.value
    return out

def call_name(node):
    if isinstance(node,ast.Attribute):
        base=call_name(node.value); return f'{base}.{node.attr}' if base else node.attr
    if isinstance(node,ast.Name): return node.id
    return ''

def method_dict_keys(fn):
    keys=set()
    for n in ast.walk(fn):
        if isinstance(n,ast.Return) and isinstance(n.value,ast.Dict):
            for k in n.value.keys:
                v=literal(k)
                if isinstance(v,str): keys.add(v)
    return keys

def manifest():
    tree=ast.parse((ROOT/'__manifest__.py').read_text(encoding='utf-8'))
    for n in tree.body:
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Dict): return ast.literal_eval(n.value)
    fail('Manifest dictionary not found')

def main():
    for name in REQUIRED_ROOT:
        if not (ROOT/name).exists(): fail(f'Required root file missing: {name}')
    for name in REQUIRED_DOCS:
        if not (ROOT/'docs'/name).exists(): fail(f'Required guardrail document missing: {name}')

    model_init = (ROOT/'models'/'__init__.py').read_text(encoding='utf-8')
    required_model_imports = {
        'alert_channel', 'alert_subscription', 'alert_rule', 'alert_event',
        'alert_delivery', 'alert_execution', 'alert_digest',
        'tracker_history_inherit_alerts', 'tracker_unit_inherit',
        'fleet_vehicle_inherit', 'fleetone_driver_inherit',
        'compliance_task_inherit', 'compliance_certification_inherit',
        'insurance_policy_inherit', 'contract_inherit', 'repair_order_inherit',
        'res_config_settings',
    }
    missing_imports = sorted(
        name for name in required_model_imports
        if f'from . import {name}' not in model_init
    )
    if missing_imports:
        fail(f'Model files are not loaded by models/__init__.py: {missing_imports}')

    backups=[p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p.name[:1].isdigit()]
    if backups: fail(f'Digit-prefixed backup artifact is forbidden: {backups[0]}')

    man=manifest()
    if man.get('version')!=VERSION: fail(f'Version mismatch: {man.get("version")}')
    deps=man.get('depends',[])
    later=set(ORDER[ORDER.index('fleetone_alerts')+1:]) & set(deps)
    if later: fail(f'Later FleetOne dependency forbidden for addon #35: {sorted(later)}')
    if any('core247' in str(x).lower() for x in deps): fail('Core247 dependency is forbidden')
    for rel in man.get('data',[]):
        if not (ROOT/rel).exists(): fail(f'Manifest data file missing: {rel}')

    pyfiles=sorted(p for p in ROOT.rglob('*.py') if '__pycache__' not in p.parts)
    xmlfiles=sorted(ROOT.rglob('*.xml'))
    csvfiles=sorted(ROOT.rglob('*.csv'))
    trees={}
    model_kinds={}; model_fields=defaultdict(set); model_methods=defaultdict(set); relations={}
    constraints=0; m2m_relations=[]; unsafe=[]
    for p in pyfiles:
        try: tree=ast.parse(p.read_text(encoding='utf-8-sig'), filename=str(p))
        except SyntaxError as e: fail(f'Python syntax error in {p.relative_to(ROOT)}: {e}')
        trees[p]=tree
        if p.parts[-2:] and ('models' in p.parts or 'wizards' in p.parts):
            text=p.read_text(encoding='utf-8-sig')
            if '_sql_constraints' in text: fail(f'Legacy _sql_constraints is forbidden: {p.relative_to(ROOT)}')
            for token in ('safe_eval(', 'eval(', 'exec(', '__import__('):
                if token in text: fail(f'Arbitrary/dynamic execution token forbidden ({token}) in {p.relative_to(ROOT)}')
        for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
            assigns=class_assignments(cls); name=literal(assigns.get('_name')); inh=literal(assigns.get('_inherit'))
            bases=[call_name(b) for b in cls.bases]
            orm=[b for b in bases if b in {'models.Model','models.TransientModel','models.AbstractModel','Model','TransientModel','AbstractModel'}]
            if orm and len(bases)>1: unsafe.append((p,cls.name,bases))
            targets=[]
            if isinstance(name,str):
                targets=[name]; model_kinds[name]='transient' if any('TransientModel' in b for b in bases) else 'persistent'
            elif isinstance(inh,str): targets=[inh]; model_kinds.setdefault(inh,'extension')
            elif isinstance(inh,(list,tuple)):
                # mail.thread mixins on a named model are not model ownership targets.
                if isinstance(name,str): targets=[name]
            for node in cls.body:
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    for target in targets: model_methods[target].add(node.name)
                if isinstance(node,(ast.Assign,ast.AnnAssign)):
                    tars=node.targets if isinstance(node,ast.Assign) else [node.target]
                    val=node.value
                    fname=call_name(val.func) if isinstance(val,ast.Call) else ''
                    for t in tars:
                        if not isinstance(t,ast.Name): continue
                        if fname.startswith('fields.'):
                            for target in targets: model_fields[target].add(t.id)
                            if fname in ('fields.One2many','fields.Many2many') and val.args:
                                comodel=literal(val.args[0])
                                if isinstance(comodel,str): relations[(targets[0] if targets else '',t.id)]=comodel
                            if fname=='fields.Many2many':
                                relation=None
                                if len(val.args)>1: relation=literal(val.args[1])
                                for kw in val.keywords:
                                    if kw.arg=='relation': relation=literal(kw.value)
                                if relation:
                                    if len(relation.encode())>63: fail(f'Potential PostgreSQL Many2many identifier >63 bytes: {relation}')
                                    m2m_relations.append(relation)
                        if fname=='models.Constraint':
                            constraints+=1
                            if len(t.id.encode())>63: fail(f'Constraint identifier >63 bytes: {t.id}')
    if unsafe: fail(f'Unsafe ORM multiple inheritance: {unsafe[0][0].relative_to(ROOT)} {unsafe[0][1]} bases={unsafe[0][2]}')
    owned={m for m,k in model_kinds.items() if k=='persistent' and m.startswith('fleetone.alert.')}
    trans={m for m,k in model_kinds.items() if k=='transient' and m.startswith('fleetone.alert.')}
    if owned!=OWNED: fail(f'Owned model set mismatch: expected={sorted(OWNED)} actual={sorted(owned)}')
    if trans!=TRANSIENT: fail(f'Transient model set mismatch: expected={sorted(TRANSIENT)} actual={sorted(trans)}')
    foreign=[m for m,k in model_kinds.items() if k=='persistent' and m not in OWNED and not m.startswith('fleetone.alert.')]
    if foreign: fail(f'Alerts must not redefine predecessor model ownership: {foreign}')

    # Exact active bridge preservation.
    if not HIST_FIELDS.issubset(model_fields['fleetone.tracker.history']): fail(f'Tracker History bridge fields missing: {sorted(HIST_FIELDS-model_fields["fleetone.tracker.history"])}')
    if not HIST_METHODS.issubset(model_methods['fleetone.tracker.history']): fail(f'Tracker History bridge methods missing: {sorted(HIST_METHODS-model_methods["fleetone.tracker.history"])}')
    hist_keys=set(); unit_keys=set()
    for p,tree in trees.items():
        for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
            assigns=class_assignments(cls); inh=literal(assigns.get('_inherit'))
            for fn in [n for n in cls.body if isinstance(n,ast.FunctionDef)]:
                if inh=='fleetone.tracker.history' and fn.name=='_prepare_alert_bridge_payload': hist_keys |= method_dict_keys(fn)
                if inh=='fleetone.tracker.unit' and fn.name=='_prepare_alerts_bridge_payload': unit_keys |= method_dict_keys(fn)
    if not HIST_KEYS.issubset(hist_keys): fail(f'Tracker History payload key loss: {sorted(HIST_KEYS-hist_keys)}')
    if '_prepare_alerts_bridge_payload' not in model_methods['fleetone.tracker.unit']: fail('Tracker Unit bridge method missing')
    if not UNIT_KEYS.issubset(unit_keys): fail(f'Tracker Unit payload key loss: {sorted(UNIT_KEYS-unit_keys)}')

    actual_extensions={m for m,k in model_kinds.items() if k=='extension'}
    if not EXTENSIONS.issubset(actual_extensions):
        fail(f'Required predecessor extensions missing: {sorted(EXTENSIONS-actual_extensions)}')
    for model in ('fleetone.tracker.unit','fleet.vehicle','fleetone.driver','fleetone.compliance.task','fleetone.compliance.certification','fleetone.insurance.policy','fleetone.contract','fleetone.repair.order'):
        if 'fleetone_alert_count' not in model_fields[model]:
            fail(f'Alert smart-button counter field missing on predecessor extension: {model}')
        if 'action_open_fleetone_alerts' not in model_methods[model]:
            fail(f'Alert smart-button action missing on predecessor extension: {model}')
    if 'action_generate_fleetone_alert' not in model_methods['fleetone.tracker.history']:
        fail('Tracker History generated-alert action missing')
    for field_name in ('fleetone_alerts_auto_evaluate','fleetone_alerts_batch_size','fleetone_alerts_default_cooldown_hours','fleetone_alerts_auto_daily_digest'):
        if field_name not in model_fields['res.config.settings']:
            fail(f'Alerts Settings field missing: {field_name}')

    rule_text=(ROOT/'models/alert_rule.py').read_text(encoding='utf-8')
    selection_keys=set(re.findall(r'^\s*\("([a-z_]+)",\s*"', rule_text, re.M)) & SOURCE_TYPES
    if selection_keys!=SOURCE_TYPES: fail(f'Source adapter selection mismatch: missing={sorted(SOURCE_TYPES-selection_keys)}')
    for model in ('fleetone.vehicle.pm.schedule','fleetone.unit.license','fleetone.compliance.task','fleetone.compliance.certification','fleetone.insurance.policy'):
        if model not in rule_text: fail(f'Named source model missing from fixed adapter map: {model}')

    if 'SOURCE_MODEL_MAP' not in rule_text or '_record_company_for_source' not in rule_text:
        fail('Fixed source-model/manual company guard is missing from Alert Rule engine')
    if 'Responsible User must have access to the Alert Rule company.' not in rule_text:
        fail('Alert Rule recipient/channel company-scope guard is missing')
    event_text=(ROOT/'models/alert_event.py').read_text(encoding='utf-8')
    if 'Alert Rule and Alert Event must belong to the same company.' not in event_text:
        fail('Alert Event backend company-scope guard is missing')
    tracker_text=(ROOT/'models/tracker_history_inherit_alerts.py').read_text(encoding='utf-8')
    if (
        'require_alert_manager' not in tracker_text
        or '@api.model_create_multi' not in tracker_text
        or tracker_text.count('"alerts_bridge_enabled" in vals') < 2
    ):
        fail('Tracker alert-bridge create/write opt-out backend guard is missing')

    acl=(ROOT/'security/ir.model.access.csv').read_text(encoding='utf-8')
    if 'access_fleetone_alerts_fleetone_alerts,' not in acl: fail('Historical Alerts ACL XML ID is missing')

    xml_ids=[]; view_types=defaultdict(set); object_buttons=0; inline_containers=0; inline_fields=0
    for p in xmlfiles:
        try: root=ET.parse(p).getroot()
        except ET.ParseError as e: fail(f'XML parse error in {p.relative_to(ROOT)}: {e}')
        for el in root.iter():
            if el.tag=='tree': fail(f'Odoo 19 <tree> tag is forbidden: {p.relative_to(ROOT)}')
            if el.tag=='group':
                par=None
                # ElementTree lacks parent; below search architecture check covers this precisely.
            if el.get('id'): xml_ids.append(el.get('id'))
            if el.tag=='button' and el.get('type')=='object': object_buttons+=1
        for record in root.findall('.//record'):
            rid=record.get('id')
            if rid: xml_ids.append(rid)
            if record.get('model')!='ir.ui.view': continue
            model_field=record.find("./field[@name='model']"); arch=record.find("./field[@name='arch']")
            model=(model_field.text or '').strip() if model_field is not None and model_field.text else ''
            if arch is None or not list(arch): continue
            arch_root=list(arch)[0]
            if model in OWNED and arch_root.tag in ('search','list','form','kanban','calendar','pivot','graph'):
                view_types[model].add(arch_root.tag)
            if arch_root.tag=='search':
                for group in arch_root.findall('.//group'):
                    if group.attrib: fail(f'Odoo 19 search-view <group> must be plain: {p.relative_to(ROOT)} attrs={group.attrib}')
            if model in OWNED and arch_root.tag=='form':
                # Validate direct inline relational child fields for owned relations.
                for field in arch_root.findall('.//field'):
                    rel=(model,field.get('name'))
                    if rel not in relations: continue
                    for child in list(field):
                        if child.tag not in ('list','form'): continue
                        inline_containers+=1; child_model=relations[rel]
                        for cf in child.findall('.//field'):
                            inline_fields+=1
                            if cf.get('name') not in model_fields[child_model]:
                                fail(f"Inline relational field '{cf.get('name')}' does not exist on child model '{child_model}': {p.relative_to(ROOT)}")
    # record IDs were counted twice above only for record nodes; normalize with duplicate source positions by reading raw IDs instead.
    raw_ids=[]
    for p in xmlfiles:
        root=ET.parse(p).getroot()
        for el in root.iter():
            if el.get('id'): raw_ids.append(el.get('id'))
    dup={x for x in raw_ids if raw_ids.count(x)>1}
    if dup: fail(f'Duplicate XML ID(s): {sorted(dup)}')
    for m in OWNED:
        missing={'search','list','form'}-view_types[m]
        if missing: fail(f'Dedicated view coverage missing for {m}: {sorted(missing)}')


    seed_root=ET.parse(ROOT/'data/fleetone_alerts_default_rules.xml').getroot()
    seed_types={
        (field.text or '').strip()
        for record in seed_root.findall('.//record[@model="fleetone.alert.rule"]')
        for field in record.findall("./field[@name='source_type']")
        if field.text
    }
    if seed_types != SOURCE_TYPES:
        fail(f'Default Alert Rule catalog does not cover every fixed adapter: missing={sorted(SOURCE_TYPES-seed_types)} extra={sorted(seed_types-SOURCE_TYPES)}')
    for required_xmlid in ('action_report_alert_event','action_report_alert_digest','menu_fleetone_alerts_root','res_config_settings_view_form_inherit_fleetone_alerts'):
        if required_xmlid not in raw_ids:
            fail(f'Required enterprise XML ID missing: {required_xmlid}')

    # Config parameters must have real model consumers outside Settings declaration.
    consumers='\n'.join((ROOT/'models'/name).read_text(encoding='utf-8') for name in ('alert_rule.py','alert_digest.py'))
    for key in ('fleetone_alerts.auto_evaluate','fleetone_alerts.batch_size','fleetone_alerts.default_cooldown_hours','fleetone_alerts.auto_daily_digest'):
        if key not in consumers: fail(f'Settings parameter has no real consumer: {key}')

    test_count=0
    for p in (ROOT/'tests').glob('test_*.py'):
        tree=ast.parse(p.read_text(encoding='utf-8'))
        test_count += sum(1 for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test_'))
    if test_count<60: fail(f'Prepared runtime tests below enterprise gate: {test_count} < 60')

    for p in csvfiles:
        with p.open(encoding='utf-8-sig',newline='') as f: list(csv.reader(f))
    if (ROOT/'controllers').exists(): fail('Tutorial/public controller package must not ship in FleetOne Alerts')

    print('FLEETONE_ALERTS_SOURCE_STATIC_VALIDATION')
    print(f'VERSION: {VERSION}')
    print('SOURCE_STATIC_VALIDATION: PASS')
    print(f'PYTHON_FILES_CHECKED: {len(pyfiles)}')
    print(f'XML_FILES_CHECKED: {len(xmlfiles)}')
    print(f'CSV_FILES_CHECKED: {len(csvfiles)}')
    print(f'OWNED_PERSISTENT_MODELS: {len(OWNED)}')
    print(f'OWNED_TRANSIENT_MODELS: {len(TRANSIENT)}')
    print(f'PREDECESSOR_EXTENSIONS: {len(actual_extensions & EXTENSIONS)}/{len(EXTENSIONS)}')
    print(f'SOURCE_ADAPTER_TYPES: {len(SOURCE_TYPES)}')
    print(f'DEFAULT_RULE_CATALOG: {len(seed_types)}/{len(SOURCE_TYPES)}')
    print(f'SEARCH_VIEW_MODELS: {sum(1 for m in OWNED if "search" in view_types[m])}/{len(OWNED)}')
    print(f'LIST_VIEW_MODELS: {sum(1 for m in OWNED if "list" in view_types[m])}/{len(OWNED)}')
    print(f'FORM_VIEW_MODELS: {sum(1 for m in OWNED if "form" in view_types[m])}/{len(OWNED)}')
    print(f'ODOO19_CONSTRAINTS_CHECKED: {constraints}')
    print(f'MANY2MANY_RELATIONS_CHECKED: {len(m2m_relations)}')
    print(f'INLINE_RELATION_CONTAINERS_CHECKED: {inline_containers}')
    print(f'INLINE_RELATION_FIELDS_CHECKED: {inline_fields}')
    print(f'OBJECT_BUTTONS_CHECKED: {object_buttons}')
    print(f'XML_IDS: {len(raw_ids)}')
    print(f'TEST_METHOD_COUNT: {test_count}')
    print('LEGACY_SQL_CONSTRAINTS_REMAINING: 0')
    print('DIGIT_PREFIXED_BACKUP_FILES: 0')
    print('UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0')
    print('LATER_ADDON_DEPENDENCIES: 0')
    print('CORE247_DEPENDENCY: 0')
    print(f'TRACKER_HISTORY_BRIDGE_FIELDS_PRESERVED: {len(HIST_FIELDS)}/{len(HIST_FIELDS)}')
    print(f'TRACKER_HISTORY_BRIDGE_METHODS_PRESERVED: {len(HIST_METHODS)}/{len(HIST_METHODS)}')
    print(f'TRACKER_HISTORY_PAYLOAD_KEYS_PRESERVED: {len(HIST_KEYS)}/{len(HIST_KEYS)}')
    print(f'TRACKER_UNIT_PAYLOAD_KEYS_PRESERVED: {len(UNIT_KEYS)}/{len(UNIT_KEYS)}')
    print('HISTORICAL_ACL_XMLID_PRESERVED: YES')
    print('ARBITRARY_DYNAMIC_RULE_EXECUTION: FORBIDDEN/PASS')
    print('MANUAL_SOURCE_COMPANY_SCOPE_GUARD: PASS')
    print('RULE_EVENT_RECIPIENT_COMPANY_SCOPE_GUARD: PASS')
    print('TRACKER_BRIDGE_OPTOUT_BACKEND_GUARD: PASS')
    print('SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES')
    print('WINDOWS_ODOO_INSTALL_VALIDATED: NO')
    print('MOVE_READY: NOT_YET_CLAIMED')

if __name__=='__main__':
    try: main()
    except Fail as e:
        print(f'FAIL: {e}', file=sys.stderr); sys.exit(1)

