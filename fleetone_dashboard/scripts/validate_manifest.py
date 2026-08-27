#!/usr/bin/env python3
from __future__ import annotations
import ast, csv, re, sys
from collections import defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
VERSION='19.0.2.0.0'
ORDER=['fleetone_base','fleetone_security','fleetone_vendor','fleetone_cost','fleetone_vehicle','fleetone_component','fleetone_driver','fleetone_license_cert','fleetone_license','fleetone_documents','fleetone_tracker','fleetone_meter','fleetone_inventory','fleetone_fluid','fleetone_fuel','fleetone_transfer','fleetone_supplies','fleetone_purchase','fleetone_tire','fleetone_pm','fleetone_tickler','fleetone_repair','fleetone_workshop','fleetone_maintenance_history','fleetone_recall','fleetone_assignment','fleetone_trip','fleetone_payroll_time','fleetone_violation','fleetone_tool_inventory','fleetone_tool','fleetone_contract','fleetone_insurance','fleetone_compliance','fleetone_alerts','fleetone_reporting','fleetone_dashboard','fleetone_integration','fleetone_mobile','fleetone_ai_predictive']
OWNED={'fleetone.dashboard.workspace','fleetone.dashboard.tile','fleetone.dashboard.metric.snapshot','fleetone.dashboard.refresh.run','fleetone.dashboard.saved.view','fleetone.tracker.rate.dashboard.bridge'}
TRANSIENT={'fleetone.dashboard.period.wizard','fleetone.dashboard.refresh.wizard','fleetone.dashboard.export.wizard'}
EXTENSIONS={'fleetone.tracker.unit','res.config.settings'}
TRACKER_KEYS={'tracker_unit_id','vehicle_id','company_id','status','current_location_type','history_count','current_duration_days','current_earned_amount'}
BRIDGE_FIELDS={'company_id','currency_id','snapshot_date','total_history_count','total_should_have_earned','total_billable_units','average_should_have_earned','highest_location_id','highest_location_amount','highest_rate_id','highest_rate_amount','prepared_for_variance_analysis'}
BRIDGE_METHODS={'_compute_average_should_have_earned','rebuild_snapshot'}
SOURCE_TYPES={'reporting_kpi','tracker_expected_revenue','tracker_actual_revenue','tracker_revenue_variance','tracker_billable_units','open_alerts','critical_alerts','overdue_alerts','completed_report_runs','failed_report_runs','report_exceptions'}
REQUIRED_DOCS={'FLEETONE_DASHBOARD_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md','FLEETONE_DASHBOARD_FULL_STRUCTURAL_INVENTORY.md','FLEETONE_DASHBOARD_FEATURE_PRESERVATION_MATRIX.md','FLEETONE_DASHBOARD_UI_UX_MATRIX.md','FLEETONE_DASHBOARD_FLEETWISE_PARITY_MATRIX.md','FLEETONE_DASHBOARD_SECURITY_MATRIX.md','FLEETONE_DASHBOARD_SOURCE_RECONCILIATION.md','FLEETONE_DASHBOARD_DOWNSTREAM_CONTRACTS.md','FLEETONE_DASHBOARD_RUNTIME_TESTING.md','FLEETONE_DASHBOARD_ENTERPRISE_COMPLETENESS_MATRIX.md'}
REQUIRED_ROOT={'.codex','README.md','SECURITY.md','CHANGELOG.md','CODEX_REPORT.md','LICENSE','__init__.py','__manifest__.py'}

class Fail(Exception): pass
def fail(msg): raise Fail(msg)
def lit(node):
    try:return ast.literal_eval(node)
    except Exception:return None

def call_name(node):
    if isinstance(node,ast.Attribute):
        base=call_name(node.value); return f'{base}.{node.attr}' if base else node.attr
    if isinstance(node,ast.Name): return node.id
    return ''

def assigns(cls):
    out={}
    for n in cls.body:
        if isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): out[t.id]=n.value
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): out[n.target.id]=n.value
    return out

def method_return_dict_keys(fn):
    keys=set()
    for n in ast.walk(fn):
        if isinstance(n,ast.Return) and isinstance(n.value,ast.Dict):
            for k in n.value.keys:
                v=lit(k)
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
    backups=[p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p.name[:1].isdigit()]
    if backups: fail(f'Digit-prefixed backup artifact is forbidden: {backups[0]}')

    man=manifest()
    if man.get('version')!=VERSION: fail(f'Version mismatch: {man.get("version")}')
    deps=man.get('depends',[])
    later=set(ORDER[ORDER.index('fleetone_dashboard')+1:]) & set(deps)
    if later: fail(f'Later FleetOne dependency forbidden for addon #37: {sorted(later)}')
    if any('core247' in str(x).lower() for x in deps): fail('Core247 dependency is forbidden')
    for required in ('fleetone_tracker','fleetone_alerts','fleetone_reporting'):
        if required not in deps: fail(f'Required predecessor dependency missing: {required}')
    for rel in man.get('data',[]):
        if not (ROOT/rel).exists(): fail(f'Manifest data file missing: {rel}')
    assets=man.get('assets',{}).get('web.assets_backend',[])
    for rel in ('fleetone_dashboard/static/src/js/dashboard.esm.js','fleetone_dashboard/static/src/xml/dashboard_templates.xml','fleetone_dashboard/static/src/scss/dashboard.scss'):
        if rel not in assets: fail(f'Dashboard asset missing from manifest: {rel}')

    model_init=(ROOT/'models/__init__.py').read_text(encoding='utf-8')
    for name in ('dashboard_workspace','dashboard_tile','dashboard_metric_snapshot','dashboard_refresh_run','dashboard_saved_view','tracker_rate_dashboard_bridge','tracker_unit_inherit','res_config_settings','dashboard_report'):
        if f'from . import {name}' not in model_init: fail(f'Model file not loaded: {name}')

    pyfiles=sorted(p for p in ROOT.rglob('*.py') if '__pycache__' not in p.parts)
    xmlfiles=sorted(ROOT.rglob('*.xml')); csvfiles=sorted(ROOT.rglob('*.csv'))
    kinds={}; fields_by=defaultdict(set); methods_by=defaultdict(set); relations={}; unsafe=[]; constraints=0; m2m_relations=[]
    tracker_keys=set(); source_types=set()
    for p in pyfiles:
        text=p.read_text(encoding='utf-8-sig')
        try: tree=ast.parse(text,filename=str(p))
        except SyntaxError as e: fail(f'Python syntax error in {p.relative_to(ROOT)}: {e}')
        if 'models' in p.parts or 'wizards' in p.parts:
            if '_sql_constraints' in text: fail(f'Legacy _sql_constraints is forbidden: {p.relative_to(ROOT)}')
            for token in ('safe_eval(', 'exec(', '__import__('):
                if token in text: fail(f'Arbitrary/dynamic execution token forbidden ({token}) in {p.relative_to(ROOT)}')
        for n in ast.walk(tree):
            if isinstance(n,ast.Call) and call_name(n.func).endswith('models.Constraint'):
                constraints+=1
            if isinstance(n,ast.Call) and call_name(n.func).endswith('fields.Many2many'):
                relation = None
                if len(n.args) >= 2:
                    relation = lit(n.args[1])
                for kw in n.keywords:
                    if kw.arg == 'relation':
                        relation = lit(kw.value)
                if isinstance(relation, str) and relation:
                    m2m_relations.append((p.relative_to(ROOT).as_posix(), relation))
        for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
            a=assigns(cls); name=lit(a.get('_name')); inh=lit(a.get('_inherit'))
            bases=[call_name(b) for b in cls.bases]
            orm=[b for b in bases if b in {'models.Model','models.TransientModel','models.AbstractModel'}]
            if orm and len(bases)>1: unsafe.append((p.relative_to(ROOT).as_posix(),cls.name,bases))
            targets=[]
            if isinstance(name,str):
                targets=[name]; kinds[name]='transient' if 'models.TransientModel' in bases else ('abstract' if 'models.AbstractModel' in bases else 'persistent')
            elif isinstance(inh,str): targets=[inh]; kinds.setdefault(inh,'extension')
            for item in cls.body:
                if isinstance(item,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    for t in targets: methods_by[t].add(item.name)
                    if '_prepare_dashboard_bridge_payload'==item.name: tracker_keys |= method_return_dict_keys(item)
                if isinstance(item,(ast.Assign,ast.AnnAssign)):
                    targets_nodes=item.targets if isinstance(item,ast.Assign) else [item.target]
                    val=item.value
                    if isinstance(val,ast.Call) and call_name(val.func).startswith('fields.'):
                        field_kind = call_name(val.func).split('.')[-1]
                        comodel = lit(val.args[0]) if val.args else None
                        for tn in targets_nodes:
                            if isinstance(tn,ast.Name):
                                for t in targets:
                                    fields_by[t].add(tn.id)
                                    if field_kind in {'One2many','Many2many'} and isinstance(comodel, str):
                                        relations[(t, tn.id)] = comodel
            if name=='fleetone.dashboard.tile':
                # Extract fixed source selection literals from module-level constant separately below.
                pass
        if p.name=='dashboard_tile.py':
            for n in tree.body:
                if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SOURCE_SELECTION' for t in n.targets):
                    vals=lit(n.value) or []
                    source_types={x[0] for x in vals if isinstance(x,(list,tuple)) and x}
    if unsafe: fail(f'Unsafe ORM multiple inheritance: {unsafe[0]}')
    for model_name, kind in kinds.items():
        if kind == 'persistent':
            table_name = model_name.replace('.', '_')
            if len(table_name.encode('utf-8')) > 63:
                fail(f'Potential PostgreSQL model table identifier >63 bytes: {table_name}')
    for rel_file, relation in m2m_relations:
        if len(relation.encode('utf-8')) > 63:
            fail(f'Potential PostgreSQL Many2many identifier >63 bytes: {relation} ({rel_file})')
    if OWNED - {m for m,k in kinds.items() if k=='persistent'}: fail(f'Owned persistent model loss: {sorted(OWNED - {m for m,k in kinds.items() if k=="persistent"})}')
    unexpected_persistent={m for m,k in kinds.items() if k=='persistent'}-OWNED
    if unexpected_persistent: fail(f'Dashboard must not redefine predecessor model ownership: {sorted(unexpected_persistent)}')
    if TRANSIENT - {m for m,k in kinds.items() if k=='transient'}: fail(f'Transient model loss: {sorted(TRANSIENT - {m for m,k in kinds.items() if k=="transient"})}')
    if EXTENSIONS - set(kinds): fail(f'Extension model loss: {sorted(EXTENSIONS-set(kinds))}')
    if TRACKER_KEYS - tracker_keys: fail(f'Tracker Dashboard payload key loss: {sorted(TRACKER_KEYS-tracker_keys)}')
    if BRIDGE_FIELDS - fields_by['fleetone.tracker.rate.dashboard.bridge']: fail(f'Original Tracker Dashboard bridge field loss: {sorted(BRIDGE_FIELDS-fields_by["fleetone.tracker.rate.dashboard.bridge"])}')
    if BRIDGE_METHODS - methods_by['fleetone.tracker.rate.dashboard.bridge']: fail(f'Original Tracker Dashboard bridge method loss: {sorted(BRIDGE_METHODS-methods_by["fleetone.tracker.rate.dashboard.bridge"])}')
    if source_types != SOURCE_TYPES: fail(f'Dashboard fixed source selection mismatch: missing={sorted(SOURCE_TYPES-source_types)} extra={sorted(source_types-SOURCE_TYPES)}')
    if 'source_model = fields.' in (ROOT/'models/dashboard_tile.py').read_text(): fail('Arbitrary source_model configuration is forbidden on Dashboard Tile')

    # CSV and historical ACL.
    csv_ids=set()
    for p in csvfiles:
        with p.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        for row in rows:
            if row.get('id'): csv_ids.add(row['id'])
    if 'access_fleetone_dashboard_fleetone_dashboard' not in csv_ids: fail('Historical Dashboard ACL XML ID is missing')

    # XML parse / IDs / Odoo 19 view rules.
    xml_ids=[]; view_coverage=defaultdict(set); object_buttons=0; inline_containers=0; inline_fields=0; inline_buttons=0
    for p in xmlfiles:
        try: root=ET.parse(p).getroot()
        except ET.ParseError as e: fail(f'XML parse error in {p.relative_to(ROOT)}: {e}')
        for el in root.iter():
            if el.tag=='tree': fail(f'Odoo 19 <tree> tag is forbidden: {p.relative_to(ROOT)}')
            if el.tag=='button' and el.attrib.get('type')=='object': object_buttons+=1
            if el.get('id'): xml_ids.append(el.get('id'))
            if el.tag=='group' and el.attrib and any(k not in {'name'} for k in el.attrib):
                # Only enforce plain groups inside Search views below; form groups may have string/invisible.
                pass
        for rec in root.findall('.//record'):
            if rec.attrib.get('model')!='ir.ui.view': continue
            model_node=rec.find("field[@name='model']"); arch=rec.find("field[@name='arch']")
            if model_node is None or arch is None: continue
            model=(model_node.text or '').strip()
            child=next((x for x in list(arch) if isinstance(x.tag,str)),None)
            if child is None: continue
            tag=child.tag
            if tag in {'search','list','form','graph','pivot','kanban','calendar'}: view_coverage[model].add(tag)
            if tag=='search':
                for g in child.findall('.//group'):
                    if g.attrib: fail(f'Odoo 19 Search <group> must be plain: {p.relative_to(ROOT)} attrs={g.attrib}')
            if model in OWNED and tag == 'form':
                implicit_fields = {'id','display_name','create_uid','create_date','write_uid','write_date'}
                for outer in child.findall('.//field'):
                    field_name = outer.attrib.get('name')
                    comodel = relations.get((model, field_name))
                    if not comodel:
                        continue
                    nested = next((n for n in list(outer) if n.tag in {'list','form'}), None)
                    if nested is None:
                        continue
                    inline_containers += 1
                    allowed = fields_by.get(comodel, set()) | implicit_fields
                    for nested_field in nested.findall('.//field'):
                        child_name = nested_field.attrib.get('name')
                        inline_fields += 1
                        if child_name and child_name not in allowed:
                            fail(f'Unknown inline child field {child_name} for {comodel} in {p.relative_to(ROOT)}')
                    for button in nested.findall('.//button'):
                        if button.attrib.get('type') != 'object':
                            continue
                        inline_buttons += 1
                        method = button.attrib.get('name')
                        if method and method not in methods_by.get(comodel, set()):
                            fail(f'Unknown inline child object method {method} for {comodel} in {p.relative_to(ROOT)}')
    dup={x for x in xml_ids if xml_ids.count(x)>1}
    if dup: fail(f'Duplicate XML ID(s): {sorted(dup)}')
    for model in OWNED:
        missing={'search','list','form'}-view_coverage[model]
        if missing: fail(f'Dedicated view coverage missing for {model}: {sorted(missing)}')

    client=(ROOT/'views/dashboard_client_action.xml').read_text(encoding='utf-8')
    js=(ROOT/'static/src/js/dashboard.esm.js').read_text(encoding='utf-8')
    common=(ROOT/'models/common.py').read_text(encoding='utf-8')
    if 'fleetone_dashboard.enterprise_dashboard' not in client or 'fleetone_dashboard.enterprise_dashboard' not in js: fail('Dashboard OWL client-action tag contract missing')
    if 'registry.category("actions").add' not in js: fail('Dashboard OWL action registration missing')
    source_match = re.search(r'def source_action\(.*?\n(?=def |\Z)', common, re.S)
    if not source_match or '.sudo(' in source_match.group(0): fail('Dashboard drill-down must remain non-sudo')
    if 'get_dashboard_payload' not in (ROOT/'models/dashboard_workspace.py').read_text(): fail('Dashboard aggregate service missing')
    if '_cron_refresh_dashboards' not in (ROOT/'models/dashboard_workspace.py').read_text(): fail('Dashboard scheduled refresh consumer missing')

    # Seed count and test count.
    seed=ET.parse(ROOT/'data/fleetone_dashboard_default_workspaces.xml').getroot()
    tile_seed=sum(1 for r in seed.findall('.//record') if r.attrib.get('model')=='fleetone.dashboard.tile')
    if tile_seed < 20: fail(f'Enterprise default tile catalog incomplete: {tile_seed}')
    test_count=0
    for p in ROOT.rglob('test_*.py'):
        t=ast.parse(p.read_text(encoding='utf-8'))
        test_count += sum(1 for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_'))
    if test_count < 60: fail(f'Prepared Odoo test method count too low: {test_count}')

    print('FLEETONE_DASHBOARD_SOURCE_STATIC_VALIDATION')
    print(f'VERSION: {VERSION}')
    print('SOURCE_STATIC_VALIDATION: PASS')
    print(f'PYTHON_FILES_CHECKED: {len(pyfiles)}')
    print(f'XML_FILES_CHECKED: {len(xmlfiles)}')
    print(f'CSV_FILES_CHECKED: {len(csvfiles)}')
    print(f'OWNED_PERSISTENT_MODELS: {len(OWNED)}')
    print(f'OWNED_TRANSIENT_MODELS: {len(TRANSIENT)}')
    print(f'PREDECESSOR_EXTENSIONS: {len(EXTENSIONS)}')
    print(f'DASHBOARD_SOURCE_TYPES: {len(SOURCE_TYPES)}')
    print(f'DEFAULT_TILE_CATALOG: {tile_seed}')
    print(f'SEARCH_VIEW_MODELS: {sum(1 for m in OWNED if "search" in view_coverage[m])}/{len(OWNED)}')
    print(f'LIST_VIEW_MODELS: {sum(1 for m in OWNED if "list" in view_coverage[m])}/{len(OWNED)}')
    print(f'FORM_VIEW_MODELS: {sum(1 for m in OWNED if "form" in view_coverage[m])}/{len(OWNED)}')
    print(f'ODOO19_CONSTRAINTS_CHECKED: {constraints}')
    print(f'MANY2MANY_RELATIONS_CHECKED: {len(m2m_relations)}')
    print('POSTGRES_IDENTIFIER_SAFETY: PASS')
    print(f'OBJECT_BUTTONS_CHECKED: {object_buttons}')
    print(f'INLINE_RELATION_CONTAINERS_CHECKED: {inline_containers}')
    print(f'INLINE_RELATION_FIELDS_CHECKED: {inline_fields}')
    print(f'INLINE_RELATION_BUTTONS_CHECKED: {inline_buttons}')
    print(f'XML_IDS: {len(xml_ids)}')
    print(f'TEST_METHOD_COUNT: {test_count}')
    print('TRACKER_UNIT_DASHBOARD_PAYLOAD_KEYS_PRESERVED: 8/8')
    print('TRACKER_RATE_DASHBOARD_ORIGINAL_FIELDS_PRESERVED: 12/12')
    print('TRACKER_RATE_DASHBOARD_ORIGINAL_METHODS_PRESERVED: 2/2')
    print('HISTORICAL_ACL_XMLID_PRESERVED: YES')
    print('ARBITRARY_DYNAMIC_DASHBOARD_EXECUTION: FORBIDDEN/PASS')
    print('OWL_CLIENT_ACTION_CONTRACT: PASS')
    print('NON_SUDO_DRILLDOWN_GUARD: PASS')
    print('LATER_ADDON_DEPENDENCIES: 0')
    print('CORE247_DEPENDENCY: 0')
    print('SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES')
    print('WINDOWS_ODOO_INSTALL_VALIDATED: NO')
    print('WINDOWS_ODOO_UPGRADE_VALIDATED: NO')
    print('ODOO_TESTS_EXECUTED: NO')
    print('MOVE_READY: NOT_YET_CLAIMED')

if __name__=='__main__':
    try: main()
    except Fail as e:
        print(f'FAIL: {e}',file=sys.stderr); sys.exit(1)
