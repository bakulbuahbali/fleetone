# -*- coding: utf-8 -*-

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneCostAnalytics(TransactionCase):

    def test_01_dimension_code_normalizes(self):
        record = self.env["fleetone.cost.dimension"].create({
            "dimension_type": "department",
            "code": " maint ",
            "name": "Maintenance",
        })
        self.assertEqual(record.code, "MAINT")

    def test_02_duplicate_dimension_rejected(self):
        Dimension = self.env["fleetone.cost.dimension"]
        Dimension.create({
            "dimension_type": "project",
            "code": "P1",
            "name": "Project 1",
        })
        with self.assertRaises(ValidationError):
            Dimension.create({
                "dimension_type": "project",
                "code": "P1",
                "name": "Duplicate",
            })

    def test_03_analytics_invalid_month_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.cost.analytics"].create({
                "year": 2026,
                "month": 13,
                "period_start": "2026-01-01",
                "period_end": "2026-01-31",
                "source": "service",
                "company_id": self.env.company.id,
            })

    def test_04_period_bounds(self):
        start, end = self.env["fleetone.cost.analytics"]._period_bounds(2026, 2)
        self.assertEqual(str(start), "2026-02-01")
        self.assertEqual(str(end), "2026-02-28")

    def test_05_native_contract_vendor_field_is_insurer(self):
        Analytics = self.env["fleetone.cost.analytics"]
        self.assertEqual(
            Analytics._vendor_field(self.env["fleet.vehicle.log.contract"]),
            "insurer_id",
        )


    def test_06_empty_dimensions_are_exact_in_drilldown(self):
        row = self.env["fleetone.cost.analytics"].create({
            "year": 2026, "month": 10,
            "period_start": "2026-10-01", "period_end": "2026-10-31",
            "source": "service", "company_id": self.env.company.id,
        })
        model, domain = row._source_domain()
        for name in ("vehicle_id", "cost_code_id", "department_id", "location_id"):
            self.assertIn((name, "=", False), domain)
        vendor_field = row._vendor_field(model)
        if vendor_field:
            self.assertIn((vendor_field, "=", False), domain)
