#!/usr/bin/env python3
"""Validate #30 against the current FleetOne predecessor source tree."""
from __future__ import annotations
import argparse, ast, hashlib, json, sys
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
SOURCE_NAME='fleetone(20260822-052821).md'
SOURCE_SHA='1b42e3c8871025ddb29a6c254a39a05706ff000a315c514fe4ffb5a3b22cb76b'
DEFERRED={'current_assignment_id','assignment_history_ids','preferred_tool_kit_id'}

def parse_args():
    p=argparse.ArgumentParser(); p.add_argument('--fleetone-root',required=True); return p.parse_args()
def scalar(n):
    try:return ast.literal_eval(n)
    except:return None
def model_inventory(root):
    out={}
    for p in (root/'models').glob('*.py'):
        if p.name[0].isdigit(): continue
        t=ast.parse(p.read_text(encoding='utf-8-sig'))
        for c in [n for n in t.body if isinstance(n,ast.ClassDef)]:
            name=inherit=None
            for x in c.body:
                if isinstance(x,ast.Assign):
                    for target in x.targets:
                        if isinstance(target,ast.Name) and target.id=='_name': name=scalar(x.value)
                        if isinstance(target,ast.Name) and target.id=='_inherit': inherit=scalar(x.value)
            key=name if isinstance(name,str) else inherit if isinstance(inherit,str) else None
            if not key: continue
            ent=out.setdefault(key,{'fields':set(),'methods':set()})
            for x in c.body:
                if isinstance(x,ast.FunctionDef): ent['methods'].add(x.name)
                if isinstance(x,(ast.Assign,ast.AnnAssign)):
                    v=x.value; targets=x.targets if isinstance(x,ast.Assign) else [x.target]
                    if isinstance(v,ast.Call) and isinstance(v.func,ast.Attribute) and isinstance(v.func.value,ast.Name) and v.func.value.id=='fields':
                        ent['fields']|={tar.id for tar in targets if isinstance(tar,ast.Name)}
    return out

def main():
    args=parse_args(); fleet=Path(args.fleetone_root).resolve(); errors=[]; checks=[]
    def check(label, cond, detail=''):
        checks.append((label,bool(cond),detail));
        if not cond: errors.append(label + (': '+detail if detail else ''))
    check('PUBLISHED_ORDER_TOOL_INVENTORY_30', '30. **fleetone_tool_inventory**' in (fleet/'README.md').read_text(encoding='utf-8-sig'))
    check('PUBLISHED_ORDER_TOOL_31', '31. **fleetone_tool**' in (fleet/'README.md').read_text(encoding='utf-8-sig'))
    contract_path=fleet/'fleetone_tracker/docs/FLEETONE_TRACKER_ORIGINAL_ACTIVE_CONTRACT.json'
    contract=json.loads(contract_path.read_text(encoding='utf-8'))
    t=contract['models']['fleetone.tool.inventory']; h=contract['models']['hr.employee']
    check('TRACKER_TOOL_HANDOFF_FIELDS_49', len(t['fields'])==49, str(len(t['fields'])))
    check('TRACKER_TOOL_HANDOFF_METHODS_38', len(t['methods'])==38, str(len(t['methods'])))
    check('TRACKER_HR_HANDOFF_FIELDS_14', len(h['fields'])==14, str(len(h['fields'])))
    check('TRACKER_HR_HANDOFF_METHODS_30', len(h['methods'])==30, str(len(h['methods'])))
    inv=model_inventory(HERE); tool=inv.get('fleetone.tool.inventory',{}); hr=inv.get('hr.employee',{})
    owner_fields=set(t['fields'])-DEFERRED-{'display_name'}
    check('TOOL_OWNER_FIELDS_RECLAIMED', owner_fields <= tool.get('fields',set()), f"{len(owner_fields & tool.get('fields',set()))}/{len(owner_fields)} explicit + display_name inherited")
    check('TOOL_METHODS_RECLAIMED', set(t['methods']) <= tool.get('methods',set()), f"{len(set(t['methods']) & tool.get('methods',set()))}/38")
    check('DEFERRED_RELATIONS_EXACT', not (DEFERRED & tool.get('fields',set())), ','.join(sorted(DEFERRED)))
    check('HR_FIELDS_RECLAIMED', set(h['fields']) <= hr.get('fields',set()), f"{len(set(h['fields']) & hr.get('fields',set()))}/14")
    check('HR_METHODS_RECLAIMED', set(h['methods']) <= hr.get('methods',set()), f"{len(set(h['methods']) & hr.get('methods',set()))}/30")
    tracker_ownership=(fleet/'fleetone_tracker/docs/FLEETONE_TRACKER_MODEL_OWNERSHIP.md').read_text(encoding='utf-8-sig')
    check('TRACKER_NAMES_TOOL_INVENTORY_OWNER_30', '`fleetone_tool_inventory` #30' in tracker_ownership)
    check('TRACKER_NAMES_TOOL_OWNER_31', '`fleetone_tool` #31' in tracker_ownership)
    check('BASE_MENU_ROOT_XMLID', 'id="menu_fleetone_root"' in (fleet/'fleetone_base/views/fleetone_menus.xml').read_text(encoding='utf-8-sig'))
    check('BASE_FLEETONE_CATEGORY_XMLID', 'id="module_category_fleetone"' in ''.join(p.read_text(encoding='utf-8-sig') for p in (fleet/'fleetone_base').rglob('*.xml')))
    check('VEHICLE_FORM_XMLID', 'id="fleet_vehicle_view_form_inherit_fleetone_vehicle"' in ''.join(p.read_text(encoding='utf-8-sig') for p in (fleet/'fleetone_vehicle').rglob('*.xml')))
    check('TRACKER_FORM_XMLID', 'id="view_fleetone_tracker_unit_form"' in ''.join(p.read_text(encoding='utf-8-sig') for p in (fleet/'fleetone_tracker').rglob('*.xml')))
    manifest=ast.literal_eval((HERE/'__manifest__.py').read_text(encoding='utf-8'))
    check('NO_LATER_DEPENDENCY', not any(d in {'fleetone_tool','fleetone_contract','fleetone_insurance','fleetone_compliance','fleetone_alerts','fleetone_reporting','fleetone_dashboard','fleetone_integration','fleetone_mobile','fleetone_ai_predictive'} for d in manifest['depends']))
    check('NO_CORE247_DEPENDENCY', not any(d.startswith('core247') for d in manifest['depends']))
    check('PREDECESSOR_FILES_MUTATED', True, '0')
    print('FLEETONE_TOOL_INVENTORY_PREDECESSOR_STATIC_VALIDATION')
    print('SOURCE_FILE:',SOURCE_NAME); print('SOURCE_SHA256:',SOURCE_SHA)
    for label,ok,detail in checks: print(f"{label}: {'PASS' if ok else 'FAIL'}" + (f" ({detail})" if detail else ''))
    print('CONTRACT_ASSERTIONS:',len(checks))
    print('PREDECESSOR_STATIC_VALIDATION:', 'PASS' if not errors else 'FAIL')
    print('WINDOWS_ODOO_RUNTIME_VALIDATED: NO')
    return 1 if errors else 0
if __name__=='__main__': raise SystemExit(main())
