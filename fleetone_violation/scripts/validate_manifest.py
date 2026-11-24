#!/usr/bin/env python3
"""Deterministic source-only Hard Gate for fleetone_violation. Does not import Odoo."""
from __future__ import annotations
import ast, csv, re, sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
VERSION="19.0.2.0.1"
ORDER=[
"fleetone_base","fleetone_security","fleetone_vendor","fleetone_cost","fleetone_vehicle","fleetone_component","fleetone_driver","fleetone_license_cert","fleetone_license","fleetone_documents","fleetone_tracker","fleetone_meter","fleetone_inventory","fleetone_fluid","fleetone_fuel","fleetone_transfer","fleetone_supplies","fleetone_purchase","fleetone_tire","fleetone_pm","fleetone_tickler","fleetone_repair","fleetone_workshop","fleetone_maintenance_history","fleetone_recall","fleetone_assignment","fleetone_trip","fleetone_payroll_time","fleetone_violation","fleetone_tool_inventory","fleetone_tool","fleetone_contract","fleetone_insurance","fleetone_compliance","fleetone_alerts","fleetone_reporting","fleetone_dashboard","fleetone_integration","fleetone_mobile","fleetone_ai_predictive"]
LATER=set(ORDER[29:])
REQUIRED_SEARCH={
"fleetone.violation.category","fleetone.violation.code","fleetone.violation.stage","fleetone.driver.violation","fleetone.driver.violation.line","fleetone.violation.appeal","fleetone.violation.settlement","fleetone.violation.point.ledger","fleetone.violation.event"}
EVENT_FIELDS={"active","company_id","currency_id","driver_id","line_ids","name","notes","state","total_cost","vehicle_id","violation_date"}
EVENT_METHODS={"_compute_total_cost","_onchange_driver_id","action_cancel","action_close","action_confirm","action_mark_paid","action_reset_to_draft","create"}
LINE_FIELDS={"active","company_id","cost","currency_id","driver_id","is_paid","is_payroll_deduct","note","violation_code_id","violation_id"}
LINE_METHODS={"_check_company_consistency","_check_cost"}
REQUIRED_MODELS=REQUIRED_SEARCH|{
"fleetone.violation.appeal.wizard","fleetone.violation.settle.wizard","fleetone.violation.bulk.action.wizard","fleetone.violation.reassign.wizard"}
ERRORS=[]

def fail(msg): ERRORS.append(msg)
def lit(node):
    try:return ast.literal_eval(node)
    except Exception:return None

def class_assigns(cls):
    out={}
    for item in cls.body:
        if isinstance(item,ast.Assign):
            for target in item.targets:
                if isinstance(target,ast.Name): out[target.id]=item.value
        elif isinstance(item,ast.AnnAssign) and isinstance(item.target,ast.Name): out[item.target.id]=item.value
    return out

def call_name(node):
    if not isinstance(node,ast.Call): return ""
    f=node.func
    if isinstance(f,ast.Attribute):
        parts=[f.attr];v=f.value
        while isinstance(v,ast.Attribute): parts.append(v.attr);v=v.value
        if isinstance(v,ast.Name):parts.append(v.id)
        return ".".join(reversed(parts))
    return f.id if isinstance(f,ast.Name) else ""

# Artifact/basename hard gate.
for p in ROOT.rglob('*'):
    if any(part=='__pycache__' for part in p.parts): fail(f"Generated cache present: {p.relative_to(ROOT)}")
    if p.is_file() and p.name[:1].isdigit(): fail(f"Digit-prefixed backup artifact is forbidden: {p.relative_to(ROOT)}")
    if p.suffix in {'.pyc','.pyo','.bak','.tmp'}: fail(f"Generated/backup artifact present: {p.relative_to(ROOT)}")
if (ROOT/'controllers').exists(): fail('Controller package is forbidden: no proven public/portal API is owned by addon #29')

# Manifest/dependency/load-order gate.
try: manifest=ast.literal_eval(ast.parse((ROOT/'__manifest__.py').read_text()).body[0].value)
except Exception as exc: fail(f"Manifest parse failed: {exc}");manifest={}
if manifest.get('version')!=VERSION: fail(f"Manifest version must be {VERSION}")
if manifest.get('installable') is not True: fail('Manifest installable must be True')
if manifest.get('application') is not False: fail('Manifest application must remain False')
deps=set(manifest.get('depends',[]))
for dep in deps:
    if dep in LATER: fail(f"Later FleetOne dependency forbidden for addon #29: {dep}")
    if dep.startswith('core247'): fail(f"Core247 dependency forbidden: {dep}")
for rel in manifest.get('data',[]):
    if not (ROOT/rel).is_file(): fail(f"Manifest data file missing: {rel}")
security_positions=[i for i,x in enumerate(manifest.get('data',[])) if x.startswith('security/')]
view_positions=[i for i,x in enumerate(manifest.get('data',[])) if x.startswith(('views/','wizards/','report/'))]
if security_positions and view_positions and max(security_positions)>min(view_positions): fail('Security must load before views/actions/reports')

py_files=sorted(p for p in ROOT.rglob('*.py') if '__pycache__' not in p.parts)
models_owned=set();model_fields={};model_relations={};model_methods={};constraints=0;m2m=[];db_identifiers=[];test_methods=0
for p in py_files:
    text=p.read_text(encoding='utf-8-sig'); is_validator=(p.resolve()==Path(__file__).resolve() or p.parent.name=='scripts')
    if not is_validator:
        if '_sql_constraints' in text: fail(f"Legacy _sql_constraints is forbidden: {p.relative_to(ROOT)}")
        if re.search(r'\b(core247_|core247\.)',text,re.I): fail(f"Core247 executable reference: {p.relative_to(ROOT)}")
        for later in LATER:
            if later in text: fail(f"Later-addon executable reference {later}: {p.relative_to(ROOT)}")
    try: tree=ast.parse(text,filename=str(p))
    except SyntaxError as exc: fail(f"Python syntax error {p.relative_to(ROOT)}:{exc}");continue
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name.startswith('test_'): test_methods+=1
    for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
        orm_bases=[b for b in cls.bases if (isinstance(b,ast.Attribute) and isinstance(b.value,ast.Name) and b.value.id=='models') or (isinstance(b,ast.Name) and b.id in {'Model','TransientModel','AbstractModel'})]
        if len(orm_bases)>1: fail(f"Unsafe ORM multiple inheritance in {p.relative_to(ROOT)}:{cls.name}")
        assigns=class_assigns(cls);name=lit(assigns.get('_name'))
        if isinstance(name,str):
            models_owned.add(name);table=name.replace('.','_');db_identifiers.append(('table',table))
            fields=set();relations={}
            for attr,val in assigns.items():
                cname=call_name(val)
                if cname.startswith('fields.'):
                    fields.add(attr)
                    if cname in {'fields.One2many','fields.Many2many'} and isinstance(val,ast.Call) and val.args:
                        relations[attr]=lit(val.args[0])
                    if cname=='fields.Many2many':
                        relation=lit(val.args[1]) if len(val.args)>1 else None
                        if not relation: fail(f"Many2many requires explicit short relation: {p.relative_to(ROOT)}:{cls.name}.{attr}")
                        else: m2m.append(relation);db_identifiers.append(('m2m',relation))
                if cname=='models.Constraint':
                    constraints+=1
                    combined=f"{table}_{attr.lstrip('_')}";db_identifiers.append(('constraint',combined))
            model_fields[name]=fields;model_relations[name]=relations
            model_methods[name]={n.name for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
        else:
            for attr,val in assigns.items():
                if call_name(val)=='models.Constraint': constraints+=1;db_identifiers.append(('constraint_attr',attr.lstrip('_')))

missing_models=REQUIRED_MODELS-models_owned
if missing_models: fail(f"Required owned models missing: {sorted(missing_models)}")
missing=EVENT_FIELDS-model_fields.get('fleetone.driver.violation',set())
if missing: fail(f"Driver #7 violation handoff fields missing: {sorted(missing)}")
missing=EVENT_METHODS-model_methods.get('fleetone.driver.violation',set())
if missing: fail(f"Driver #7 violation handoff methods missing: {sorted(missing)}")
missing=LINE_FIELDS-model_fields.get('fleetone.driver.violation.line',set())
if missing: fail(f"Driver #7 violation-line handoff fields missing: {sorted(missing)}")
missing=LINE_METHODS-model_methods.get('fleetone.driver.violation.line',set())
if missing: fail(f"Driver #7 violation-line handoff methods missing: {sorted(missing)}")
for kind,name in db_identifiers:
    if len(name.encode())>63: fail(f"PostgreSQL identifier >63 bytes ({kind}): {name}")

# Tracker bridge exact active-source contract.
bridge=(ROOT/'models/tracker_unit_inherit.py').read_text(encoding='utf-8')
for token in ['def _prepare_violation_bridge_payload','"tracker_unit_id"','"vehicle_id"','"company_id"','"status"','"current_location_id"','"current_location_type"','"current_partner_id"']:
    if token not in bridge: fail(f"Tracker Violation bridge contract missing token: {token}")

# Fail closed against architecture simplification.
main=(ROOT/'models/driver_violation.py').read_text(encoding='utf-8')
for token in ['action_submit_review','action_open_appeal_wizard','action_open_settle_wizard','action_resolve_operational_context','_post_assessment_points','_post_fine_waiver','Violation operational identity is locked after confirmation.', 'Payroll Deduct Reference']:
    if token not in main: fail(f"Enterprise Violation behavior missing token: {token}")
if 'account.move' in '\n'.join(p.read_text(encoding='utf-8-sig') for p in py_files if p.resolve()!=Path(__file__).resolve()): fail('Violation must not own accounting posting or account.move integration')

xml_files=sorted(ROOT.rglob('*.xml'));xml_ids=[];search_models=set();inline_checked=0;inline_fields=0
for p in xml_files:
    text=p.read_text(encoding='utf-8-sig')
    if '<tree' in text or '</tree>' in text: fail(f"Legacy tree view remains: {p.relative_to(ROOT)}")
    if re.search(r'\battrs\s*=',text): fail(f"Legacy attrs= remains: {p.relative_to(ROOT)}")
    if re.search(r'\bstates\s*=',text): fail(f"Legacy states= remains: {p.relative_to(ROOT)}")
    if re.search(r'<field\s+name="target">inline</field>',text): fail(f"Invalid Odoo 19 act_window target inline: {p.relative_to(ROOT)}")
    try: root=ET.fromstring(text)
    except ET.ParseError as exc: fail(f"XML parse error {p.relative_to(ROOT)}:{exc}");continue
    for rec in root.findall('.//record'):
        rid=rec.get('id')
        if rid: xml_ids.append(rid)
        if rec.get('model')!='ir.ui.view': continue
        model_node=rec.find("field[@name='model']");arch_node=rec.find("field[@name='arch']")
        model=(model_node.text or '').strip() if model_node is not None else ''
        if arch_node is None or not list(arch_node): continue
        arch=list(arch_node)[0]
        if arch.tag=='search':
            search_models.add(model)
            for grp in arch.findall('.//group'):
                bad=set(grp.attrib)-{'invisible'}
                if bad: fail(f"Odoo 19 search <group> invalid attrs {sorted(bad)}: {p.relative_to(ROOT)} model={model}")
        if model in model_fields and rec.find("field[@name='inherit_id']") is None:
            known=model_fields[model];nested=set()
            for parent in arch.findall('.//field'):
                fname=parent.get('name');child=model_relations.get(model,{}).get(fname)
                if not child or child not in model_fields: continue
                for container in [x for x in list(parent) if x.tag in {'list','form','kanban'}]:
                    inline_checked+=1
                    for cf in container.findall('.//field'):
                        nested.add(id(cf));inline_fields+=1;cfn=cf.get('name')
                        if cfn and cfn not in model_fields[child]: fail(f"Inline relational child field '{cfn}' does not exist on '{child}': {p.relative_to(ROOT)}")
            for fld in arch.findall('.//field'):
                if id(fld) in nested: continue
                fname=fld.get('name')
                if fname and fname not in known and fname not in {'message_follower_ids','activity_ids','message_ids','id','create_date','write_date','create_uid','write_uid','__last_update'}:
                    fail(f"View field not found on owned model {model}: {fname} in {p.relative_to(ROOT)}")
if len(xml_ids)!=len(set(xml_ids)):
    dups=sorted({x for x in xml_ids if xml_ids.count(x)>1});fail(f"Duplicate XML IDs: {dups}")
missing_search=REQUIRED_SEARCH-search_models
if missing_search: fail(f"Required search views missing: {sorted(missing_search)}")

csv_files=sorted(ROOT.rglob('*.csv'));acl_ids=[];acl_rows=0
for p in csv_files:
    try:
        with p.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
        if p.name=='ir.model.access.csv': acl_ids.extend(r.get('id','') for r in rows);acl_rows+=len(rows)
    except Exception as exc: fail(f"CSV parse failed {p.relative_to(ROOT)}:{exc}")
if 'access_fleetone_violation_fleetone_violation' not in acl_ids: fail('Historical Violation ACL XML ID lost')

required_docs=[
'README.md','CHANGELOG.md','SECURITY.md','CODEX_REPORT.md','docs/FLEETONE_VIOLATION_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md','docs/FLEETONE_VIOLATION_FULL_STRUCTURAL_INVENTORY.md','docs/FLEETONE_VIOLATION_FEATURE_PRESERVATION_MATRIX.md','docs/FLEETONE_VIOLATION_FLEETWISE_PARITY_MATRIX.md','docs/FLEETONE_VIOLATION_UI_UX_MATRIX.md','docs/FLEETONE_VIOLATION_SECURITY_MATRIX.md','docs/FLEETONE_VIOLATION_MODEL_OWNERSHIP.md','docs/FLEETONE_VIOLATION_PREDECESSOR_INTEGRATION_MATRIX.md','docs/FLEETONE_VIOLATION_DOWNSTREAM_CONTRACTS.md','docs/FLEETONE_VIOLATION_RUNTIME_TESTING.md','docs/FLEETONE_VIOLATION_ENTERPRISE_COMPLETENESS_MATRIX.md']
for rel in required_docs:
    if not (ROOT/rel).is_file(): fail(f"Required documentation missing: {rel}")
if test_methods<40: fail(f"Enterprise runtime test-method floor not met: {test_methods} < 40")

if ERRORS:
    print('SOURCE_STATIC_VALIDATION: FAIL')
    for e in ERRORS: print('FAIL:',e)
    raise SystemExit(1)
print('SOURCE_STATIC_VALIDATION: PASS')
print('VERSION:',VERSION)
print(f'PYTHON_FILES_CHECKED: {len(py_files)}')
print(f'XML_FILES_CHECKED: {len(xml_files)}')
print(f'CSV_FILES_CHECKED: {len(csv_files)}')
print(f'MODELS_OWNED: {len(models_owned)}')
print(f'PERSISTENT_SEARCH_MODELS: {len(search_models & REQUIRED_SEARCH)}')
print('DRIVER_VIOLATION_HANDOFF_FIELDS: PASS (11/11)')
print('DRIVER_VIOLATION_HANDOFF_METHODS: PASS (8/8)')
print('DRIVER_VIOLATION_LINE_HANDOFF_FIELDS: PASS (10/10)')
print('DRIVER_VIOLATION_LINE_HANDOFF_METHODS: PASS (2/2)')
print('TRACKER_VIOLATION_BRIDGE_PRESERVED: YES')
print(f'ODOO19_CONSTRAINTS_CHECKED: {constraints}')
print(f'MANY2MANY_RELATIONS_CHECKED: {len(m2m)}')
print(f'INLINE_RELATION_CONTAINERS_CHECKED: {inline_checked}')
print(f'INLINE_RELATION_FIELDS_CHECKED: {inline_fields}')
print('POSTGRES_IDENTIFIER_LIMIT_BYTES: 63')
print('LEGACY_SQL_CONSTRAINTS_REMAINING: 0')
print('BACKUP_BASENAME_FILES: 0')
print('LATER_ADDON_DEPENDENCIES: 0')
print('CORE247_DEPENDENCY: 0')
print('PUBLIC_CONTROLLERS: 0')
print(f'XML_IDS: {len(xml_ids)}')
print(f'ACL_ROWS: {acl_rows}')
print(f'TEST_METHOD_COUNT: {test_methods}')
print('HISTORICAL_VIOLATION_ACL_ID_PRESERVED: YES')
print('SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES')
