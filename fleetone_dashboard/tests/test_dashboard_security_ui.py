# -*- coding: utf-8 -*-
from odoo.tests import tagged
from .common import DashboardCase


@tagged("post_install", "-at_install")
class TestDashboardSecurityUi(DashboardCase):
    def test_historical_acl_xmlid_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.access_fleetone_dashboard_fleetone_dashboard"))

    def test_viewer_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.group_fleetone_dashboard_viewer"))

    def test_analyst_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.group_fleetone_dashboard_analyst"))

    def test_auditor_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.group_fleetone_dashboard_auditor"))

    def test_manager_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.group_fleetone_dashboard_manager"))

    def test_admin_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.group_fleetone_dashboard_admin"))

    def test_client_action_exists(self):
        self.assertEqual(self.env.ref("fleetone_dashboard.action_fleetone_dashboard_client").tag, "fleetone_dashboard.enterprise_dashboard")

    def test_workspace_search_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_workspace_search"))

    def test_tile_search_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_tile_search"))

    def test_snapshot_search_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_metric_snapshot_search"))

    def test_refresh_search_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_refresh_run_search"))

    def test_saved_view_search_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_saved_view_search"))

    def test_tracker_bridge_search_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_tracker_rate_dashboard_bridge_search"))

    def test_metric_graph_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_metric_snapshot_graph"))

    def test_metric_pivot_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_metric_snapshot_pivot"))

    def test_refresh_graph_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_dashboard_refresh_run_graph"))

    def test_tracker_graph_exists(self):
        self.assertTrue(self.env.ref("fleetone_dashboard.view_tracker_rate_dashboard_bridge_graph"))

