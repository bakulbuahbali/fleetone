# -*- coding: utf-8 -*-
from datetime import datetime

from odoo.exceptions import AccessError, ValidationError
from odoo.tests import tagged

from .common import PayrollTimeCase


@tagged("post_install", "-at_install")
class TestDriverTime(PayrollTimeCase):
    def test_01_time_starts_draft(self):
        row = self.create_time()
        self.assertEqual(row.state, "draft")

    def test_02_employee_mirrors_driver(self):
        row = self.create_time()
        self.assertEqual(row.employee_id, self.driver.employee_id)

    def test_03_display_name_computed(self):
        row = self.create_time(time_type="training")
        self.assertIn(self.driver.name, row.display_name)

    def test_04_zero_hours_rejected(self):
        with self.assertRaises(ValidationError):
            self.create_time(hours=0.0)

    def test_05_range_computes_hours(self):
        row = self.create_time(
            duration_mode="range",
            start_datetime=datetime(2026, 8, 3, 8, 0),
            end_datetime=datetime(2026, 8, 3, 12, 30),
        )
        self.assertAlmostEqual(row.hours, 4.5)

    def test_06_invalid_range_rejected(self):
        with self.assertRaises(ValidationError):
            self.create_time(
                duration_mode="range",
                start_datetime=datetime(2026, 8, 3, 12, 0),
                end_datetime=datetime(2026, 8, 3, 8, 0),
            )

    def test_07_confirm(self):
        row = self.create_time()
        row.action_confirm()
        self.assertEqual(row.state, "confirmed")

    def test_08_approve(self):
        row = self.create_time()
        row.action_confirm()
        row.action_approve()
        self.assertEqual(row.state, "approved")
        self.assertTrue(row.approved_at)

    def test_09_approve_requires_confirmed(self):
        row = self.create_time()
        with self.assertRaises(ValidationError):
            row.action_approve()

    def test_10_cancel_draft(self):
        row = self.create_time()
        row.action_cancel()
        self.assertEqual(row.state, "cancelled")

    def test_11_reset_to_draft(self):
        row = self.create_time()
        row.action_confirm()
        row.action_approve()
        row.action_reset_to_draft()
        self.assertEqual(row.state, "draft")
        self.assertFalse(row.approved_at)

    def test_12_direct_state_write_blocked(self):
        row = self.create_time()
        with self.assertRaises(AccessError):
            row.write({"state": "approved"})

    def test_13_approved_entry_locked(self):
        row = self.create_time()
        row.action_confirm(); row.action_approve()
        with self.assertRaises(AccessError):
            row.write({"hours": 2.0})

    def test_14_closed_period_time_immutable(self):
        row = self.create_time()
        row.action_confirm(); row.action_approve()
        self.period.action_validate(); self.period._close_period("Closed")
        with self.assertRaises(AccessError):
            row.write({"notes": "late"})

