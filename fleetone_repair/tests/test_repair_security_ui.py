

# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase
class TestFleetOneRepairSecurityUI(TransactionCase):
    def test_17_repair_groups_exist(self):
        for x in ["viewer","user","auditor","manager","admin"]: self.assertTrue(self.env.ref("fleetone_repair.group_fleetone_repair_"+x))
    def test_18_search_views_exist(self):
        for x in ["view_fleetone_repair_order_search","view_repair_job_search","view_repair_part_transaction_search","view_repair_update_log_search"]: self.assertTrue(self.env.ref("fleetone_repair."+x))
    def test_19_statusbar(self): self.assertIn('widget="statusbar"',self.env.ref("fleetone_repair.view_fleetone_repair_order_form").arch_db)
    def test_20_stock_backend_actions(self): self.assertTrue(hasattr(self.env["fleetone.repair.part"],"action_issue")); self.assertTrue(hasattr(self.env["fleetone.repair.part"],"action_return"))
    def test_21_part_transaction_api(self): self.assertTrue(hasattr(self.env["fleetone.repair.part.transaction"],"_create_from_part_line"))
    def test_22_update_log_api(self): self.assertTrue(hasattr(self.env["fleetone.repair.update.log"],"_create_from_order"))
    def test_23_vehicle_navigation(self): self.assertTrue(hasattr(self.env["fleet.vehicle"],"action_view_repair_orders"))
    def test_24_vendor_navigation(self): self.assertTrue(hasattr(self.env["fleetone.vendor"],"action_view_repair_orders"))
    def test_25_part_navigation(self): self.assertTrue(hasattr(self.env["fleetone.part"],"action_view_repair_usage"))
    def test_26_labor_and_part_search_views_exist(self):
        self.assertTrue(self.env.ref("fleetone_repair.view_repair_labor_search"))
        self.assertTrue(self.env.ref("fleetone_repair.view_repair_part_search"))

    def test_27_repair_part_has_statusbar(self):
        view = self.env.ref("fleetone_repair.view_repair_part_form")
        self.assertIn('widget="statusbar"', view.arch_db)

    def test_28_repair_order_has_meter_smart_button(self):
        view = self.env.ref("fleetone_repair.view_fleetone_repair_order_form")
        self.assertIn("action_view_meter_readings", view.arch_db)


