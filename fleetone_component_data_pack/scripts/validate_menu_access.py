#!/usr/bin/env python3
"""Execute actual role guards with a small user stub; validate menu/ACL alignment."""
import ast,csv,hashlib,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
tree=ast.parse((ROOT/'models/component_data_run.py').read_text())
class Denied(Exception):pass
class MissingRoles(Exception):pass
ns={'AccessError':Denied,'UserError':MissingRoles,'_':lambda text:text}
nodes=[]
for n in tree.body:
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('PACK_ACCESS_GROUPS','GENERATION_GROUPS') for t in n.targets):nodes.append(n)
    if isinstance(n,ast.FunctionDef) and n.name in ('require_manager','require_generation_roles'):nodes.append(n)
exec(compile(ast.Module(body=nodes,type_ignores=[]),'<actual-pack-role-guards>','exec'),ns)
class User:
    def __init__(self,groups):self.groups=set(groups)
    def has_group(self,group):return group in self.groups
class Env:
    def __init__(self,*groups):self.user=User(groups)
COMP='fleetone_component.group_fleetone_component_manager'
METER='fleetone_meter.group_fleetone_meter_manager'
PACK='fleetone_component_data_pack.group_component_data_manager'
SYSTEM='base.group_system'

class MenuAccessCase(unittest.TestCase):
    def test_component_manager_can_open_without_new_group(self):ns['require_manager'](Env(COMP))
    def test_system_admin_can_open(self):ns['require_manager'](Env(SYSTEM))
    def test_pack_manager_can_open(self):ns['require_manager'](Env(PACK))
    def test_ordinary_reader_cannot_open(self):
        with self.assertRaises(Denied):ns['require_manager'](Env('base.group_user'))
    def test_component_manager_without_meter_gets_explicit_message(self):
        with self.assertRaisesRegex(MissingRoles,'Meter Manager'):ns['require_generation_roles'](Env(COMP))
    def test_existing_component_and_meter_managers_can_generate(self):ns['require_generation_roles'](Env(COMP,METER))
    def test_system_role_is_not_an_owner_permission_bypass(self):
        with self.assertRaises(MissingRoles):ns['require_generation_roles'](Env(SYSTEM))
    def test_visible_groups_have_model_access(self):
        rows=list(csv.DictReader((ROOT/'security/ir.model.access.csv').read_text().splitlines()))
        allowed={r['group_id:id'] for r in rows if r['perm_read']=='1' and r['perm_create']=='1' and r['perm_write']=='1'}
        self.assertEqual(allowed,set(ns['PACK_ACCESS_GROUPS']))
        root=ET.parse(ROOT/'views/component_data_views.xml').getroot()
        for menu in root.findall('menuitem'):
            self.assertEqual(set(menu.get('groups').split(',')),allowed)
        self.assertNotIn('base.group_user',allowed)
    def test_original_route_and_shortcut_are_both_present(self):
        root=ET.parse(ROOT/'views/component_data_views.xml').getroot()
        menus={m.get('id'):m for m in root.findall('menuitem')}
        old=menus['menu_component_data_run'];shortcut=menus['menu_component_data_run_shortcut']
        self.assertEqual(old.get('parent'),'fleetone_component.menu_fleetone_component_operations')
        self.assertEqual(shortcut.get('parent'),'fleetone_base.menu_fleetone_master_fleet_units')
        self.assertEqual(old.get('action'),shortcut.get('action'));self.assertLess(int(old.get('sequence')),10)
    def test_company_rule_stays_scoped(self):
        rule=ET.parse(ROOT/'security/rules.xml').getroot()
        self.assertEqual(rule.find("record/field[@name='domain_force']").text,"[('company_id', 'in', company_ids)]")
    def test_generation_guard_precedes_domain_creation(self):
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ComponentDataRun')
        method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='_preflight')
        self.assertTrue(any(isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and getattr(n.value.func,'id',None)=='require_generation_roles' for n in method.body[:3]))

if __name__=='__main__':unittest.main(verbosity=2)

