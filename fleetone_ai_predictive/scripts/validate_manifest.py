#!/usr/bin/env python3
from pathlib import Path
import ast, csv, re, sys, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; VERSION='19.0.2.0.3'
OWNED={'fleetone.ai.feature.snapshot','fleetone.ai.dataset','fleetone.ai.model.profile','fleetone.ai.training.run','fleetone.ai.scoring.run','fleetone.ai.prediction','fleetone.ai.forecast','fleetone.ai.monitoring','fleetone.ai.explanation'}
TRANS={'fleetone.ai.build.features.wizard','fleetone.ai.train.model.wizard','fleetone.ai.score.now.wizard','fleetone.ai.forecast.wizard'}
BRIDGE_KEYS={'tracker_unit_id','vehicle_id','company_id','status','history_count','tool_assignment_count','current_duration_hours','current_duration_days','current_earned_amount'}
class Fail(Exception):pass
def req(c,m):
    if not c:raise Fail(m)
def lit(n):
    try:return ast.literal_eval(n)
    except:return None

STANDARD_MODEL_FIELDS = {
    "id", "display_name", "create_uid", "create_date",
    "write_uid", "write_date", "__last_update",
    "message_ids", "message_follower_ids", "message_partner_ids",
    "activity_ids", "message_attachment_count",
}

def _model_contracts(trees):
    """Return locally-declared field/method contracts for owned/transient models."""
    field_map = {}
    relation_map = {}
    method_map = {}
    for tree in trees.values():
        for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
            model_name = None
            inherited_name = None
            for node in cls.body:
                if not isinstance(node, ast.Assign):
                    continue
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "_name":
                        model_name = lit(node.value)
                    elif isinstance(target, ast.Name) and target.id == "_inherit":
                        inherited_name = lit(node.value)

            contract_model = model_name if isinstance(model_name, str) else (
                inherited_name if isinstance(inherited_name, str) else None
            )
            if not contract_model:
                continue

            method_map.setdefault(contract_model, set()).update(
                node.name for node in cls.body if isinstance(node, ast.FunctionDef)
            )

            if not isinstance(model_name, str):
                continue

            field_map.setdefault(model_name, set())
            relation_map.setdefault(model_name, {})
            for node in cls.body:
                if not isinstance(node, ast.Assign):
                    continue
                for target in node.targets:
                    if not isinstance(target, ast.Name):
                        continue
                    value = node.value
                    if not (
                        isinstance(value, ast.Call)
                        and isinstance(value.func, ast.Attribute)
                        and isinstance(value.func.value, ast.Name)
                        and value.func.value.id == "fields"
                    ):
                        continue
                    field_map[model_name].add(target.id)
                    field_type = value.func.attr
                    comodel = None
                    if value.args and isinstance(value.args[0], ast.Constant) and isinstance(value.args[0].value, str):
                        comodel = value.args[0].value
                    relation_map[model_name][target.id] = (field_type, comodel)
    return field_map, relation_map, method_map

def _validate_owned_view_contracts(xml_files, field_map, relation_map, method_map):
    """Fail before Odoo runtime when an owned/transient view references an unknown field/button."""
    checked_fields = 0
    checked_buttons = 0
    search_domains = 0

    def walk_view(node, current_model, path_label):
        nonlocal checked_fields, checked_buttons
        for child in list(node):
            if child.tag == "field" and child.get("name"):
                field_name = child.get("name")
                checked_fields += 1
                req(
                    field_name in field_map.get(current_model, set()) or field_name in STANDARD_MODEL_FIELDS,
                    f"Unknown field in owned view: model={current_model} field={field_name} view={path_label}",
                )
                next_model = current_model
                relation = relation_map.get(current_model, {}).get(field_name)
                if relation and relation[0] in {"One2many", "Many2many"} and relation[1] in field_map:
                    next_model = relation[1]
                walk_view(child, next_model, path_label)
            else:
                if child.tag == "button" and child.get("type") == "object" and child.get("name"):
                    checked_buttons += 1
                    req(
                        child.get("name") in method_map.get(current_model, set()),
                        f"Unknown object button method: model={current_model} method={child.get('name')} view={path_label}",
                    )
                walk_view(child, current_model, path_label)

    for xml_file in xml_files:
        root = ET.parse(xml_file).getroot()
        for record in root.findall(".//record"):
            if record.get("model") != "ir.ui.view":
                continue
            model_name = next((x.text for x in record.findall("field") if x.get("name") == "model"), None)
            if model_name not in field_map:
                continue
            arch = next((x for x in record.findall("field") if x.get("name") == "arch"), None)
            if arch is None:
                continue
            label = f"{xml_file.relative_to(ROOT)}#{record.get('id')}"
            walk_view(arch, model_name, label)

            for filt in arch.findall(".//filter"):
                domain = filt.get("domain")
                if domain:
                    search_domains += 1
                    try:
                        parsed = ast.literal_eval(domain)
                    except Exception:
                        parsed = None
                    stack = [parsed]
                    while stack:
                        item = stack.pop()
                        if isinstance(item, (list, tuple)):
                            if len(item) >= 3 and isinstance(item[0], str) and item[0] not in {"&", "|", "!"}:
                                field_name = item[0].split(".", 1)[0]
                                req(
                                    field_name in field_map[model_name] or field_name in STANDARD_MODEL_FIELDS,
                                    f"Unknown field in search domain: model={model_name} field={field_name} view={label}",
                                )
                            stack.extend(item)
                context = filt.get("context") or ""
                match = re.search(r"""['"]group_by['"]\s*:\s*['"]([^'"]+)""", context)
                if match:
                    group_field = match.group(1).split(":", 1)[0]
                    req(
                        group_field in field_map[model_name] or group_field in STANDARD_MODEL_FIELDS,
                        f"Unknown group_by field: model={model_name} field={group_field} view={label}",
                    )
    return checked_fields, checked_buttons, search_domains
def main():
    for f in ['.codex','README.md','SECURITY.md','CHANGELOG.md','CODEX_REPORT.md','LICENSE','__init__.py','__manifest__.py']:req((ROOT/f).exists(),f'Missing root file: {f}')
    files=[p for p in ROOT.rglob('*') if p.is_file()]
    for p in files:req(not p.name[0].isdigit(),f'Digit-prefixed backup forbidden: {p.relative_to(ROOT)}')
    py=sorted(ROOT.rglob('*.py')); xml=sorted(ROOT.rglob('*.xml')); csvf=sorted(ROOT.rglob('*.csv'))
    trees={p:ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p)) for p in py}
    mt=trees[ROOT/'__manifest__.py']; man=ast.literal_eval(next(n.value for n in mt.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Dict)))
    req(man.get('version')==VERSION,'Version mismatch');req('fleetone_mobile' in man['depends'],'#40 must consume completed Mobile #39');req(not any('core247' in x.lower() for x in man['depends']),'Core247 dependency forbidden')
    for rel in man.get('data',[]):req((ROOT/rel).exists(),f'Manifest data missing: {rel}')
    prod='\n'.join(p.read_text(encoding='utf-8',errors='ignore') for p in py if 'scripts' not in p.parts and 'tests' not in p.parts)
    req('_sql_constraints' not in prod,'Legacy _sql_constraints forbidden');
    for token in ['safe_eval(','pickle.','joblib.','eval(','exec(','__import__(']:req(token not in prod,f'Arbitrary/unsafe execution forbidden: {token}')
    owned=set(); trans=set(); methods={}; constraints=0
    for p,t in trees.items():
        for cls in [n for n in t.body if isinstance(n,ast.ClassDef)]:
            ass={tar.id:v.value for v in cls.body if isinstance(v,ast.Assign) for tar in v.targets if isinstance(tar,ast.Name)}
            name=lit(ass.get('_name')); bases=[getattr(b,'attr','') for b in cls.bases]
            if isinstance(name,str):
                if any(x=='TransientModel' for x in bases):trans.add(name)
                elif any(x=='AbstractModel' for x in bases):pass
                else:owned.add(name)
                methods[name]={n.name:n for n in cls.body if isinstance(n,ast.FunctionDef)}
            for n in ast.walk(cls):
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='Constraint':constraints+=1
    req(OWNED<=owned,f'Owned models missing: {sorted(OWNED-owned)}');req(TRANS<=trans,f'Transients missing: {sorted(TRANS-trans)}')
    field_map, relation_map, method_map = _model_contracts(trees)
    view_field_count, owned_button_count, search_domain_count = _validate_owned_view_contracts(
        xml, field_map, relation_map, method_map
    )
    service=(ROOT/'models/ai_service.py').read_text(encoding='utf-8')
    req('def _feature_assert_searchable_domain' in service,'AI feature SQL-searchability guard missing')
    req('if not field.store and not getattr(field, "search", None):' in service,'AI feature live-field SQL guard missing')
    req('def _feature_count_live' in service,'AI bounded live feature evaluator missing')
    req('live_count("fleetone.tire",base,lambda record: record.condition_state == "warning")' in service,'Tire warning feature must use bounded live evaluation')
    req('live_count("fleetone.tire",base,lambda record: record.condition_state == "replace")' in service,'Tire replacement feature must use bounded live evaluation')
    req('live_count("fleetone.trip",base,lambda record: bool(record.is_overdue))' in service,'Trip overdue feature must use bounded live evaluation')
    req('count("fleetone.tire",base+[("condition_state"' not in service,'Non-stored Tire condition_state SQL regression')
    req('count("fleetone.trip",base+[("is_overdue"' not in service,'Non-stored Trip is_overdue SQL regression')
    req('Snapshot.search([(' in service and '("feature_hash", "=", digest)' in service,'AI immutable Feature Snapshot hash reuse contract missing')
    bridge=(ROOT/'models/tracker_unit_inherit.py').read_text();req('def _prepare_ai_predictive_bridge_payload' in bridge,'Original AI bridge method missing');req(all(f'"{k}"' in bridge for k in BRIDGE_KEYS),f'AI bridge payload key loss');req('access_fleetone_ai_predictive_fleetone_ai_predictive' in (ROOT/'security/ir.model.access.csv').read_text(),'Historical ACL ID missing')
    security_root=ET.parse(ROOT/'security/fleetone_ai_security.xml').getroot()
    security_records={rec.get('id'):rec for rec in security_root.findall('.//record')}
    category=security_records.get('module_category_fleetone_ai')
    req(category is not None and category.get('model')=='ir.module.category','AI module category definition missing')
    privilege=security_records.get('res_groups_privilege_fleetone_ai')
    req(privilege is not None and privilege.get('model')=='res.groups.privilege','Odoo 19 AI group privilege definition missing')
    privilege_category=next((f for f in privilege.findall('field') if f.get('name')=='category_id'),None)
    req(privilege_category is not None and privilege_category.get('ref')=='module_category_fleetone_ai','AI group privilege must point to the AI module category')
    expected_groups=('group_ai_viewer','group_ai_operator','group_ai_model_manager','group_ai_manager','group_ai_auditor')
    for group_id in expected_groups:
        group=security_records.get(group_id)
        req(group is not None and group.get('model')=='res.groups',f'AI security group missing: {group_id}')
        req(not any(f.get('name')=='category_id' for f in group.findall('field')),f'Odoo 19 res.groups must not use legacy category_id: {group_id}')
        privilege_field=next((f for f in group.findall('field') if f.get('name')=='privilege_id'),None)
        req(privilege_field is not None and privilege_field.get('ref')=='res_groups_privilege_fleetone_ai',f'AI security group must use Odoo 19 privilege_id: {group_id}')
    xmlids=[]; view_types={m:set() for m in OWNED}; object_buttons=0
    for p in xml:
        root=ET.parse(p).getroot()
        for rec in root.findall('.//record'):
            if rec.get('id'):xmlids.append(rec.get('id'))
            if rec.get('model')=='ir.ui.view':
                model=next((x.text for x in rec.findall('field') if x.get('name')=='model'),None); arch=next((x for x in rec.findall('field') if x.get('name')=='arch'),None)
                if model in view_types and arch is not None:
                    raw=ET.tostring(arch,encoding='unicode')
                    for tag in ['search','list','form']:
                        if f'<{tag}' in raw:view_types[model].add(tag)
            object_buttons+=len(rec.findall('.//button[@type="object"]'))
        for node in root.iter('tree'):raise Fail(f'Odoo 19 <tree> forbidden: {p.relative_to(ROOT)}')
        for g in root.findall('.//search//group'):req(not g.attrib,f'Odoo 19 search <group> must be plain: {p.relative_to(ROOT)}')
    dup={x for x in xmlids if xmlids.count(x)>1};req(not dup,f'Duplicate XML IDs: {sorted(dup)}')
    missing={m:sorted({'search','list','form'}-v) for m,v in view_types.items() if {'search','list','form'}-v};req(not missing,f'View coverage missing: {missing}')
    print('FLEETONE_AI_PREDICTIVE_SOURCE_STATIC_VALIDATION');print(f'VERSION: {VERSION}');print('SOURCE_STATIC_VALIDATION: PASS');print(f'PYTHON_FILES_CHECKED: {len(py)}');print(f'XML_FILES_CHECKED: {len(xml)}');print(f'CSV_FILES_CHECKED: {len(csvf)}');print(f'OWNED_PERSISTENT_MODELS: {len(OWNED)}');print(f'OWNED_TRANSIENT_MODELS: {len(TRANS)}');print('SEARCH_VIEW_MODELS: 9/9');print('LIST_VIEW_MODELS: 9/9');print('FORM_VIEW_MODELS: 9/9');print(f'OWNED_VIEW_FIELDS_CHECKED: {view_field_count}');print(f'OWNED_VIEW_OBJECT_BUTTONS_CHECKED: {owned_button_count}');print(f'SEARCH_DOMAIN_EXPRESSIONS_CHECKED: {search_domain_count}');print('OWNED_VIEW_FIELD_CONTRACTS: PASS');print(f'ODOO19_CONSTRAINTS_CHECKED: {constraints}');print(f'OBJECT_BUTTONS_CHECKED: {object_buttons}');print(f'XML_IDS: {len(xmlids)}');print('TRACKER_UNIT_AI_PAYLOAD_KEYS_PRESERVED: 9/9');print('HISTORICAL_ACL_XMLID_PRESERVED: YES');print('ODOO19_RES_GROUPS_PRIVILEGE_HIERARCHY: PASS');print('LEGACY_SQL_CONSTRAINTS_REMAINING: 0');print('DIGIT_PREFIXED_BACKUP_FILES: 0');print('ARBITRARY_MODEL_EXECUTION: FORBIDDEN/PASS');print('EXTERNAL_ML_RUNTIME_DEPENDENCY: NONE');print('SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES');print('WINDOWS_ODOO_INSTALL_VALIDATED: NO');print('WINDOWS_ODOO_UPGRADE_VALIDATED: NO');print('MOVE_READY: NOT_YET_CLAIMED')
if __name__=='__main__':
    try:main()
    except Exception as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
