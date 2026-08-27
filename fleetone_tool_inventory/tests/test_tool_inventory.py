# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests.common import tagged
from .common import ToolInventoryCase


@tagged("post_install", "-at_install")
class TestToolInventory(ToolInventoryCase):
    def test_01_create_is_draft(self): self.assertEqual(self.tool.state, "draft")
    def test_02_code_generated(self): self.assertTrue(self.tool.code.startswith("TOOL/"))
    def test_03_display_name_contains_code(self): self.assertIn(self.tool.code, self.tool.display_name)
    def test_04_make_available(self): self.tool.action_set_available(); self.assertEqual(self.tool.state, "available")
    def test_05_available_sets_in_service(self): self.tool.action_set_available(); self.assertTrue(self.tool.in_service_date)
    def test_06_maintenance_lifecycle(self): self.tool.action_set_available(); self.tool.action_set_maintenance(); self.assertEqual(self.tool.state, "maintenance")
    def test_07_lost_lifecycle(self): self.tool.action_set_available(); self.tool.action_mark_lost(); self.assertEqual(self.tool.condition_state, "lost")
    def test_08_recover_lost(self): self.tool.action_set_available(); self.tool.action_mark_lost(); self.tool.action_recover_lost(); self.assertEqual(self.tool.state, "maintenance")
    def test_09_retire_archives(self): self.tool.action_set_available(); self.tool.action_retire(); self.assertFalse(self.tool.active)
    def test_10_direct_state_write_blocked(self):
        with self.assertRaises(AccessError): self.tool.write({"state": "available"})
    def test_11_negative_cost_rejected(self):
        with self.assertRaises(ValidationError): self.tool.write({"replacement_cost": -1})
    def test_12_serial_required_before_available(self):
        tool=self.new_tool("NOSERIAL", serial_number=False)
        with self.assertRaises(ValidationError): tool.action_set_available()
    def test_13_purchase_date_order(self):
        today=fields.Date.context_today(self.tool)
        with self.assertRaises(ValidationError): self.tool.write({"purchase_date":today,"in_service_date":today-timedelta(days=1)})
    def test_14_assignment_missing_is_safe(self): self.assertFalse(self.tool._has_open_assignment())
