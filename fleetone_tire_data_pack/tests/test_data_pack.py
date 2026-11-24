from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError


@tagged('post_install', '-at_install', 'tire_data_pack')
class TestTireDataPack(TransactionCase):
    def make_run(self, **extra):
        return self.env['fleetone.tire.data.run'].create(dict({'reference_date':'2026-10-16'}, **extra))

    def test_full_pack_and_second_click_do_not_duplicate(self):
        run = self.make_run()
        run.action_generate()
        binding = run._bindings()
        self.assertEqual(run.asset_count, 288)
        self.assertEqual(len(binding['fleetone.tire.product']), 36)
        self.assertEqual(len(binding['fleetone.tire.retread']), 19)
        self.assertEqual(len(binding['fleetone.tire.inspection']), 89)
        self.assertEqual(len(binding['fleetone.tire.move']), 73)
        ids = binding['fleetone.tire']
        assets = self.env['fleetone.tire'].with_context(active_test=False).browse(ids)
        self.assertEqual(len(assets.filtered(lambda r: r.state == 'scrapped')), 1)
        self.assertEqual(len(assets.filtered(lambda r: r.custody_status == 'repair')), 72)
        self.assertTrue(all(r.actual_distance == 0 for r in assets))
        run.action_generate()
        self.assertEqual(run._bindings()['fleetone.tire'], ids)

    def test_preflight_conflict_does_not_create_partial_catalogue(self):
        self.env['fleetone.tire.category'].create({'code':'TP-EXISTING','name':'Existing owner'})
        run = self.make_run()
        before = self.env['fleetone.tire.product'].search_count([])
        with self.assertRaises(UserError):
            run.action_generate()
        self.assertEqual(run.state, 'draft')
        self.assertEqual(self.env['fleetone.tire.product'].search_count([]), before)

    def test_nonpositive_price_is_rejected_before_creation(self):
        run = self.make_run(heavy_truck_unit_cost=0)
        with self.assertRaises(UserError):
            run.action_generate()
        self.assertFalse(run.binding_json)
