"""Offline structural verification for the added catalogue and its UI bindings."""
import ast
import csv
from pathlib import Path
from lxml import etree as E

ROOT = Path(__file__).resolve().parents[1]
models = {}
records = {}

for folder in ['models', 'wizards']:
    for path in (ROOT / folder).glob('*.py'):
        tree = ast.parse(path.read_text())
        for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            props, fields = {}, set()
            for node in cls.body:
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            if target.id in ('_name', '_inherit'):
                                try:
                                    props[target.id] = ast.literal_eval(node.value)
                                except ValueError:
                                    pass
                            if (isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
                                    and isinstance(node.value.func.value, ast.Name) and node.value.func.value.id == 'fields'):
                                fields.add(target.id)
            model = props.get('_name') or props.get('_inherit')
            if isinstance(model, str):
                models.setdefault(model, set()).update(fields)

for path in ROOT.rglob('*.xml'):
    tree = E.parse(str(path))
    for record in tree.xpath('//record[@id] | //menuitem[@id]'):
        key = record.get('id')
        assert key not in records, ('duplicate XML ID', key)
        records[key] = record

tree = E.parse(str(ROOT / 'views/tire_catalogue_views.xml'))
common = models['fleetone.tire.catalogue.mixin'] | {'id', 'display_name'}
for view in tree.xpath('//record[@model="ir.ui.view"]'):
    parent = view.find('field[@name="inherit_id"]')
    if parent is not None:
        source = records[parent.get('ref').split('.')[-1]].find('field[@name="arch"]')
        for xpath in view.findall('field[@name="arch"]/xpath'):
            assert source.xpath(xpath.get('expr')), ('unmatched XPath', view.get('id'), xpath.get('expr'))
    model = view.findtext('field[@name="model"]')
    if model in models:
        for field in view.findall('.//field[@name="arch"]//field'):
            assert field.get('name') in (models[model] | common), (model, field.get('name'))
for node in tree.xpath('//*[@ref]'):
    assert node.get('ref').split('.')[-1] in records, node.get('ref')

acl = list(csv.DictReader((ROOT / 'security/ir.model.access.csv').open()))
assert len({row['id'] for row in acl}) == len(acl)
rules = E.parse(str(ROOT / 'security/tire_catalogue_rules.xml'))
for short in ['category', 'type', 'specification', 'brand', 'pattern', 'product']:
    assert 'fleetone.tire.' + short in models
    assert any(row['model_id:id'] == 'model_fleetone_tire_' + short and row['perm_create'] == '1' for row in acl)
    assert rules.xpath('//record[@id="rule_tire_catalogue_' + short + '"]')
    assert 'action_tire_catalogue_' + short in records
print('CATALOGUE_STATIC: PASS (model fields, ACL/rules, XML ids, view references, inherited XPath targets)')
print('ODOO_REGISTRY_OR_DATABASE_TEST: NOT_RUN')
