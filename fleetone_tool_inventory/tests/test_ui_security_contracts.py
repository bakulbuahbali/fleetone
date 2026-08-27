# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged

@tagged("post_install", "-at_install")
class TestUISecurityContracts(TransactionCase):
    def test_01_main_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_inventory"))
    def test_02_search_view_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.view_tool_inventory_search"))
    def test_03_category_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_category"))
    def test_04_movement_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_movement"))
    def test_05_inspection_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_inspection"))
    def test_06_calibration_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_calibration"))
    def test_07_count_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_count"))
    def test_08_event_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_tool_event"))
    def test_09_asset_report_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_report_tool_asset_card"))
    def test_10_label_report_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.action_report_tool_label"))
    def test_11_role_chain_exists(self): self.assertTrue(self.env.ref("fleetone_tool_inventory.group_tool_inventory_manager"))
