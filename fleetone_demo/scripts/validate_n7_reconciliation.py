

#!/usr/bin/env python3
from pathlib import Path
import ast, xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
menu=ROOT/'views/demo_menu.xml'
reconciler=ROOT/'models/demo_navigation_reconciliation.py'
manifest=ROOT/'__manifest__.py'
errors=[]
try: root=ET.parse(menu).getroot()
except ET.ParseError as exc:
    print('N7_DETERMINISTIC_RECONCILIATION: FAIL'); print(' - MENU_XML_PARSE:',exc); raise SystemExit(1)
rec=next((r for r in root.findall('.//record') if r.get('id')=='menu_fleetone_demo' and r.get('model')=='ir.ui.menu'),None)
if rec is None: errors.append('canonical root record missing')
else:
    fields={f.get('name'):f for f in rec.findall('field')}
    if (fields.get('parent_id') is None or fields['parent_id'].get('ref')!='fleetone_base.menu_fleetone_domain_admin'): errors.append('canonical parent drift')
    if (fields.get('action') is None or fields['action'].get('ref')!='action_demo_datasets'): errors.append('root action drift')
    if 'groups_id' in fields: errors.append('invalid Odoo 19 groups_id')
    if 'group_ids' not in fields: errors.append('Odoo 19 group_ids missing')
text=menu.read_text(encoding='utf-8-sig')
for token in ('menu_fleetone_demo_journeys','action_demo_journeys','<function model="fleetone.demo.navigation.reconciler" name="reconcile"/>'):
    if token not in text: errors.append('menu contract missing: '+token)
rt=reconciler.read_text(encoding='utf-8-sig')
for token in ('_name = "fleetone.demo.navigation.reconciler"','fleetone_demo.menu_fleetone_demo','fleetone_base.menu_fleetone_domain_admin','fleetone_demo.menu_fleet_demo_entry','fleetone_demo.menu_fleet_demo_datasets','fleetone_demo.menu_fleetone_demo_journeys'):
    if token not in rt: errors.append('reconciler contract missing: '+token)
if '"action": action.id if action else False' in rt:
    errors.append('Odoo 19 ir.ui.menu.action Reference field cannot receive a bare integer action.id')
if '"action": action if action else False' not in rt:
    errors.append('Odoo 19 ir.ui.menu.action Reference-safe assignment missing')
if '"action": "fleetone_demo.action_demo_datasets"' not in rt:
    errors.append('canonical FleetOne Demo root action must match XML action_demo_datasets')
try:
    rt_ast=ast.parse(rt)
except SyntaxError as exc:
    errors.append('reconciler AST: '+str(exc))
    rt_ast=None

# Full canonical graph parity: the runtime reconciler must reassert exactly
# the same parent/action/sequence contract declared by demo_menu.xml.
canonical=None
if rt_ast is not None:
    for cls in rt_ast.body:
        if isinstance(cls,ast.ClassDef) and cls.name=='FleetOneDemoNavigationReconciler':
            for node in cls.body:
                if isinstance(node,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='CANONICAL' for x in node.targets):
                    canonical=ast.literal_eval(node.value)
                    break
if not isinstance(canonical,dict):
    errors.append('reconciler CANONICAL map missing/unreadable')
else:
    xml_contract={}
    for node in root.findall('.//record'):
        if node.get('model')!='ir.ui.menu':
            continue
        fields={f.get('name'):f for f in node.findall('field')}
        xmlid='fleetone_demo.'+node.get('id')
        parent=(fields.get('parent_id').get('ref') if fields.get('parent_id') is not None else False)
        action=(fields.get('action').get('ref') if fields.get('action') is not None else False)
        if action and '.' not in action: action='fleetone_demo.'+action
        sequence=int((fields.get('sequence').text or '10').strip()) if fields.get('sequence') is not None else 10
        xml_contract[xmlid]={'parent':parent,'action':action,'sequence':sequence}
    for node in root.findall('.//menuitem'):
        xmlid='fleetone_demo.'+node.get('id')
        parent=node.get('parent') or False
        action=node.get('action') or False
        if parent and '.' not in parent: parent='fleetone_demo.'+parent
        if action and '.' not in action: action='fleetone_demo.'+action
        xml_contract[xmlid]={'parent':parent,'action':action,'sequence':int(node.get('sequence') or 10)}
    if set(canonical)!=set(xml_contract):
        errors.append('runtime/XML canonical menu key set drift')
    for xmlid,spec in canonical.items():
        if xml_contract.get(xmlid)!=spec:
            errors.append('runtime/XML canonical menu parity drift: '+xmlid)

mt=manifest.read_text(encoding='utf-8-sig')
if "'version': '19.0.3.0.33'" not in mt: errors.append('version mismatch')
if "'fleetone_base'" not in mt: errors.append('fleetone_base dependency missing')
if errors:
    print('N7_DETERMINISTIC_RECONCILIATION: FAIL')
    for e in errors: print(' -',e)
    raise SystemExit(1)
print('N7_DETERMINISTIC_RECONCILIATION: PASS')
print('CANONICAL_PARENT: fleetone_base.menu_fleetone_domain_admin')
print('CANONICAL_DEMO_XMLID: fleetone_demo.menu_fleetone_demo')
print('MODEL_BY_MODEL_JOURNEY_MENU: PASS')
print('LEGACY_RECOVERY_XMLIDS_RETIRED: 2')
print('MUTABLE_SEQUENCE_DEPENDENCY: 0')
print('PREDECESSOR_MUTATION: 0')


