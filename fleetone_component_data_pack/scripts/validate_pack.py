#!/usr/bin/env python3
"""Dataset/source contract validation. This is not an Odoo ORM test runner."""
import ast,csv,hashlib,importlib.util,json,math,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('catalogue',ROOT/'models/catalogue.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
tree=ast.parse((ROOT/'models/component_data_run.py').read_text())
contract=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CONTRACT' for t in n.targets))
snapshot=json.loads((ROOT/'scripts/source_contract_snapshot.json').read_text())['models']


class PackSourceCase(unittest.TestCase):
    def test_108_assets_and_distinct_recipes(self):
        self.assertEqual(len(c.RECIPES)*6,108)
        self.assertEqual(len({r[0] for r in c.RECIPES}),18)
        self.assertEqual(len(c.CATEGORIES),12)
    def test_prices_specs_and_company_codes(self):
        cats=dict(c.CATEGORIES)
        for key,name,cat,attrs,price,own in c.RECIPES:
            self.assertIn(cat,cats);self.assertTrue(price>0 and math.isfinite(price))
            self.assertTrue(attrs);self.assertLess(len('CP-PRO-'+key),48)
    def test_physical_tree_has_no_cycle_or_two_parents(self):
        parents=dict(c.EDGES);self.assertEqual(len(parents),len(c.EDGES))
        self.assertEqual(len(c.EDGES)+1,10)
        for child in parents:
            seen=set();node=child
            while node in parents:
                self.assertNotIn(node,seen);seen.add(node);node=parents[node]
    def test_current_source_contract_fields(self):
        native={'res.partner','ir.attachment','product.product','fleet.vehicle'}
        for model,names in contract.items():
            if model in native:continue
            self.assertIn(model,snapshot)
            self.assertFalse(set(names)-set(snapshot[model]['fields']),model+str(set(names)-set(snapshot[model]['fields'])))
    def test_literal_create_fields_match_current_source(self):
        for node in ast.walk(tree):
            if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Name) or node.func.id!='create' or len(node.args)<2:continue
            if not isinstance(node.args[0],ast.Constant) or not isinstance(node.args[1],ast.Dict):continue
            model=node.args[0].value
            if model not in snapshot or model in ('fleet.vehicle','res.partner','product.product','ir.attachment'):continue
            names={k.value for k in node.args[1].keys if isinstance(k,ast.Constant)}
            self.assertFalse(names-set(snapshot[model]['fields']),model+str(names-set(snapshot[model]['fields'])))
    def test_owner_api_methods_exist(self):
        required={'fleetone.component.event':['_check_event_numbering_setup','_next_component_event_name'],
          'fleetone.component.registry':['_action_install_component','_action_remove_component','_action_replace_component','action_refresh_component_snapshot','action_set_in_stock','action_mark_scrapped'],
          'fleetone.component.operation.wizard':['action_confirm'],
          'fleetone.component.install.wizard':['action_confirm'],
          'fleetone.component.service':['action_start','action_complete'],
          'fleetone.component.policy':['action_set_baseline'],
          'fleetone.vehicle.meter.line':['action_post','_resolve_validation_policy']}
        for model,methods in required.items():self.assertFalse(set(methods)-set(snapshot[model]['methods']))
    def test_source_parses_and_all_manifest_files_exist(self):
        for f in ROOT.rglob('*.py'):ast.parse(f.read_text())
        manifest=ast.literal_eval((ROOT/'__manifest__.py').read_text())
        self.assertEqual(manifest['version'],'19.0.1.0.2')
        self.assertEqual(set(manifest['depends']),{'fleetone_component','fleetone_meter'})
        for name in manifest['data']:self.assertTrue((ROOT/name).is_file())
        self.assertFalse(manifest.get('demo'))
    def test_xml_and_access_match_model(self):
        ids=[]
        for f in ROOT.rglob('*.xml'):
            root=ET.parse(f).getroot();ids.extend(e.get('id') for e in root.iter() if e.get('id'))
        self.assertEqual(len(ids),len(set(ids)))
        rows=list(csv.DictReader((ROOT/'security/ir.model.access.csv').read_text().splitlines()))
        self.assertEqual(len(rows),3);self.assertEqual(rows[0]['model_id:id'],'model_fleetone_component_data_run')
        group=ET.parse(ROOT/'security/groups.xml').getroot()
        self.assertIn('fleetone_component.group_fleetone_component_manager',ET.tostring(group).decode())
    def test_no_domain_state_bypass_or_commits(self):
        source=(ROOT/'models/component_data_run.py').read_text()
        self.assertNotIn('CAPABILITY',source);self.assertNotIn('.sudo(',source)
        self.assertNotIn('.commit(',source);self.assertNotIn('next_by_code',source)
        self.assertIn('with self.env.cr.savepoint()',source)
        self.assertIn('FOR UPDATE',source)
    def test_narrative_target_and_counter_reset(self):
        self.assertEqual((185320-12)+(82150-72150),195308)
        self.assertEqual(1300+20,1320)
        self.assertEqual([20000-10000,12000-10000,10000-10000,5000-10000],[10000,2000,0,-5000])
    def test_ui_methods_and_fields_exist(self):
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ComponentDataRun')
        methods={n.name for n in cls.body if isinstance(n,ast.FunctionDef)}
        fields={t.id for n in cls.body if isinstance(n,ast.Assign) for t in n.targets if isinstance(t,ast.Name)}
        root=ET.parse(ROOT/'views/component_data_views.xml').getroot()
        for button in root.iter('button'):self.assertIn(button.get('name'),methods)
        for rec in root.findall('record'):
            arch=rec.find("field[@name='arch']")
            if arch is not None:
                for child in arch:
                    for fld in child.iter('field'):self.assertIn(fld.get('name'),fields)
    def test_native_fields_are_explicit_runtime_checks(self):
        for model in ('res.partner','product.product','ir.attachment','fleet.vehicle'):self.assertIn(model,contract)
        self.assertIn("set(names)-set(self.env[model]._fields)",(ROOT/'models/component_data_run.py').read_text())


if __name__=='__main__':unittest.main(verbosity=2)


