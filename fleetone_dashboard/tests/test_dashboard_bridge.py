# -*- coding: utf-8 -*-
from odoo.tests import tagged
from .common import DashboardCase


@tagged("post_install", "-at_install")
class TestDashboardBridge(DashboardCase):
    def test_tracker_unit_dashboard_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_dashboard_bridge_payload"))

    def test_tracker_bridge_model_registered(self):
        self.assertIn("fleetone.tracker.rate.dashboard.bridge", self.env.registry.models)

    def test_tracker_bridge_original_company_field(self):
        self.assertIn("company_id", self.Bridge._fields)

    def test_tracker_bridge_original_currency_field(self):
        self.assertIn("currency_id", self.Bridge._fields)

    def test_tracker_bridge_original_snapshot_date_field(self):
        self.assertIn("snapshot_date", self.Bridge._fields)

    def test_tracker_bridge_original_history_count(self):
        self.assertIn("total_history_count", self.Bridge._fields)

    def test_tracker_bridge_original_expected_revenue(self):
        self.assertIn("total_should_have_earned", self.Bridge._fields)

    def test_tracker_bridge_original_billable_units(self):
        self.assertIn("total_billable_units", self.Bridge._fields)

    def test_tracker_bridge_original_average(self):
        self.assertIn("average_should_have_earned", self.Bridge._fields)

    def test_tracker_bridge_original_top_location(self):
        self.assertIn("highest_location_id", self.Bridge._fields)

    def test_tracker_bridge_original_top_location_amount(self):
        self.assertIn("highest_location_amount", self.Bridge._fields)

    def test_tracker_bridge_original_top_rate(self):
        self.assertIn("highest_rate_id", self.Bridge._fields)

    def test_tracker_bridge_original_top_rate_amount(self):
        self.assertIn("highest_rate_amount", self.Bridge._fields)

    def test_tracker_bridge_original_variance_flag(self):
        self.assertIn("prepared_for_variance_analysis", self.Bridge._fields)

    def test_tracker_bridge_rebuild_method(self):
        self.assertTrue(hasattr(self.Bridge, "rebuild_snapshot"))

    def test_tracker_bridge_actual_revenue_extension(self):
        self.assertIn("total_actual_revenue_amount", self.Bridge._fields)

    def test_tracker_bridge_variance_extension(self):
        self.assertIn("total_revenue_variance_amount", self.Bridge._fields)

