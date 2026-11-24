# -*- coding: utf-8 -*-
from datetime import date

from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import tagged

from .common import PayrollTimeCase


@tagged("post_install", "-at_install")
class TestPayrollPeriod(PayrollTimeCase):
    def test_01_period_starts_draft(self):
        self.assertEqual(self.period.state, "draft")

    def test_02_period_reference_generated(self):
        self.assertTrue(self.period.name and self.period.name != "New")

    def test_03_line_reference_generated(self):
        self.assertTrue(self.line.name and self.line.name != "New")

    def test_04_period_totals(self):
        self.assertAlmostEqual(self.period.regular_hours, 8.0)
        self.assertAlmostEqual(self.period.overtime_hours, 2.0)
        self.assertAlmostEqual(self.period.payroll_hours, 10.0)

    def test_05_overtime_cost_formula(self):
        self.assertAlmostEqual(self.line.regular_cost, 160.0)
        self.assertAlmostEqual(self.line.overtime_cost, 60.0)
        self.assertAlmostEqual(self.line.total_cost, 220.0)

    def test_06_invalid_period_range_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.payroll.period"].create({
                "date_start": date(2026, 8, 10),
                "date_end": date(2026, 8, 1),
            })

    def test_07_line_outside_period_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.payroll.time.line"].create({
                "period_id": self.period.id,
                "work_date": date(2026, 8, 9),
                "driver_id": self.driver.id,
                "regular_hours": 1.0,
            })

    def test_08_zero_total_hours_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.payroll.time.line"].create({
                "period_id": self.period.id,
                "work_date": date(2026, 8, 4),
                "driver_id": self.driver.id,
                "regular_hours": 0.0,
                "overtime_hours": 0.0,
            })

    def test_09_low_overtime_multiplier_rejected(self):
        with self.assertRaises(ValidationError):
            self.line.write({"overtime_multiplier": 0.5})

    def test_10_negative_cost_rate_rejected(self):
        with self.assertRaises(ValidationError):
            self.line.write({"cost_rate": -1.0})

    def test_11_validate_requires_lines(self):
        period = self.env["fleetone.payroll.period"].create({
            "date_start": date(2026, 8, 8), "date_end": date(2026, 8, 9)
        })
        with self.assertRaises(ValidationError):
            period.action_validate()

    def test_12_validate_blocks_pending_time_tracker(self):
        self.create_time(hours=1.0)
        with self.assertRaises(ValidationError):
            self.period.action_validate()

    def test_13_validate_locks_lines(self):
        time_row = self.create_time(hours=1.0)
        time_row.action_confirm()
        time_row.action_approve()
        self.period.action_validate()
        self.assertEqual(self.period.state, "validated")
        with self.assertRaises(AccessError):
            self.line.write({"regular_hours": 7.0})

    def test_14_back_to_draft_unlocks_period(self):
        self.period.action_validate()
        self.period.action_back_to_draft()
        self.assertEqual(self.period.state, "draft")
        self.line.write({"regular_hours": 7.0})
        self.assertEqual(self.line.regular_hours, 7.0)

    def test_15_close_requires_validated(self):
        with self.assertRaises(UserError):
            self.period._close_period("Reviewed")

    def test_16_close_freezes_period(self):
        self.period.action_validate()
        self.period._close_period("Payroll review completed")
        self.assertEqual(self.period.state, "closed")
        self.assertTrue(self.period.closed_at)
        with self.assertRaises(AccessError):
            self.period.write({"note": "late edit"})

