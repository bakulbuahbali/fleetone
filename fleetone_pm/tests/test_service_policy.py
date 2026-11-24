from datetime import date
from odoo.tests import tagged
from odoo.exceptions import ValidationError
from .common import FleetOnePMCase

@tagged('post_install', '-at_install', 'fleetone_oil_service')
class TestServicePolicy(FleetOnePMCase):
    def test_calendar_months_propagate_from_template(self):
        self.template_line.with_user(self.pm_manager).write({'interval_days': 0, 'interval_months': 6})
        self.pm_group.with_user(self.pm_manager)._sync_vehicle_schedule(self.vehicle)
        self.assertEqual(self.schedule.interval_months, 6)
        self.assertEqual(self.schedule.interval_days, 0)

    def test_month_only_schedule_is_accepted(self):
        code = self._new_repair_code('MONTH', 'Calendar service')
        schedule = self.env['fleetone.vehicle.pm.schedule'].with_user(self.pm_manager).create({
            'vehicle_id': self.vehicle.id, 'repair_code_id': code.id, 'repair_code': code.code,
            'interval_months': 6, 'interval_days': 0, 'schedule_start_date': date(2026, 10, 14)})
        schedule._internal_write({'schedule_start_date': date(2026, 10, 14)})
        self.assertEqual(schedule.next_due_date, date(2027, 4, 14))

    def test_conflicting_calendar_units_are_rejected(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.schedule.with_user(self.pm_manager).write({'interval_months': 6, 'interval_days': 180})

    def test_enabled_policy_requires_product_quantity_uom(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self.schedule.with_user(self.pm_manager).write({'service_policy_enabled': True})

    def test_next_due_uses_applied_policy_not_future_policy(self):
        from odoo import fields
        uom = self.env.ref('uom.product_uom_unit')
        product = self.env['product.product'].create({'name': 'Policy snapshot test product', 'uom_id': uom.id})
        schedule = self.schedule.with_user(self.pm_manager)
        schedule.write({'interval_days': 0, 'interval_months': 6, 'interval_miles': 10000,
            'service_policy_enabled': True, 'service_product_id': product.id,
            'service_uom_id': uom.id, 'expected_service_quantity': 6})
        schedule._initialize_history_with_values({'completion_date': fields.Date.context_today(schedule),
            'actual_miles': 100, 'note': 'Explicit historical baseline for test.'})
        old_date = schedule.next_due_date
        self.assertEqual(schedule.next_due_miles, 10100)
        schedule.write({'interval_months': 12, 'interval_miles': 15000})
        self.assertEqual(schedule.next_due_date, old_date)
        self.assertEqual(schedule.next_due_miles, 10100)
