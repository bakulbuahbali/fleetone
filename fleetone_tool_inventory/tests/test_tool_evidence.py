# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests.common import tagged
from .common import ToolInventoryCase


@tagged("post_install", "-at_install")
class TestToolEvidence(ToolInventoryCase):
    def test_01_created_event_exists(self): self.assertTrue(self.tool.event_ids.filtered(lambda e:e.event_type=="created"))
    def test_02_event_is_immutable(self):
        event=self.tool.event_ids[:1]
        with self.assertRaises(AccessError): event.write({"summary":"Changed"})
    def test_03_move_storage_creates_movement(self):
        if not self.stock_location: self.skipTest("No internal stock location")
        self.tool.action_set_available(); move=self.tool._move_storage(self.stock_location, False, "Runtime movement"); self.assertTrue(move)
    def test_04_movement_is_posted(self):
        if not self.stock_location: self.skipTest("No internal stock location")
        self.tool.action_set_available(); move=self.tool._move_storage(self.stock_location, False, "Runtime movement"); self.assertEqual(move.state,"posted")
    def test_05_movement_is_immutable(self):
        if not self.stock_location: self.skipTest("No internal stock location")
        self.tool.action_set_available(); move=self.tool._move_storage(self.stock_location, False, "Runtime movement")
        with self.assertRaises(AccessError): move.write({"reason":"Changed"})
    def test_06_move_updates_last_movement(self):
        if not self.stock_location: self.skipTest("No internal stock location")
        self.tool.action_set_available(); move=self.tool._move_storage(self.stock_location, False, "Runtime movement"); self.assertEqual(self.tool.last_movement_id, move)
    def test_07_snapshot_has_serial(self): self.assertEqual(self.tool._prepare_tool_snapshot_vals()["serial_number"], self.tool.serial_number)
