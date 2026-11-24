"""Execute production arithmetic without an Odoo registry; not an ORM test."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load_function(path, name, class_name=None):
    tree = ast.parse((ROOT / path).read_text())
    scope = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name).body if class_name else tree.body
    node = next(n for n in scope if isinstance(n, ast.FunctionDef) and n.name == name)
    node.decorator_list = []
    namespace = {'ValidationError': ValueError, '_': lambda value: value}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), str(path), 'exec'), namespace)
    return namespace[name]


compute = load_function('models/tire.py', '_compute_live_metrics', 'FleetOneTire')
convert = load_function('models/common.py', 'convert_distance')


def tire(**values):
    defaults = dict(distance_accumulated=0, anticipated_distance=100000, original_tread_depth=18,
                    minimum_tread_depth=4, current_tread_depth=18, state='inventory', lifecycle_cost=5500000)
    defaults.update(values)
    delta = defaults.pop('live_delta', 0)
    rec = SimpleNamespace(**defaults)
    rec._live_distance_delta = lambda: delta
    compute([rec])
    return rec


class ProductionArithmetic(unittest.TestCase):
    def test_live_delta_added_once(self):
        t = tire(distance_accumulated=2550, live_delta=5950, current_tread_depth=15.5)
        self.assertEqual(t.actual_distance, 8500)
        self.assertAlmostEqual(t.tread_life_percent, 17.857142857)
        self.assertAlmostEqual(t.estimated_remaining_life_percent, 82.142857143)

    def test_retread_total_cost_per_km(self):
        t = tire(distance_accumulated=80000, anticipated_distance=140000,
                 original_tread_depth=16, current_tread_depth=16, lifecycle_cost=7450000)
        self.assertEqual(t.distance_remaining_estimate, 60000)
        self.assertEqual(t.cost_per_distance, 93.125)

    def test_zero_tread_means_replace(self):
        self.assertEqual(tire(current_tread_depth=0).condition_state, 'replace')

    def test_threshold_and_warning(self):
        self.assertEqual(tire(current_tread_depth=4).condition_state, 'replace')
        self.assertEqual(tire(current_tread_depth=6).condition_state, 'warning')

    def test_expired_distance_no_negative_remaining(self):
        t = tire(distance_accumulated=150000)
        self.assertEqual(t.distance_remaining_estimate, 0)
        self.assertEqual(t.distance_life_percent, 100)

    def test_unknown_without_planning_parameters(self):
        t = tire(anticipated_distance=0, original_tread_depth=0, current_tread_depth=0, minimum_tread_depth=0)
        self.assertEqual(t.condition_state, 'unknown')
        self.assertEqual(t.cost_per_distance, 0)

    def test_scrap_always_replace(self):
        self.assertEqual(tire(state='scrapped').condition_state, 'replace')

    def test_miles_roundtrip(self):
        self.assertAlmostEqual(convert(100, 'miles', 'kilometers'), 160.9344)
        self.assertAlmostEqual(convert(160.9344, 'kilometers', 'miles'), 100)
        with self.assertRaises(ValueError):
            convert(100, 'hours', 'kilometers')


if __name__ == '__main__':
    unittest.main(verbosity=2)
