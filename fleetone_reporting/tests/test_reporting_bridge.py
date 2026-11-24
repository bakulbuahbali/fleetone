
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError

from .common import ReportingCase
from ..models.common import internal_context


class TestReportingBridge(ReportingCase):
    def test_01_tracker_history_preserved_fields(self):
        model = self.env["fleetone.tracker.history"]
        for field in ("reporting_bridge_enabled", "reporting_bucket_date", "reporting_ready"):
            self.assertIn(field, model._fields)

    def test_02_tracker_history_preserved_methods(self):
        model = self.env["fleetone.tracker.history"]
        for method in ("_compute_reporting_bucket_date", "_compute_reporting_ready", "_prepare_reporting_bridge_payload", "action_push_to_reporting_bridge"):
            self.assertTrue(callable(getattr(model, method, None)))

    def test_03_tracker_unit_preserved_method(self):
        self.assertTrue(callable(getattr(self.env["fleetone.tracker.unit"], "_prepare_reporting_bridge_payload", None)))

    def test_04_tracker_bridge_model_exists(self):
        self.assertTrue(self.env.registry.get("fleetone.tracker.rate.report.bridge"))

    def test_05_tracker_bridge_original_fields(self):
        for field in ("company_id", "currency_id", "report_date", "tracker_rate_id", "tracker_rate_code", "tracker_rate_name", "location_id", "location_type", "history_count", "total_duration_hours", "total_effective_duration_hours", "total_billable_units", "total_should_have_earned", "prepared_for_actual_revenue_bridge"):
            self.assertIn(field, self.Bridge._fields)

    def test_06_tracker_bridge_hardened_fields(self):
        for field in ("total_actual_revenue_amount", "total_revenue_variance_amount", "last_built_at"):
            self.assertIn(field, self.Bridge._fields)

    def test_07_tracker_bridge_original_methods(self):
        self.assertTrue(callable(getattr(self.Bridge, "_prepare_bridge_vals_from_history", None)))
        self.assertTrue(callable(getattr(self.Bridge, "build_from_tracker_history", None)))

    def test_08_tracker_bridge_direct_create_blocked(self):
        with self.assertRaises(AccessError):
            self.Bridge.create({"company_id": self.company.id, "report_date": self.today, "tracker_rate_code": "TST"})

    def test_09_tracker_bridge_internal_create_allowed(self):
        row = self.Bridge.sudo().with_context(**internal_context()).create({"company_id": self.company.id, "report_date": self.today, "tracker_rate_code": "TST-INT"})
        self.assertTrue(row.exists())

    def test_10_tracker_bridge_direct_write_blocked(self):
        row = self.Bridge.sudo().with_context(**internal_context()).create({"company_id": self.company.id, "report_date": self.today, "tracker_rate_code": "TST-W"})
        with self.assertRaises(AccessError):
            row.with_env(self.env).write({"history_count": 3})

    def test_11_tracker_bridge_direct_unlink_blocked(self):
        row = self.Bridge.sudo().with_context(**internal_context()).create({"company_id": self.company.id, "report_date": self.today, "tracker_rate_code": "TST-U"})
        with self.assertRaises(AccessError):
            row.with_env(self.env).unlink()

    def test_12_contract_revenue_fields_available_to_reporting(self):
        model = self.env["fleetone.tracker.history"]
        self.assertIn("actual_revenue_amount", model._fields)
        self.assertIn("revenue_variance_amount", model._fields)

    def test_13_tracker_expected_revenue_field_available(self):
        self.assertIn("should_have_earned", self.env["fleetone.tracker.history"]._fields)

    def test_14_bridge_location_is_tracker_location(self):
        self.assertEqual(self.Bridge._fields["location_id"].comodel_name, "fleetone.tracker.location")

    def test_15_bridge_currency_related_company(self):
        self.assertEqual(self.Bridge._fields["currency_id"].related, "company_id.currency_id")


