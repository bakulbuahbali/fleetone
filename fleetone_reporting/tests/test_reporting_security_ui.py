
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError

from .common import ReportingCase
from ..models.common import internal_context


class TestReportingSecurityUI(ReportingCase):
    def test_01_viewer_group_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.group_fleetone_reporting_viewer"))
    def test_02_analyst_group_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.group_fleetone_reporting_analyst"))
    def test_03_auditor_group_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.group_fleetone_reporting_auditor"))
    def test_04_manager_group_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.group_fleetone_reporting_manager"))
    def test_05_admin_group_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.group_fleetone_reporting_admin"))

    def test_06_historical_acl_external_id_exists(self):
        self.assertTrue(self.env.ref("fleetone_reporting.access_fleetone_reporting_fleetone_reporting"))

    def test_07_reporting_root_menu_exists(self): self.assertTrue(self.env.ref("fleetone_reporting.menu_fleetone_reporting_root"))
    def test_08_run_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_run").res_model, "fleetone.reporting.run")
    def test_09_line_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_line").res_model, "fleetone.reporting.line")
    def test_10_catalog_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_report").res_model, "fleetone.reporting.report")
    def test_11_kpi_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_kpi").res_model, "fleetone.reporting.kpi")
    def test_12_snapshot_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_kpi_snapshot").res_model, "fleetone.reporting.kpi.snapshot")
    def test_13_schedule_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_schedule").res_model, "fleetone.reporting.schedule")
    def test_14_saved_filter_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_reporting_saved_filter").res_model, "fleetone.reporting.saved.filter")
    def test_15_bridge_action_model(self): self.assertEqual(self.env.ref("fleetone_reporting.action_tracker_rate_report_bridge").res_model, "fleetone.tracker.rate.report.bridge")

    def test_16_search_views_exist_for_every_owned_persistent_model(self):
        ids = ("view_reporting_report_search", "view_reporting_run_search", "view_reporting_line_search", "view_reporting_saved_filter_search", "view_reporting_schedule_search", "view_reporting_kpi_search", "view_reporting_kpi_snapshot_search", "view_tracker_rate_report_bridge_search")
        for xmlid in ids: self.assertTrue(self.env.ref("fleetone_reporting." + xmlid), xmlid)

    def test_17_list_views_exist_for_every_owned_persistent_model(self):
        ids = ("view_reporting_report_list", "view_reporting_run_list", "view_reporting_line_list", "view_reporting_saved_filter_list", "view_reporting_schedule_list", "view_reporting_kpi_list", "view_reporting_kpi_snapshot_list", "view_tracker_rate_report_bridge_list")
        for xmlid in ids: self.assertTrue(self.env.ref("fleetone_reporting." + xmlid), xmlid)

    def test_18_form_views_exist_for_every_owned_persistent_model(self):
        ids = ("view_reporting_report_form", "view_reporting_run_form", "view_reporting_line_form", "view_reporting_saved_filter_form", "view_reporting_schedule_form", "view_reporting_kpi_form", "view_reporting_kpi_snapshot_form", "view_tracker_rate_report_bridge_form")
        for xmlid in ids: self.assertTrue(self.env.ref("fleetone_reporting." + xmlid), xmlid)

    def test_19_run_pivot_and_graph_exist(self):
        self.assertTrue(self.env.ref("fleetone_reporting.view_reporting_run_pivot")); self.assertTrue(self.env.ref("fleetone_reporting.view_reporting_run_graph"))

    def test_20_line_pivot_and_graph_exist(self):
        self.assertTrue(self.env.ref("fleetone_reporting.view_reporting_line_pivot")); self.assertTrue(self.env.ref("fleetone_reporting.view_reporting_line_graph"))

    def test_21_snapshot_pivot_and_graph_exist(self):
        self.assertTrue(self.env.ref("fleetone_reporting.view_reporting_kpi_snapshot_pivot")); self.assertTrue(self.env.ref("fleetone_reporting.view_reporting_kpi_snapshot_graph"))

    def test_22_bridge_pivot_and_graph_exist(self):
        self.assertTrue(self.env.ref("fleetone_reporting.view_tracker_rate_report_bridge_pivot")); self.assertTrue(self.env.ref("fleetone_reporting.view_tracker_rate_report_bridge_graph"))

    def test_23_run_statusbar_has_full_workflow(self):
        self.assertEqual(set(dict(self.Run._fields["state"].selection)), {"draft", "running", "done", "failed", "cancelled"})

    def test_24_schedule_statusbar_contract(self):
        model = self.env["fleetone.reporting.schedule"]
        self.assertEqual(set(dict(model._fields["state"].selection)), {"active", "paused"})

    def test_25_line_direct_create_blocked(self):
        run = self.make_run()
        with self.assertRaises(AccessError):
            self.Line.create({"run_id": run.id, "source_model": "res.company", "source_res_id": self.company.id})

    def test_26_line_direct_write_blocked(self):
        line = self.make_internal_line(self.make_run())
        with self.assertRaises(AccessError): line.with_env(self.env).write({"note": "bypass"})

    def test_27_line_direct_unlink_blocked(self):
        line = self.make_internal_line(self.make_run())
        with self.assertRaises(AccessError): line.with_env(self.env).unlink()

    def test_28_snapshot_direct_create_blocked(self):
        kpi = self.Kpi.search([], limit=1)
        with self.assertRaises(AccessError):
            self.Snapshot.create({"kpi_id": kpi.id, "company_id": self.company.id, "snapshot_date": self.today, "direction_snapshot": "neutral"})

    def test_29_snapshot_direct_write_blocked_even_if_internal(self):
        kpi = self.Kpi.search([], limit=1)
        snap = self.Snapshot.sudo().with_context(**internal_context()).create({"kpi_id": kpi.id, "company_id": self.company.id, "snapshot_date": self.today, "direction_snapshot": "neutral"})
        with self.assertRaises(AccessError): snap.sudo().with_context(**internal_context()).write({"note": "changed"})

    def test_30_snapshot_direct_unlink_blocked_even_if_internal(self):
        kpi = self.Kpi.search([], limit=1)
        snap = self.Snapshot.sudo().with_context(**internal_context()).create({"kpi_id": kpi.id, "company_id": self.company.id, "snapshot_date": self.today, "direction_snapshot": "neutral"})
        with self.assertRaises(AccessError): snap.sudo().with_context(**internal_context()).unlink()


