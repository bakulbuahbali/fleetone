from psycopg2 import IntegrityError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError, ValidationError


@tagged('post_install', '-at_install', 'fleetone_tire_catalogue')
class TestTireCatalogue(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.category = cls.env['fleetone.tire.category'].create({'code': 'TC-HEAVY', 'name': 'Heavy Truck'})
        cls.type = cls.env['fleetone.tire.type'].create({'code': 'TC-DRIVE', 'name': 'Drive', 'category_id': cls.category.id, 'application': 'drive'})
        cls.spec = cls.env['fleetone.tire.specification'].create({'code': 'TC-SPEC', 'name': '315/80 R22.5', 'type_id': cls.type.id, 'size': '315/80 R22.5', 'width_mm': 315, 'aspect_ratio': 80})
        cls.manufacturer = cls.env['fleetone.tire.manufacturer'].create({'code': 'TC-MFG', 'name': 'Test Maker'})
        cls.brand = cls.env['fleetone.tire.brand'].create({'code': 'TC-BRAND', 'name': 'Demo Brand', 'manufacturer_id': cls.manufacturer.id})
        cls.pattern = cls.env['fleetone.tire.pattern'].create({'code': 'TC-PAT', 'name': 'Demo Drive', 'brand_id': cls.brand.id, 'application': 'drive'})
        cls.definition = cls.env['fleetone.tire.definition'].create({'code': 'TC-DEF', 'name': 'Drive 315', 'size': cls.spec.size, 'application': 'drive'})
        cls.product = cls.env['fleetone.tire.product'].create({'code': 'TC-PROD', 'name': 'Demo Drive Product', 'specification_id': cls.spec.id, 'pattern_id': cls.pattern.id, 'definition_id': cls.definition.id, 'expected_life_km': 100000, 'original_tread_depth': 18, 'minimum_tread_depth': 4})
        cls.warehouse = cls.env['fleetone.tire.location'].create({'code': 'TC-WH', 'name': 'Rack A', 'location_kind': 'inventory'})
        cls.repair = cls.env['fleetone.tire.location'].create({'code': 'TC-REPAIR', 'name': 'Internal Repair', 'location_kind': 'repair', 'address': 'Bay 2'})

    def asset(self, **extra):
        return self.env['fleetone.tire'].create(dict({'tire_product_id': self.product.id, 'location_id': self.warehouse.id}, **extra))

    def test_product_seeds_asset_without_creating_stock(self):
        tire = self.asset()
        self.assertEqual(tire.definition_id, self.definition)
        self.assertEqual(tire.manufacturer_id, self.manufacturer)
        self.assertEqual(tire.current_tread_depth, 18)
        self.assertEqual(tire.anticipated_distance, 100000)
        self.assertEqual(tire.custody_status, 'inventory')
        self.assertFalse(tire.vehicle_id)

    def test_revision_blocks_retroactive_spec_change(self):
        with self.assertRaises(UserError):
            self.spec.write({'size': '11R22.5'})

    def test_cannot_mix_company_in_type(self):
        other = self.env['res.company'].create({'name': 'TC Other Company'})
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.env['fleetone.tire.type'].create({'company_id': other.id, 'code': 'TC-OTHER', 'name': 'Invalid', 'category_id': self.category.id})

    def test_cannot_mismatch_legacy_definition(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.definition2 = self.env['fleetone.tire.definition'].create({'code': 'TC-BADDEF', 'name': 'Wrong size', 'size': '11R22.5', 'application': 'drive'})
            self.product.copy({'code': 'TC-BADPROD', 'definition_id': self.definition2.id})

    def test_serial_normalizes_and_is_unique(self):
        t = self.asset(manufacturer_serial=' abc-123 ')
        self.assertEqual(t.manufacturer_serial, 'ABC-123')
        with self.assertRaises((IntegrityError, ValidationError)), self.cr.savepoint():
            self.asset(manufacturer_serial='ABC-123')

    def test_relocate_records_repair_custody_and_no_mileage(self):
        t = self.asset()
        self.env['fleetone.tire.move.wizard'].create({'tire_id': t.id, 'operation': 'relocate', 'target_location_id': self.repair.id, 'note': 'Dispatch TC-01'}).action_confirm()
        self.assertEqual(t.custody_status, 'repair')
        self.assertEqual(t.state, 'inventory')
        self.assertEqual(t.actual_distance, 0)
        self.assertEqual(t.move_ids.operation, 'relocate')
        with self.assertRaises(UserError):
            t.write({'manufacturer_serial': 'CHANGED'})

    def test_relocation_requires_reference(self):
        t = self.asset()
        w = self.env['fleetone.tire.move.wizard'].create({'tire_id': t.id, 'operation': 'relocate', 'target_location_id': self.repair.id})
        with self.assertRaises(UserError):
            w.action_confirm()

    def test_batch_register_is_idempotent_for_same_wizard(self):
        w = self.env['fleetone.tire.asset.batch.wizard'].create({'tire_product_id': self.product.id, 'location_id': self.warehouse.id, 'quantity': 20, 'unit_cost': 5500000, 'note': 'Opening TC'})
        w.action_confirm()
        ids = w.created_tire_ids.ids
        w.action_confirm()
        self.assertEqual(len(ids), 20)
        self.assertEqual(w.created_tire_ids.ids, ids)
        self.assertEqual(len(set(w.created_tire_ids.mapped('tire_id'))), 20)

    def test_batch_quantity_bound(self):
        w = self.env['fleetone.tire.asset.batch.wizard'].create({'tire_product_id': self.product.id, 'location_id': self.warehouse.id, 'quantity': 0, 'note': 'Invalid'})
        with self.assertRaises(ValidationError):
            w.action_confirm()

    def test_warranty_and_manufacturing_validation(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.asset(manufacturing_week=54, manufacturing_year=2026)
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.asset(warranty_start='2026-10-16', warranty_end='2026-09-01')

    def test_nonretreadable_requires_zero_limit(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.product.write({'retreadable': False, 'maximum_retread_count': 2})

    def test_similar_asset_has_new_serial_and_fresh_tread(self):
        t = self.asset(manufacturer_serial='TC-ORIGINAL')
        t.write({'current_tread_depth': 8})
        copy = t.copy()
        self.assertNotEqual(t.tire_id, copy.tire_id)
        self.assertFalse(copy.manufacturer_serial)
        self.assertEqual(copy.current_tread_depth, 18)

    def test_zero_tread_is_replace_with_positive_limit(self):
        tire = self.asset()
        tire.write({'current_tread_depth': 0})
        self.assertEqual(tire.condition_state, 'replace')

    def test_occupied_warehouse_cannot_change_company(self):
        self.asset()
        other = self.env['res.company'].create({'name': 'TC Warehouse Other'})
        with self.assertRaises(UserError):
            self.warehouse.write({'company_id': other.id})
