"""ORM acceptance scenarios; requires an Odoo 19 test database."""
from datetime import datetime
from odoo.exceptions import AccessError, ValidationError
from .common import FluidCommonCase


class TestFluidCatalogue(FluidCommonCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = cls.env.ref('base.user_admin')
        cls.user.write({'group_ids': [(4, cls.env.ref('fleetone_fluid.group_fleetone_fluid_manager').id)]})
        cls.E = cls.env['res.company'].with_user(cls.user).sudo().with_company(cls.company).env
        cls.vehicle.with_env(cls.E).write({'fleetone_unit_id': 'FLDCAT01'})
        cls.category = cls.E['fleetone.fluid.category'].create({'code': 'TEST_LUBE', 'name': 'Test Lubricant'})
        cls.fluid_type.with_env(cls.E).write({'category_id': cls.category.id})
        cls.spec = cls.E['fleetone.fluid.specification'].create({'code': 'TEST_SPEC', 'name': 'Test Spec', 'fluid_type_id': cls.fluid_type.id})
        cls.product = cls.E['fleetone.fluid.product'].create({'code': 'TEST_PRODUCT', 'name': 'Test Product',
            'fluid_type_id': cls.fluid_type.id, 'uom_id': cls.uom.id, 'specification_ids': [(6, 0, cls.spec.ids)],
            'approval_reference': 'TEST-TDS', 'approved': True})
        cls.req = cls.E['fleetone.fluid.requirement'].create({'code': 'TEST_POINT', 'name': 'Test Reservoir',
            'target_scope': 'vehicle', 'vehicle_id': cls.vehicle.id, 'service_point': 'Engine sump',
            'fluid_type_id': cls.fluid_type.id, 'specification_id': cls.spec.id, 'preferred_product_id': cls.product.id,
            'uom_id': cls.uom.id, 'capacity': 6, 'interval_months': 6, 'operating_policy': 'Test fixture only'})

    def service(self, **extra):
        vals = {'requirement_id': self.req.id, 'fluid_product_id': self.product.id,
            'inventory_mode': 'external', 'external_unit_cost': 10, 'quantity': 6,
            'transaction_date': datetime(2026, 1, 15, 2, 0)}
        vals.update(extra)
        return self.E['fleetone.fluid.ticket'].create(vals)

    def test_category_code_normalization(self):
        record = self.E['fleetone.fluid.category'].create({'code': ' test_category ', 'name': 'Category'})
        self.assertEqual(record.code, 'TEST_CATEGORY')

    def test_product_approval_requires_evidence(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.E['fleetone.fluid.product'].create({'code': 'BAD_APPROVAL', 'name': 'Bad', 'fluid_type_id': self.fluid_type.id,
                'uom_id': self.uom.id, 'approved': True})

    def test_category_company_mismatch(self):
        other = self.env['res.company'].create({'name': 'Other Fluid Company'})
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.E['fleetone.fluid.specification'].create({'code': 'BAD_SCOPE', 'name': 'Bad Scope',
                'company_id': other.id, 'fluid_type_id': self.fluid_type.id})

    def test_replacement_freezes_calendar_due(self):
        ticket = self.service()
        ticket.action_post()
        self.assertEqual(str(ticket.next_service_date), '2026-07-15')
        self.assertTrue(ticket.policy_snapshot)
        self.req.write({'interval_months': 12})
        self.assertEqual(str(self.req.next_due_date), '2026-07-15')

    def test_topup_does_not_create_replacement_baseline(self):
        ticket = self.service(service_kind='top_up', quantity=0.5)
        ticket.action_post()
        self.assertFalse(ticket.next_service_date)
        self.assertEqual(self.req.status, 'no_baseline')

    def test_snapshot_cannot_be_injected(self):
        with self.assertRaises(AccessError), self.cr.savepoint():
            self.service(policy_snapshot='fake')

    def test_posted_policy_inputs_immutable(self):
        ticket = self.service(); ticket.action_post()
        with self.assertRaises(AccessError), self.cr.savepoint():
            ticket.write({'service_kind': 'top_up'})

    def test_quantity_outlier_requires_reason(self):
        ticket = self.service(quantity=8.5)
        with self.assertRaises(ValidationError), self.cr.savepoint():
            ticket.action_validate()
