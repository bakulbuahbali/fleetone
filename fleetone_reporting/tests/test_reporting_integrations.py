
# -*- coding: utf-8 -*-
from .common import ReportingCase
from ..models.kpi import KPI_SOURCE_SELECTION


class TestReportingIntegrations(ReportingCase):
    def test_01_kpi_catalog_count(self): self.assertEqual(len(KPI_SOURCE_SELECTION), 15)
    def test_02_kpi_seed_codes_match_source_selection(self): self.assertEqual(set(self.Kpi.search([("company_id", "=", False)]).mapped("source_code")), {k for k, _ in KPI_SOURCE_SELECTION})
    def test_03_kpi_snapshot_freezes_direction(self): self.assertIn("direction_snapshot", self.Snapshot._fields)
    def test_04_kpi_snapshot_freezes_target_enabled(self): self.assertIn("target_enabled_snapshot", self.Snapshot._fields)
    def test_05_vehicle_reporting_smart_count_field(self): self.assertIn("fleetone_reporting_run_count", self.env["fleet.vehicle"]._fields)
    def test_06_vehicle_reporting_smart_action(self): self.assertTrue(callable(getattr(self.env["fleet.vehicle"], "action_open_fleetone_reporting_runs", None)))
    def test_07_tracker_history_reporting_view_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.view_tracker_history_form_inherit_reporting"))
    def test_08_vehicle_reporting_view_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.fleet_vehicle_form_inherit_reporting"))
    def test_09_settings_view_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.res_config_settings_view_form_inherit_fleetone_reporting"))
    def test_10_default_range_setting_field(self): self.assertIn("fleetone_reporting_default_range_days", self.env["res.config.settings"]._fields)
    def test_11_run_line_limit_setting_field(self): self.assertIn("fleetone_reporting_run_line_limit", self.env["res.config.settings"]._fields)
    def test_12_auto_kpi_setting_field(self): self.assertIn("fleetone_reporting_auto_kpi_snapshot", self.env["res.config.settings"]._fields)
    def test_13_auto_schedule_setting_field(self): self.assertIn("fleetone_reporting_auto_schedule", self.env["res.config.settings"]._fields)
    def test_14_report_run_wizard_action_exists(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_run_wizard").res_model, "fleetone.reporting.run.wizard")
    def test_15_kpi_refresh_wizard_action_exists(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_kpi_refresh_wizard").res_model, "fleetone.reporting.kpi.refresh.wizard")
    def test_16_schedule_wizard_action_exists(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_schedule_wizard").res_model, "fleetone.reporting.schedule.wizard")
    def test_17_cost_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.cost.analytics"))
    def test_18_repair_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.repair.order"))
    def test_19_fuel_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.fuel.ticket"))
    def test_20_inventory_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.inventory.master"))
    def test_21_tire_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.tire"))
    def test_22_trip_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.trip"))
    def test_23_contract_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.contract"))
    def test_24_insurance_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.insurance.policy"))
    def test_25_compliance_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.compliance.violation"))
    def test_26_alert_source_model_installed(self): self.assertTrue(self.env.registry.get("fleetone.alert.event"))


