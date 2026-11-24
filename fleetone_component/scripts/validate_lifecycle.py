from pathlib import Path
import ast,csv,json,sys,unittest,math,datetime
from lxml import etree
p=Path(__file__).resolve().parents[1]
# Execute the real pure helper functions with only Odoo's exception/translation substituted.
tree=ast.parse((p/'models/component_lifecycle_common.py').read_text())
ns={'math':math,'ValidationError':ValueError,'_':lambda s:s}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('nonnegative','counter_delta','union_hours')],type_ignores=[]),'<actual-source-helpers>','exec'),ns)
class Arithmetic(unittest.TestCase):
 def test_zero_baseline(self):self.assertEqual(ns['counter_delta'](0,185320),185320)
 def test_multiple_vehicles(self):self.assertEqual(ns['counter_delta'](12,185320)+ns['counter_delta'](72150,82150),195308)
 def test_reverse_rejected(self):
  with self.assertRaises(ValueError):ns['counter_delta'](100,99)
 def test_nan_rejected(self):
  with self.assertRaises(ValueError):ns['counter_delta'](0,float('nan'))
 def test_negative_rejected(self):
  with self.assertRaises(ValueError):ns['nonnegative'](-1)
 def test_infinite_rejected(self):
  with self.assertRaises(ValueError):ns['nonnegative'](float('inf'))
 def test_overlap_downtime(self):
  d=datetime.datetime(2026,10,16);h=datetime.timedelta(hours=1)
  self.assertEqual(ns['union_hours']([(d,d+4*h),(d+2*h,d+6*h)]),6)
 def test_disjoint_downtime(self):
  d=datetime.datetime(2026,10,16);h=datetime.timedelta(hours=1)
  self.assertEqual(ns['union_hours']([(d,d+h),(d+2*h,d+3*h)]),2)
 def test_reverse_time_rejected(self):
  d=datetime.datetime(2026,10,16)
  with self.assertRaises(ValueError):ns['union_hours']([(d,d-datetime.timedelta(hours=1))])
 def test_empty_downtime(self):self.assertEqual(ns['union_hours']([]),0)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Arithmetic))
# Cross-model field/method inventory checks including every new form and button.
models={};new_models=set()
for f in list((p/'models').glob('*.py'))+list((p/'wizards').glob('*.py')):
 t=ast.parse(f.read_text())
 for c in [n for n in t.body if isinstance(n,ast.ClassDef)]:
  identity={}
  for n in c.body:
   if isinstance(n,ast.Assign):
    for target in n.targets:
     if isinstance(target,ast.Name) and target.id in ('_name','_inherit'):
      try:identity[target.id]=ast.literal_eval(n.value)
      except Exception:pass
  model=identity.get('_name') or identity.get('_inherit')
  if not isinstance(model,str):continue
  inv=models.setdefault(model,{'fields':set(['id','display_name','create_uid','create_date','write_uid','write_date']),'methods':set()})
  if identity.get('_inherit')=='fleetone.component.definition.mixin':inv['fields'].update(['name','code','company_id','active','note'])
  for n in c.body:
   if isinstance(n,ast.FunctionDef):inv['methods'].add(n.name)
   if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call):
    if isinstance(n.value.func,ast.Attribute) and getattr(n.value.func.value,'id',None)=='fields':
     inv['fields'].update(t.id for t in n.targets if isinstance(t,ast.Name))
errors=[]
root=etree.parse(str(p/'views/component_lifecycle_views.xml'))
for record in root.xpath('//record[@model="ir.ui.view"]'):
 model=record.find('field[@name="model"]').text
 inv=models.get(model,{})
 for fld in record.xpath('.//field[@name="arch"]//field'):
  # Attribute sub-list fields belong to the line model.
  target='fleetone.component.specification.attribute' if fld.getparent().tag=='list' and fld.getparent().getparent().get('name')=='attribute_ids' else model
  if fld.get('name') not in models.get(target,{}).get('fields',set()):errors.append(f'Unknown view field {target}.{fld.get("name")}')
 for btn in record.xpath('.//button[@type="object"]'):
  if btn.get('name') not in inv.get('methods',set()):errors.append(f'Unknown button {model}.{btn.get("name")}')
print('NEW_UI_CONTRACT:', 'PASS' if not errors else errors)
print('ODOO_DATABASE_RUNTIME: NOT RUN (Odoo/PostgreSQL deployment is not available in this workspace)')
if errors or not result.wasSuccessful():sys.exit(1)


