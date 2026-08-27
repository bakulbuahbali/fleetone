# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestUIContracts(TransactionCase):
    def test_01_assignment_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool.action_tool_assignment"))
    def test_02_assignment_search_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_assignment_search"))
    def test_03_assignment_form_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_assignment_form"))
    def test_04_assignment_kanban_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_assignment_kanban"))
    def test_05_assignment_calendar_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_assignment_calendar"))
    def test_06_assignment_pivot_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_assignment_pivot"))
    def test_07_assignment_graph_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_assignment_graph"))
    def test_08_kit_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool.action_tool_kit"))
    def test_09_kit_search_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_kit_search"))
    def test_10_line_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool.action_tool_assignment_line"))
    def test_11_event_action_exists(self): self.assertTrue(self.env.ref("fleetone_tool.action_tool_assignment_event"))
    def test_12_quick_issue_view_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_quick_issue_wizard_form"))
    def test_13_add_view_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_add_wizard_form"))
    def test_14_return_view_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_return_wizard_form"))
    def test_15_missing_view_exists(self): self.assertTrue(self.env.ref("fleetone_tool.view_tool_missing_wizard_form"))
    def test_16_report_exists(self): self.assertTrue(self.env.ref("fleetone_tool.action_report_tool_assignment"))
    def test_17_root_menu_exists(self): self.assertTrue(self.env.ref("fleetone_tool.menu_tool_custody_root"))
    def test_18_assignment_menu_exists(self): self.assertTrue(self.env.ref("fleetone_tool.menu_tool_assignments"))
