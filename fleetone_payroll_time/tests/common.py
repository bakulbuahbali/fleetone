# -*- coding: utf-8 -*-
from datetime import date

from odoo.tests.common import TransactionCase


class PayrollTimeCase(TransactionCase):
    """Small, deterministic runtime fixture using only #28-owned transactions."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.driver = cls.env["fleetone.driver"].create({
            "name": "Payroll Test Mechanic",
            "company_id": cls.company.id,
            "is_mechanic": True,
            "ro_billing_rate": 75.0,
        })
        cls.period = cls.env["fleetone.payroll.period"].create({
            "company_id": cls.company.id,
            "date_start": date(2026, 8, 1),
            "date_end": date(2026, 8, 7),
        })
        cls.line = cls.env["fleetone.payroll.time.line"].create({
            "period_id": cls.period.id,
            "work_date": date(2026, 8, 3),
            "driver_id": cls.driver.id,
            "regular_hours": 8.0,
            "overtime_hours": 2.0,
            "overtime_multiplier": 1.5,
            "cost_rate": 20.0,
        })

    def create_time(self, **overrides):
        vals = {
            "driver_id": self.driver.id,
            "date": date(2026, 8, 3),
            "time_type": "admin",
            "duration_mode": "hours",
            "hours": 1.0,
            "period_id": self.period.id,
        }
        vals.update(overrides)
        return self.env["fleetone.driver.time"].create(vals)

