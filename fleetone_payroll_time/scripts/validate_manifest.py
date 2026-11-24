#!/usr/bin/env python3
"""Source-only hard gate for fleetone_payroll_time. Does not import Odoo."""
from __future__ import annotations
import ast, csv, re, sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
VERSION="19.0.2.3.0"
ORDER=[
"fleetone_base","fleetone_security","fleetone_vendor","fleetone_cost","fleetone_vehicle","fleetone_component","fleetone_driver","fleetone_license_cert","fleetone_license","fleetone_documents","fleetone_tracker","fleetone_meter","fleetone_inventory","fleetone_fluid","fleetone_fuel","fleetone_transfer","fleetone_supplies","fleetone_purchase","fleetone_tire","fleetone_pm","fleetone_tickler","fleetone_repair","fleetone_workshop","fleetone_maintenance_history","fleetone_recall","fleetone_assignment","fleetone_trip","fleetone_payroll_time","fleetone_violation","fleetone_tool_inventory","fleetone_tool","fleetone_contract","fleetone_insurance","fleetone_compliance","fleetone_alerts","fleetone_reporting","fleetone_dashboard","fleetone_integration","fleetone_mobile","fleetone_ai_predictive"]
LATER=set(ORDER[28:])
REQUIRED_SEARCH={"fleetone.payroll.period","fleetone.payroll.time.line","fleetone.driver.time","fleetone.payroll.reason","fleetone.payroll.productivity","fleetone.payroll.event"}
DRIVER_TIME_FIELDS={"active","company_id","date","description","display_name","driver_id","duration_mode","employee_id","end_datetime","hours","name","notes","start_datetime","state","time_type"}
DRIVER_TIME_METHODS={"_check_company_consistency","_check_hours_and_range","_compute_display_name","_onchange_driver_set_employee","_onchange_duration_mode","_onchange_range_compute_hours","action_approve","action_cancel","action_confirm","action_reset_to_draft","create","write"}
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
    if isinstance(node,ast.Call):
        f=node.func
        if isinstance(f,ast.Attribute):
            parts=[f.attr]; v=f.value
            while isinstance(v,ast.Attribute): parts.append(v.attr);v=v.value
            if isinstance(v,ast.Name): parts.append(v.id)
            return ".".join(reversed(parts))
        if isinstance(f,ast.Name): return f.id
    return ""

# Basename / generated artifact gate.
for p in ROOT.rglob('*'):
    if any(part=='__pycache__' for part in p.parts): fail(f"Generated cache present: {p.relative_to(ROOT)}")
    if p.is_file() and p.name[:1].isdigit(): fail(f"Digit-prefixed backup basename present: {p.relative_to(ROOT)}")
    if p.suffix in {'.pyc','.pyo'}: fail(f"Bytecode present: {p.relative_to(ROOT)}")

# Manifest gate.
manifest_path=ROOT/'__manifest__.py'
try: manifest=ast.literal_eval(ast.parse(manifest_path.read_text(encoding='utf-8')).body[0].value)
except Exception as exc: fail(f"Manifest parse failed: {exc}"); manifest={}
if manifest.get('version')!=VERSION: fail(f"Manifest version must be {VERSION}")
if manifest.get('installable') is not True: fail('Manifest installable must be True')
deps=set(manifest.get('depends',[]))
for dep in deps:
    if dep in LATER: fail(f"Later addon dependency forbidden: {dep}")
    if dep.startswith('core247'): fail(f"Core247 dependency forbidden: {dep}")
for rel in manifest.get('data',[]):
    if not (ROOT/rel).is_file(): fail(f"Manifest data file missing: {rel}")

py_files=sorted(p for p in ROOT.rglob('*.py') if '__pycache__' not in p.parts)
model_fields={}; model_relations={}; models_owned=set(); constraints=0; db_identifiers=[]; m2m=[]
driver_time_fields=set(); driver_time_methods=set(); test_methods=0
for p in py_files:
    text=p.read_text(encoding='utf-8-sig')
    is_validator = p.resolve() == Path(__file__).resolve()
    # The validator necessarily contains the strings it is looking for (the legacy
    # constraint name, Core247 pattern, and the full addon order). Do not treat its
    # own rule definitions as executable product references.
    if not is_validator:
        if '_sql_constraints' in text: fail(f"Legacy _sql_constraints remains: {p.relative_to(ROOT)}")
        if re.search(r'\b(core247_|core247\.)', text, re.I): fail(f"Core247 executable reference: {p.relative_to(ROOT)}")
        for later in LATER:
            if later in text: fail(f"Later-addon executable reference {later}: {p.relative_to(ROOT)}")
    try: tree=ast.parse(text,filename=str(p))
    except SyntaxError as exc: fail(f"Python syntax error {p.relative_to(ROOT)}:{exc}");continue
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name.startswith('test_'): test_methods+=1
    for cls in [n for n in tree.body if isinstance(n,ast.ClassDef)]:
        # Hard Gate 11: no Python multiple ORM bases.
        orm_bases=[b for b in cls.bases if (isinstance(b,ast.Attribute) and isinstance(b.value,ast.Name) and b.value.id=='models') or (isinstance(b,ast.Name) and b.id in {'Model','TransientModel','AbstractModel'})]
        if len(orm_bases)>1: fail(f"Unsafe Python ORM multiple bases in {p.relative_to(ROOT)}:{cls.name}")
        assigns=class_assigns(cls); name=lit(assigns.get('_name')); inherit=lit(assigns.get('_inherit'))
        if isinstance(name,str):
            models_owned.add(name); db_identifiers.append(('table',name.replace('.','_')))
            fields=set(); relations={}
            for attr,val in assigns.items():
                cname=call_name(val)
                if cname.startswith('fields.'):
                    fields.add(attr)
                    if cname in {'fields.One2many','fields.Many2many'} and isinstance(val,ast.Call) and val.args:
                        comodel=lit(val.args[0]); relations[attr]=comodel
                    if cname=='fields.Many2many' and isinstance(val,ast.Call):
                        relation=lit(val.args[1]) if len(val.args)>1 else None
                        if not relation: fail(f"Many2many must use explicit relation: {p.relative_to(ROOT)}:{cls.name}.{attr}")
                        else: m2m.append(relation);db_identifiers.append(('m2m',relation))
                if cname=='models.Constraint':
                    constraints+=1; db_identifiers.append(('constraint_attr',attr.lstrip('_')))
            model_fields[name]=fields; model_relations[name]=relations
            if name=='fleetone.driver.time':
                driver_time_fields=fields;driver_time_methods={n.name for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
        # Constraints on extension/owned class too.
        for attr,val in assigns.items():
            if call_name(val)=='models.Constraint':
                constraints+=1;db_identifiers.append(('constraint_attr',attr.lstrip('_')))

missing=DRIVER_TIME_FIELDS-driver_time_fields
if missing: fail(f"Driver Time handoff fields missing: {sorted(missing)}")
missing=DRIVER_TIME_METHODS-driver_time_methods
if missing: fail(f"Driver Time handoff methods missing: {sorted(missing)}")

# PostgreSQL identifier safety.
for kind,name in db_identifiers:
    if len(name.encode())>63: fail(f"PostgreSQL identifier >63 bytes ({kind}): {name}")

# XML gates / search coverage / owned-view field validation.
xml_files=sorted(ROOT.rglob('*.xml')); xml_ids=[]; search_models=set(); inline_checked=0; inline_fields=0
for p in xml_files:
    text=p.read_text(encoding='utf-8-sig')
    if '<tree' in text or '</tree>' in text: fail(f"Legacy tree view remains: {p.relative_to(ROOT)}")
    if re.search(r'\battrs\s*=',text): fail(f"Legacy attrs= remains: {p.relative_to(ROOT)}")
    if re.search(r'\bstates\s*=',text): fail(f"Legacy states= remains: {p.relative_to(ROOT)}")
    try: root=ET.fromstring(text)
    except ET.ParseError as exc: fail(f"XML parse error {p.relative_to(ROOT)}:{exc}");continue
    for rec in root.findall('.//record'):
        rid=rec.get('id')
        if rid: xml_ids.append(rid)
        if rec.get('model')!='ir.ui.view': continue
        model_node=rec.find("field[@name='model']");arch_node=rec.find("field[@name='arch']")
        model=(model_node.text or '').strip() if model_node is not None else ''
        if arch_node is None: continue
        arch_children=list(arch_node)
        if not arch_children: continue
        arch=arch_children[0]
        if arch.tag=='search':
            search_models.add(model)
            for grp in arch.findall('.//group'):
                bad=set(grp.attrib)-{'invisible'}
                if bad: fail(f"Odoo19 search <group> invalid attrs {sorted(bad)}: {p.relative_to(ROOT)} model {model}")
        # For fully-owned views, validate parent fields against the parent model and
        # inline relational fields against the child comodel.  Do not accidentally
        # validate child columns as if they belonged to the parent (the exact defect
        # family caught during Assignment runtime repair).
        if model in model_fields and rec.find("field[@name='inherit_id']") is None:
            known=model_fields[model]
            nested_child_fields=set()
            for parent_field in arch.findall('.//field'):
                fname=parent_field.get('name'); child=model_relations.get(model,{}).get(fname)
                if not child or child not in model_fields: continue
                inline_lists=[x for x in list(parent_field) if x.tag in {'list','form','kanban'}]
                for container in inline_lists:
                    inline_checked+=1
                    for cf in container.findall('.//field'):
                        nested_child_fields.add(id(cf))
                        inline_fields+=1
                        cfn=cf.get('name')
                        if cfn and cfn not in model_fields[child]:
                            fail(f"Inline relation child field invalid: {model}.{fname}->{child}.{cfn} in {p.relative_to(ROOT)}")
            for fld in arch.findall('.//field'):
                if id(fld) in nested_child_fields:
                    continue
                fname=fld.get('name')
                if fname and fname not in known and fname not in {'message_follower_ids','activity_ids','message_ids'}:
                    if fname not in {'id','create_date','write_date','create_uid','write_uid','__last_update'}:
                        fail(f"View field not found on owned model {model}: {fname} in {p.relative_to(ROOT)}")

if len(xml_ids)!=len(set(xml_ids)):
    dup=sorted({x for x in xml_ids if xml_ids.count(x)>1});fail(f"Duplicate XML IDs: {dup}")
missing_search=REQUIRED_SEARCH-search_models
if missing_search: fail(f"Required search views missing: {sorted(missing_search)}")

# ACL syntax + historical ID preservation.
csv_files=sorted(ROOT.rglob('*.csv')); acl_ids=[]
for p in csv_files:
    try:
        with p.open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        if p.name=='ir.model.access.csv': acl_ids.extend(r.get('id','') for r in rows)
    except Exception as exc: fail(f"CSV parse failed {p.relative_to(ROOT)}:{exc}")
if 'access_fleetone_payroll_time_fleetone_payroll_time' not in acl_ids: fail('Historical Payroll Time ACL XML ID lost')

# Active tracker bridge contract.
bridge=(ROOT/'models/tracker_unit_inherit.py').read_text(encoding='utf-8')
for token in ['def _prepare_payroll_time_bridge_payload','"tracker_unit_id"','"vehicle_id"','"company_id"','"status"','"current_duration_hours"','"current_duration_days"','"current_location_id"']:
    if token not in bridge: fail(f"Tracker payroll bridge contract missing token: {token}")

required_docs=[
'docs/FLEETONE_PAYROLL_TIME_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md','docs/FLEETONE_PAYROLL_TIME_FULL_STRUCTURAL_INVENTORY.md','docs/FLEETONE_PAYROLL_TIME_FEATURE_PRESERVATION_MATRIX.md','docs/FLEETONE_PAYROLL_TIME_FLEETWISE_PARITY_MATRIX.md','docs/FLEETONE_PAYROLL_TIME_UI_UX_MATRIX.md','docs/FLEETONE_PAYROLL_TIME_ENTERPRISE_COMPLETENESS_MATRIX.md','docs/FLEETONE_PAYROLL_TIME_MODEL_OWNERSHIP.md','docs/FLEETONE_PAYROLL_TIME_PREDECESSOR_INTEGRATION_MATRIX.md','docs/FLEETONE_PAYROLL_TIME_RUNTIME_TESTING.md','CODEX_REPORT.md','SECURITY.md','README.md']
for rel in required_docs:
    if not (ROOT/rel).is_file(): fail(f"Required documentation missing: {rel}")
if test_methods<30: fail(f"Enterprise runtime test-method floor not met: {test_methods} < 30")

if ERRORS:
    print('SOURCE_STATIC_VALIDATION: FAIL')
    for e in ERRORS: print('ERROR:',e.rstrip())
    raise SystemExit(1)
print('SOURCE_STATIC_VALIDATION: PASS')
print('VERSION:',VERSION)
print(f'PYTHON_AST_PARSE: PASS ({len(py_files)} files)')
print(f'XML_PARSE: PASS ({len(xml_files)} files)')
print(f'CSV_PARSE: PASS ({len(csv_files)} files)')
print(f'MODELS_OWNED: {len(models_owned)}')
print('DRIVER_TIME_HANDOFF_FIELDS: PASS (15/15 minimum preserved)')
print('DRIVER_TIME_HANDOFF_METHODS: PASS (12/12 preserved)')
print(f'SEARCH_VIEW_MODELS: {len(search_models & REQUIRED_SEARCH)}')
print(f'INLINE_RELATION_CONTAINERS_CHECKED: {inline_checked}')
print(f'INLINE_RELATION_FIELDS_CHECKED: {inline_fields}')
print(f'MANY2MANY_RELATIONS_CHECKED: {len(m2m)}')
print(f'ODOO19_CONSTRAINTS_CHECKED: {constraints}')
print('POSTGRES_IDENTIFIER_LIMIT_BYTES: 63')
print('LEGACY_SQL_CONSTRAINTS_REMAINING: 0')
print('BACKUP_BASENAME_FILES: 0')
print('LATER_ADDON_DEPENDENCIES: 0')
print('CORE247_DEPENDENCY: 0')
print('ODOO19_INVALID_SEARCH_GROUP_ATTRS_REMAINING: 0')
print('UNSAFE_ORM_MULTIPLE_BASES_REMAINING: 0')
print(f'XML_IDS: {len(xml_ids)}')
print(f'TEST_METHOD_COUNT: {test_methods}')
print('TRACKER_PAYROLL_BRIDGE_PRESERVED: YES')
print('HISTORICAL_PAYROLL_ACL_ID_PRESERVED: YES')
print('SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES')

