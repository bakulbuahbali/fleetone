"""Run: python3 -m unittest discover -s tests -p test_standalone.py -v.
These exercise orchestration/ownership, not an Odoo registry or PostgreSQL.
"""
import ast
from datetime import date, datetime
import importlib.util
from pathlib import Path
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]


class UserError(Exception):
    pass


class AccessError(Exception):
    pass


odoo = types.ModuleType('odoo')
odoo.fields = types.SimpleNamespace(
    Date=types.SimpleNamespace(context_today=lambda obj: date(2026, 11, 2)),
    Datetime=types.SimpleNamespace(now=lambda: datetime(2026, 11, 2, 2, 0)),
)
sys.modules['odoo'] = odoo
exceptions = types.ModuleType('odoo.exceptions')
exceptions.UserError = UserError
exceptions.AccessError = AccessError
sys.modules['odoo.exceptions'] = exceptions
spec = importlib.util.spec_from_file_location('fixture_context', ROOT / 'recipes/context.py')
ctxmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctxmod)


class Record:
    def __init__(self, model, identity, company=None, present=True):
        self._name = model
        self.id = identity
        self.company_id = company
        self._fields = {'company_id'} if company else set()
        self.present = present

    def exists(self):
        return self.present

    def check_access(self, operation):
        return True


class Model:
    def __init__(self, env, name):
        self.env, self.name = env, name

    def with_context(self, **kwargs):
        return self

    def create(self, values):
        if self.name == 'ir.model.data':
            self.env.refs[values['module'] + '.' + values['name']] = self.env.records[values['res_id']]
            return True
        rec = Record(self.name, len(self.env.records) + 1, self.env.company)
        self.env.records[rec.id] = rec
        self.env.creates += 1
        return rec


class Env:
    def __init__(self, company_id=21):
        self.user = types.SimpleNamespace(has_group=lambda role: True)
        self.company = types.SimpleNamespace(id=company_id)
        self.refs, self.records, self.creates = {}, {}, 0

    def __getitem__(self, name):
        return Model(self, name)

    def ref(self, name, raise_if_not_found=False):
        return self.refs.get(name, False)


def service_class():
    tree = ast.parse((ROOT / 'models/service.py').read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
    namespace = {'models': types.SimpleNamespace(AbstractModel=object), 're': __import__('re'),
                 'UserError': UserError, 'AccessError': AccessError, 'PROFILES': {},
                 'RecipeContext': ctxmod.RecipeContext, 'MODULE': ctxmod.MODULE}
    exec(compile(ast.Module(body=[cls], type_ignores=[]), 'service.py', 'exec'), namespace)
    return namespace['PresentationService']


class OwnershipTests(unittest.TestCase):
    def setUp(self):
        self.env = Env()
        self.c = ctxmod.RecipeContext(self.env, 'KLIEN01', 100)

    def test_same_key_reuses_record(self):
        a = self.c.get('unit', 'x.unit', {})
        b = self.c.get('unit', 'x.unit', {})
        self.assertEqual(a.id, b.id)
        self.assertEqual(self.env.creates, 1)

    def test_callbacks_only_on_first_creation(self):
        calls = []
        self.c.get('unit', 'x.unit', {}, after=lambda r: calls.append(r.id))
        self.c.get('unit', 'x.unit', {}, after=lambda r: calls.append(r.id))
        self.assertEqual(calls, [1])

    def test_cross_company_identity_rejected(self):
        self.env.refs[ctxmod.MODULE + '.' + self.c.xml_name('unit')] = Record('x.unit', 7, object())
        with self.assertRaises(UserError):
            self.c.get('unit', 'x.unit', {})

    def test_wrong_model_identity_rejected(self):
        self.env.refs[ctxmod.MODULE + '.' + self.c.xml_name('unit')] = Record('x.other', 7)
        with self.assertRaises(UserError):
            self.c.get('unit', 'x.unit', {})

    def test_missing_owned_record_rejected(self):
        self.env.refs[ctxmod.MODULE + '.' + self.c.xml_name('unit')] = Record('x.unit', 7, present=False)
        with self.assertRaises(UserError):
            self.c.get('unit', 'x.unit', {})

    def test_row_limit_rolls_back_instead_of_silent_skip(self):
        self.c.max_rows = 1
        self.c.get('a', 'x.unit', {})
        with self.assertRaises(UserError):
            self.c.get('b', 'x.unit', {})

    def test_adopt_owner_provisioned_meter_does_not_create_second(self):
        meter = Record('x.meter', 7, self.env.company)
        self.env.records[7] = meter
        self.assertEqual(self.c.get('meter', 'x.meter', {}, adopt=meter).id, 7)
        self.assertEqual(self.env.creates, 0)
        self.assertEqual(self.c.provenance[0]['ownership_type'], 'reused')

    def test_adopt_wrong_model_rejected(self):
        with self.assertRaises(UserError):
            self.c.get('meter', 'x.meter', {}, adopt=Record('x.unit', 8))

    def test_code_fits_unit_identity_length(self):
        self.assertLessEqual(len(self.c.code('long descriptive reservoir')), 12)

    def test_codes_stable_across_new_context(self):
        other = ctxmod.RecipeContext(self.env, 'KLIEN01', 100)
        self.assertEqual(self.c.code('unit'), other.code('unit'))

    def test_code_separates_companies(self):
        other = ctxmod.RecipeContext(Env(22), 'KLIEN01', 100)
        self.assertNotEqual(self.c.code('unit'), other.code('unit'))

    def test_code_separates_batches(self):
        other = ctxmod.RecipeContext(self.env, 'KLIEN02', 100)
        self.assertNotEqual(self.c.code('unit'), other.code('unit'))

    def test_relative_due_date_uses_runtime(self):
        self.assertEqual(self.c.due(3), date(2026, 11, 5))

    def test_stale_anchor_uses_runtime(self):
        self.assertEqual(self.c.ago(2), datetime(2026, 10, 31, 2, 0))


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.service = service_class()()
        self.service.env = Env()
        self.service._guard = lambda: None

    def test_preview_has_no_create_side_effect(self):
        result = self.service._execute_recipe('legal', parameters={'batch': 'KLIEN01'}, preview=True, max_rows=100)
        self.assertEqual(result['affected_rows'], 0)
        self.assertEqual(self.service.env.creates, 0)

    def test_invalid_batch_rejected(self):
        with self.assertRaises(UserError):
            self.service._execute_recipe('legal', parameters={'batch': '../SQL'}, preview=True, max_rows=100)

    def test_batch_length_rejected(self):
        with self.assertRaises(UserError):
            self.service._execute_recipe('legal', parameters={'batch': 'A' * 13}, preview=True, max_rows=100)

    def test_inadequate_record_limit_rejected(self):
        with self.assertRaises(UserError):
            self.service._execute_recipe('legal', parameters={}, preview=True, max_rows=10)

    def test_preview_propagates_security_denial(self):
        def deny():
            raise AccessError('denied')
        self.service._guard = deny
        with self.assertRaises(AccessError):
            self.service._execute_recipe('legal', parameters={}, preview=True, max_rows=100)


if __name__ == '__main__':
    unittest.main()
