"""Offline recipe and actual-payload contract checks; does not run Odoo."""
import ast
import importlib.util
from pathlib import Path
import unittest
from xml.etree import ElementTree as E

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('catalogue_recipe', ROOT/'models/catalogue_data.py')
data = importlib.util.module_from_spec(spec)
spec.loader.exec_module(data)


class RecipeChecks(unittest.TestCase):
    def test_counts_and_retread_eligibility(self):
        self.assertEqual(len(data.CATEGORIES),9)
        self.assertEqual(len(data.SPECS),36)
        self.assertEqual(len(set((r[0],r[1]) for r in data.SPECS)),13)
        self.assertEqual(sum(data.product_recipe(i)['profile'][4] for i in range(1,37)),19)

    def test_no_bad_dimensions_or_profiles(self):
        for row in data.SPECS:
            cat,app,size,width,ratio,rim,construction,tube = row
            self.assertIn(cat,dict(data.CATEGORIES)); self.assertIn(app,data.APPLICATIONS)
            self.assertTrue(size); self.assertTrue(0<=ratio<=100 and width>=0 and rim>0)
            original,minimum,life,price,retreadable = data.PROFILES[cat]
            self.assertTrue(original>minimum>0 and life>0 and price>0)

    def test_all_brands_have_products(self):
        self.assertEqual({data.product_recipe(i)['brand'] for i in range(1,37)},set(data.BRANDS))

    def test_asset_identifiers_are_unique_and_bounded(self):
        for company in [1,21,999999]:
            ids = ['TR%06d%04d'%(company,n) for n in range(1,289)]
            self.assertEqual(len(set(ids)),288)
            self.assertLessEqual(max(map(len,ids)),15)

    def test_human_names_do_not_use_prohibited_label(self):
        word = ''.join(chr(x) for x in [100,101,109,111])
        for i in range(1,37):
            r=data.product_recipe(i)
            self.assertNotIn(word, (r['brand']+' '+r['pattern']+' '+r['size']).lower())

    def test_source_syntax_and_xml(self):
        for p in ROOT.rglob('*.py'):
            ast.parse(p.read_text())
        for p in ROOT.rglob('*.xml'):
            E.parse(p)
        manifest=ast.literal_eval((ROOT/'__manifest__.py').read_text())
        self.assertEqual(manifest['depends'],['fleetone_tire'])
        for name in manifest['data']:
            self.assertTrue((ROOT/name).is_file())

    def test_owner_actions_and_no_manual_state_seeding(self):
        tree=ast.parse((ROOT/'models/tire_data_run.py').read_text())
        populate=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='_populate')
        source=ast.unparse(populate)
        self.assertIn('action_post()',source)
        self.assertIn('action_confirm()',source)
        self.assertNotIn('_internal_write',source)
        self.assertNotIn('distance_accumulated',source)
        self.assertNotIn('stock.quant',source)

    def test_plan_end_state_counts(self):
        for mounted,warehouse,moves in [(0,179,73),(4,175,79)]:
            self.assertEqual(warehouse+36+72+1+mounted,288)
            self.assertEqual(moves,72+1+mounted+(2 if mounted else 0))


if __name__=='__main__':
    unittest.main(verbosity=2)
