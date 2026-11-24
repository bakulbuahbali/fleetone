#!/usr/bin/env python3
"""Regression for field declaration invariants; no claim of executing Odoo ORM."""
import ast
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]


def selection_definitions():
    definitions={}
    init=ast.parse((ROOT/'models/__init__.py').read_text())
    paths=[]
    for node in init.body:
        if isinstance(node,ast.ImportFrom):
            paths.extend(ROOT/'models'/(alias.name+'.py') for alias in node.names if (ROOT/'models'/(alias.name+'.py')).is_file())
    for path in paths:
        for cls in [n for n in ast.parse(path.read_text()).body if isinstance(n,ast.ClassDef)]:
            identities={}
            for node in cls.body:
                if isinstance(node,ast.Assign):
                    for target in node.targets:
                        if isinstance(target,ast.Name) and target.id in ('_name','_inherit'):
                            try:identities[target.id]=ast.literal_eval(node.value)
                            except (ValueError,TypeError):pass
            model=identities.get('_name') or identities.get('_inherit')
            if not isinstance(model,str):continue
            for node in cls.body:
                if not isinstance(node,ast.Assign) or not isinstance(node.value,ast.Call):continue
                call=node.value
                if not isinstance(call.func,ast.Attribute) or getattr(call.func.value,'id',None)!='fields' or call.func.attr!='Selection':continue
                for target in node.targets:
                    if not isinstance(target,ast.Name):continue
                    attrs=definitions.setdefault((model,target.id),{})
                    if call.args:
                        try:attrs['selection']=ast.literal_eval(call.args[0])
                        except (ValueError,TypeError):pass
                    for kw in call.keywords:
                        try:attrs[kw.arg]=ast.literal_eval(kw.value)
                        except (ValueError,TypeError):pass
    return definitions


def errors_for(attrs):
    errors=[]
    for key,policy in (attrs.get('ondelete') or {}).items():
        if policy=='set default' and attrs.get('default') is None:
            errors.append('set default requires a declared default')
        if policy=='set null' and attrs.get('required'):
            errors.append('required selection cannot use set null')
    selection=attrs.get('selection')
    if isinstance(selection,(list,tuple)) and isinstance(attrs.get('default'),str):
        values={x[0] for x in selection+attrs.get('selection_add',[])}
        if attrs['default'] not in values:errors.append('default is outside declared selection')
    return errors


class SelectionSetupRegression(unittest.TestCase):
    def test_all_component_selection_cleanup_declarations(self):
        definitions=selection_definitions()
        self.assertGreater(len(definitions),5)
        for key,attrs in definitions.items():
            with self.subTest(field=key):self.assertEqual(errors_for(attrs),[])

    def test_warranty_extension_survives_later_search_extension(self):
        attrs=selection_definitions()[('fleetone.component.registry','warranty_status')]
        self.assertEqual(attrs['default'],'unknown')
        self.assertEqual(attrs['ondelete']['review'],'set default')
        self.assertIn(('review','Review'),attrs['selection_add'])
        self.assertFalse(attrs['store'])
        self.assertEqual(attrs['search'],'_search_warranty_status')
        self.assertEqual(attrs['compute'],'_compute_warranty_status')

    def test_previous_bad_definition_is_detected(self):
        attrs=dict(selection_definitions()[('fleetone.component.registry','warranty_status')])
        attrs.pop('default')
        self.assertIn('set default requires a declared default',errors_for(attrs))

    def test_default_never_assumes_warranty_coverage(self):
        attrs=selection_definitions()[('fleetone.component.registry','warranty_status')]
        self.assertNotEqual(attrs['default'],'in_warranty')

    def test_required_set_null_is_detected(self):
        self.assertTrue(errors_for({'required':True,'ondelete':{'review':'set null'}}))


if __name__=='__main__':unittest.main(verbosity=2)

