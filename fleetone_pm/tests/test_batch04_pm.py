# -*- coding: utf-8 -*-
from odoo.tests import tagged
from odoo.exceptions import ValidationError
from .common import FleetOnePMCase

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04PM(FleetOnePMCase):
    def test_repeat_repair_service_does_not_advance_schedule_twice(self):
        values = {'source_model': 'fleetone.repair.order', 'source_res_id': 901,
                  'actual_miles': 10, 'actual_hours': 2, 'actual_other': 0}
        first = self.schedule._complete_with_values(values, internal_owner=True)
        last_service = self.schedule.last_service_date
        second = self.schedule._complete_with_values(values, internal_owner=True)
        self.assertEqual(first, second)
        self.assertEqual(self.schedule.last_service_date, last_service)
        self.assertEqual(self.env['fleetone.pm.completion'].search_count([
            ('schedule_id', '=', self.schedule.id), ('source_model', '=', 'fleetone.repair.order'),
            ('source_res_id', '=', 901)]), 1)

    def test_repeat_repair_service_different_value_is_rejected(self):
        values = {'source_model': 'fleetone.repair.order', 'source_res_id': 902, 'actual_miles': 10}
        self.schedule._complete_with_values(values, internal_owner=True)
        with self.assertRaises(ValidationError):
            self.schedule._complete_with_values({**values, 'actual_miles': 11}, internal_owner=True)
