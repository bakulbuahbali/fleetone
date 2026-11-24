# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import PayrollTimeCase


@tagged("post_install", "-at_install")
class TestProductivity(PayrollTimeCase):
    def test_01_refresh_creates_snapshot(self):
        self.period.action_refresh_productivity()
        self.assertEqual(len(self.period.productivity_ids), 1)

    def test_02_payroll_hours_snapshot(self):
        self.period.action_refresh_productivity()
        self.assertAlmostEqual(self.period.productivity_ids.payroll_hours, 10.0)

    def test_03_no_repair_yields_zero_productivity(self):
        self.period.action_refresh_productivity()
        self.assertAlmostEqual(self.period.productivity_ids.productivity_percent, 0.0)

    def test_04_unaccounted_without_nonrepair(self):
        self.period.action_refresh_productivity()
        self.assertAlmostEqual(self.period.productivity_ids.unaccounted_hours, 10.0)

    def test_05_approved_nonrepair_improves_coverage(self):
        row = self.create_time(hours=2.0)
        row.action_confirm(); row.action_approve()
        self.period.action_refresh_productivity()
        snap = self.period.productivity_ids
        self.assertAlmostEqual(snap.non_repair_hours, 2.0)
        self.assertAlmostEqual(snap.coverage_percent, 20.0)

    def test_06_snapshot_direct_create_blocked_without_owner_token(self):
        model = self.env["fleetone.payroll.productivity"].with_user(self.env.ref("base.user_admin"))
        # Admin is not superuser in normal access semantics; snapshot owner still rejects ordinary create.
        if not model.env.su:
            with self.assertRaises(AccessError):
                model.create({"period_id": self.period.id, "driver_id": self.driver.id})

    def test_07_refresh_replaces_snapshot_not_duplicates(self):
        self.period.action_refresh_productivity()
        first_id = self.period.productivity_ids.id
        self.period.action_refresh_productivity()
        self.assertEqual(len(self.period.productivity_ids), 1)
        self.assertNotEqual(self.period.productivity_ids.id, first_id)

    def test_08_closed_snapshot_cannot_refresh(self):
        self.period.action_validate(); self.period._close_period("Reviewed")
        with self.assertRaises(AccessError):
            self.period.action_refresh_productivity()

    def test_09_period_average_uses_snapshot(self):
        self.period.action_refresh_productivity()
        self.assertAlmostEqual(self.period.average_productivity_percent, 0.0)

    def test_10_productivity_actions_are_scoped(self):
        self.period.action_refresh_productivity()
        action = self.period.productivity_ids.action_view_payroll_entries()
        self.assertEqual(action["res_model"], "fleetone.payroll.time.line")
        self.assertIn(("period_id", "=", self.period.id), action["domain"])

