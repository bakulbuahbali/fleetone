# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests.common import tagged

from .common import FleetOneInventoryCase


@tagged("post_install", "-at_install")
class TestFleetOneInventoryAdjustment(FleetOneInventoryCase):
    def _adjustment(self, with_line=True):
        rec = self.env["fleetone.inventory.adjustment"].create({
            "company_id": self.company.id,
            "location_id": self.location.id,
            "reason": "Cycle count correction",
        })
        if with_line:
            self.env["fleetone.inventory.adjustment.line"].create({
                "adjustment_id": rec.id,
                "part_id": self.part.id,
                "counted_quantity": 1.0,
            })
        return rec

    def test_01_document_always_starts_draft(self):
        self.assertEqual(self._adjustment(False).state, "draft")

    def test_02_create_non_draft_is_denied(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.adjustment"].create({
                "company_id": self.company.id, "location_id": self.location.id,
                "reason": "Bypass", "state": "posted",
            })

    def test_03_direct_state_write_is_denied(self):
        rec = self._adjustment()
        with self.assertRaises(AccessError):
            rec.write({"state": "posted"})

    def test_04_ready_requires_lines(self):
        rec = self._adjustment(False)
        with self.assertRaises(ValidationError):
            rec.action_mark_ready()

    def test_05_ready_requires_reason(self):
        rec = self._adjustment(False)
        rec.reason = "   "
        self.env["fleetone.inventory.adjustment.line"].create({
            "adjustment_id": rec.id, "part_id": self.part.id, "counted_quantity": 1.0,
        })
        with self.assertRaises(ValidationError):
            rec.action_mark_ready()

    def test_06_mark_ready_locks_location(self):
        rec = self._adjustment()
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            rec.write({"location_id": self.location.id})

    def test_07_line_create_after_ready_denied(self):
        rec = self._adjustment()
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.adjustment.line"].create({
                "adjustment_id": rec.id, "part_id": self.part.id, "counted_quantity": 2.0,
            })

    def test_08_line_write_after_ready_denied(self):
        rec = self._adjustment()
        line = rec.line_ids
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            line.write({"counted_quantity": 2.0})

    def test_09_blocked_part_is_rejected_before_ready(self):
        rec = self._adjustment()
        self.part.action_block()
        with self.assertRaises(ValidationError):
            rec.action_mark_ready()

    def test_10_open_physical_inventory_returns_action(self):
        rec = self._adjustment()
        action = rec.action_open_physical_inventory()
        self.assertEqual(action.get("res_model"), "stock.quant")

    def test_11_only_manager_posts_adjustment_contract(self):
        rec = self._adjustment()
        self.assertTrue(hasattr(rec, "_require_inventory_manager"))
        self.assertTrue(callable(rec.action_post))

    def test_12_cancelled_document_can_reset_to_draft(self):
        rec = self._adjustment()
        rec.action_cancel()
        self.assertEqual(rec.state, "cancelled")
        rec.action_reset_to_draft()
        self.assertEqual(rec.state, "draft")

@tagged("post_install", "-at_install")
class TestFleetOneInventoryAdjustmentCost(FleetOneInventoryCase):
    def _cost_adjustment(self):
        rec = self.env["fleetone.inventory.adjustment"].create({
            "company_id": self.company.id,
            "location_id": self.location.id,
            "reason": "Correct location average cost",
        })
        line = self.env["fleetone.inventory.adjustment.line"].create({
            "adjustment_id": rec.id,
            "part_id": self.part.id,
            "adjustment_type": "cost",
            "new_unit_cost": 12.50,
        })
        return rec, line

    def test_13_cost_adjustment_is_first_class_line_type(self):
        _rec, line = self._cost_adjustment()
        self.assertEqual(line.adjustment_type, "cost")
        self.assertFalse(line.lot_id)
        self.assertIn("system_unit_cost", line._fields)
        self.assertIn("new_unit_cost", line._fields)

    def test_14_cost_snapshot_refresh_links_inventory_master(self):
        _rec, line = self._cost_adjustment()
        line.action_refresh_system_quantity()
        self.assertTrue(line.inventory_master_id)
        self.assertEqual(line.system_unit_cost, line.inventory_master_id.average_cost)

    def test_15_adjustment_system_cost_snapshot_is_backend_protected(self):
        _rec, line = self._cost_adjustment()
        with self.assertRaises(AccessError):
            line.write({"system_unit_cost": 999.0})

    def test_16_cost_adjustment_exposes_inventory_master_navigation(self):
        _rec, line = self._cost_adjustment()
        line.action_refresh_system_quantity()
        action = line.action_open_inventory_master()
        self.assertEqual(action.get("res_model"), "fleetone.inventory.master")

