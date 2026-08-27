# -*- coding: utf-8 -*-
from odoo.tests import tagged
from .common import DashboardCase


@tagged("post_install", "-at_install")
class TestDashboardIntegrations(DashboardCase):
    def test_reporting_kpi_model_available(self):
        self.assertIn("fleetone.reporting.kpi", self.env.registry.models)

    def test_reporting_snapshot_model_available(self):
        self.assertIn("fleetone.reporting.kpi.snapshot", self.env.registry.models)

    def test_reporting_run_model_available(self):
        self.assertIn("fleetone.reporting.run", self.env.registry.models)

    def test_reporting_line_model_available(self):
        self.assertIn("fleetone.reporting.line", self.env.registry.models)

    def test_reporting_tracker_bridge_available(self):
        self.assertIn("fleetone.tracker.rate.report.bridge", self.env.registry.models)

    def test_alert_event_model_available(self):
        self.assertIn("fleetone.alert.event", self.env.registry.models)

    def test_unit_total_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_unit_total"))

    def test_maintenance_cost_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_maintenance_cost"))

    def test_pm_overdue_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_pm_overdue"))

    def test_open_repair_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_open_repair"))

    def test_fuel_anomaly_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_fuel_anomaly"))

    def test_inventory_value_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_inventory_value"))

    def test_tire_attention_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_tire_attention"))

    def test_compliance_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_compliance_issue"))

    def test_contract_expiring_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_contract_expiring"))

    def test_insurance_expiring_kpi_ref(self):
        self.assertTrue(self.env.ref("fleetone_reporting.kpi_insurance_expiring"))

    def test_tracker_unit_inherit_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_fleetone_tracker_unit_form_inherit_dashboard"))

    def test_dashboard_pdf_report_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.action_report_dashboard_workspace"))

