# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_maintenance_history")
class TestMaintenanceHistoryUI(TransactionCase):
    def test_enterprise_views_and_actions_are_registered(self):
        xmlids = [
            "fleetone_maintenance_history.view_maintenance_history_search",
            "fleetone_maintenance_history.view_maintenance_history_list",
            "fleetone_maintenance_history.view_maintenance_history_form",
            "fleetone_maintenance_history.view_maintenance_history_pivot",
            "fleetone_maintenance_history.view_maintenance_history_graph",
            "fleetone_maintenance_history.view_mh_job_search",
            "fleetone_maintenance_history.view_mh_labor_search",
            "fleetone_maintenance_history.view_mh_part_search",
            "fleetone_maintenance_history.action_maintenance_history",
            "fleetone_maintenance_history.action_mh_filter_wizard",
            "fleetone_maintenance_history.action_mh_bulk_print_wizard",
        ]
        for xmlid in xmlids:
            self.assertTrue(self.env.ref(xmlid), xmlid)

    def test_reports_are_registered(self):
        self.assertTrue(self.env.ref("fleetone_maintenance_history.action_report_maintenance_history_summary"))
        self.assertTrue(self.env.ref("fleetone_maintenance_history.action_report_maintenance_history_detail"))

