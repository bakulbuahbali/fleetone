# -*- coding: utf-8 -*-
from odoo.tests import tagged
from .common import DashboardCase


@tagged("post_install", "-at_install")
class TestDashboardCore(DashboardCase):
    def test_executive_workspace_exists(self):
        self.assertTrue(self.executive.exists())

    def test_operations_workspace_exists(self):
        self.assertTrue(self.operations.exists())

    def test_executive_workspace_active(self):
        self.assertEqual(self.executive.state, "active")

    def test_operations_workspace_active(self):
        self.assertEqual(self.operations.state, "active")

    def test_executive_has_tiles(self):
        self.assertGreater(len(self.executive.tile_ids), 0)

    def test_operations_has_tiles(self):
        self.assertGreater(len(self.operations.tile_ids), 0)

    def test_workspace_code_uppercase(self):
        self.assertEqual(self.executive.code, self.executive.code.upper())

    def test_workspace_default_period(self):
        self.assertIn(self.executive.default_period, {"today","wtd","mtd","qtd","ytd","last_30","last_90"})

    def test_tile_sources_are_fixed(self):
        self.assertNotIn("model_name", self.Tile._fields)

    def test_tile_has_reporting_kpi(self):
        self.assertIn("reporting_kpi_id", self.Tile._fields)

    def test_tile_has_threshold_direction(self):
        self.assertIn("threshold_direction", self.Tile._fields)

    def test_metric_snapshot_is_company_scoped(self):
        self.assertIn("company_id", self.Snapshot._fields)

    def test_refresh_run_has_status(self):
        self.assertIn("state", self.Run._fields)

    def test_saved_view_model_registered(self):
        self.assertIn("fleetone.dashboard.saved.view", self.env.registry.models)

    def test_period_wizard_registered(self):
        self.assertIn("fleetone.dashboard.period.wizard", self.env.registry.models)

    def test_refresh_wizard_registered(self):
        self.assertIn("fleetone.dashboard.refresh.wizard", self.env.registry.models)

    def test_export_wizard_registered(self):
        self.assertIn("fleetone.dashboard.export.wizard", self.env.registry.models)

    def test_workspace_client_action_method(self):
        self.assertTrue(hasattr(self.executive, "action_open_dashboard"))

