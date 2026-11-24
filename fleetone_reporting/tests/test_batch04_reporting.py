
# -*- coding: utf-8 -*-
from datetime import date
from odoo.tests import tagged
from odoo.tests.common import TransactionCase

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04Reporting(TransactionCase):
    def test_all_expired_includes_dates_before_range_start(self):
        run = self.env['fleetone.reporting.run'].new({'report_id': self.env.ref('fleetone_reporting.report_catalog_vehicle_license').id,
            'date_from': date(2026, 10, 1), 'date_to': date(2026, 10, 13), 'expiry_scope': 'all_expired'})
        self.assertEqual(run._date_domain(self.env['fleetone.unit.license'], 'expiry_date'),
            [('expiry_date', '<', date(2026, 10, 13))])

    def test_warning_uses_report_end_date(self):
        run = self.env['fleetone.reporting.run'].new({'report_id': self.env.ref('fleetone_reporting.report_catalog_vehicle_license').id,
            'date_from': date(2026, 10, 1), 'date_to': date(2026, 10, 13), 'expiry_warning_days': 30})
        medical = self.env['fleetone.driver.medical'].new({'expiry_date': date(2026, 10, 20)})
        self.assertEqual(run._expiry_flags(medical), (False, True))

    def test_saved_filter_preserves_expiry_and_actual_date_basis(self):
        saved = self.env['fleetone.reporting.saved.filter'].new({'expiry_scope': 'attention', 'expiry_warning_days': 60, 'repair_date_basis': 'close_date'})
        values = saved._batch_filter_values()
        self.assertEqual(values['expiry_scope'], 'attention')
        self.assertEqual(values['expiry_warning_days'], 60)
        self.assertEqual(values['repair_date_basis'], 'close_date')

