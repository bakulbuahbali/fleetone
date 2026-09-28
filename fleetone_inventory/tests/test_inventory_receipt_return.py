# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import tagged

from .common import FleetOneInventoryCase


@tagged("post_install", "-at_install")
class TestFleetOneInventoryReceiptReturn(FleetOneInventoryCase):
    def _receive(self):
        rec = self.env["fleetone.inventory.quick.receive"].create({
            "company_id": self.company.id, "vendor_id": self.vendor.id,
            "location_dest_id": self.location.id, "vendor_reference": "INV-QR-1",
        })
        self.env["fleetone.inventory.quick.receive.line"].create({
            "receive_id": rec.id, "part_id": self.part.id, "quantity": 2.0, "unit_cost": 10.0,
        })
        return rec

    def _return(self):
        rec = self.env["fleetone.inventory.return"].create({
            "company_id": self.company.id, "vendor_id": self.vendor.id,
            "location_id": self.location.id, "reason": "Return damaged item",
        })
        self.env["fleetone.inventory.return.line"].create({
            "return_id": rec.id, "part_id": self.part.id, "quantity": 1.0,
        })
        return rec

    def test_01_quick_receive_starts_draft(self):
        self.assertEqual(self._receive().state, "draft")

    def test_02_quick_receive_non_draft_create_denied(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.quick.receive"].create({
                "company_id": self.company.id, "vendor_id": self.vendor.id,
                "location_dest_id": self.location.id, "state": "posted",
            })

    def test_03_quick_receive_marks_ready(self):
        rec = self._receive()
        rec.action_mark_ready()
        self.assertEqual(rec.state, "ready")

    def test_04_quick_receive_line_create_after_ready_denied(self):
        rec = self._receive()
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.quick.receive.line"].create({
                "receive_id": rec.id, "part_id": self.part.id, "quantity": 1.0, "unit_cost": 1.0,
            })

    def test_05_quick_receive_creates_odoo_receipt_evidence(self):
        rec = self._receive()
        picking = rec._create_receipt()
        self.assertEqual(picking.picking_type_id.code, "incoming")
        self.assertEqual(picking.location_dest_id, self.location)
        self.assertEqual(picking.move_ids.fleetone_part_id, self.part)

    def test_06_vendor_return_marks_ready(self):
        rec = self._return()
        rec.action_mark_ready()
        self.assertEqual(rec.state, "ready")

    def test_07_vendor_return_creates_odoo_outgoing_evidence(self):
        rec = self._return()
        picking = rec._create_return_picking()
        self.assertEqual(picking.picking_type_id.code, "outgoing")
        self.assertEqual(picking.location_id, self.location)
        self.assertEqual(picking.move_ids.fleetone_part_id, self.part)

    def test_08_return_line_create_after_ready_denied(self):
        rec = self._return()
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.return.line"].create({
                "return_id": rec.id, "part_id": self.part.id, "quantity": 1.0,
            })

    def test_09_inactive_vendor_rejected(self):
        self.vendor.active = False
        with self.assertRaises(ValidationError):
            self.env["fleetone.inventory.quick.receive"].create({
                "company_id": self.company.id, "vendor_id": self.vendor.id,
                "location_dest_id": self.location.id,
            })

    def test_10_blocked_part_cannot_be_received_ready(self):
        rec = self._receive()
        self.part.action_block()
        with self.assertRaises(ValidationError):
            rec.action_mark_ready()

    def test_11_receipt_location_locked_after_ready(self):
        rec = self._receive()
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            rec.write({"location_dest_id": self.location.id})

    def test_12_return_location_locked_after_ready(self):
        rec = self._return()
        rec.action_mark_ready()
        with self.assertRaises(AccessError):
            rec.write({"location_id": self.location.id})

@tagged("post_install", "-at_install")
class TestFleetOneInventoryReceiptReturnCost(FleetOneInventoryCase):
    def test_13_quick_receive_commercial_snapshot_amounts(self):
        rec = self.env["fleetone.inventory.quick.receive"].create({
            "company_id": self.company.id,
            "vendor_id": self.vendor.id,
            "location_dest_id": self.location.id,
            "tax_rate": 10.0,
            "freight_amount": 5.0,
        })
        self.env["fleetone.inventory.quick.receive.line"].create({
            "receive_id": rec.id,
            "part_id": self.part.id,
            "quantity": 2.0,
            "unit_cost": 10.0,
        })
        self.assertAlmostEqual(rec.untaxed_amount, 20.0, places=2)
        self.assertAlmostEqual(rec.tax_amount, 2.0, places=2)
        self.assertAlmostEqual(rec.total_amount, 27.0, places=2)

    def test_14_return_line_has_explicit_part_cost(self):
        self.assertIn("unit_cost", self.env["fleetone.inventory.return.line"]._fields)
        self.assertIn("average_cost_before", self.env["fleetone.inventory.return.line"]._fields)

    def test_15_quick_receive_snapshot_fields_are_backend_protected(self):
        rec = self.env["fleetone.inventory.quick.receive"].create({
            "company_id": self.company.id,
            "vendor_id": self.vendor.id,
            "location_dest_id": self.location.id,
        })
        line = self.env["fleetone.inventory.quick.receive.line"].create({
            "receive_id": rec.id,
            "part_id": self.part.id,
            "quantity": 1.0,
            "unit_cost": 10.0,
        })
        with self.assertRaises(AccessError):
            line.write({"average_cost_before": 777.0})

    def test_16_duplicate_part_rejected_before_quick_receive_ready(self):
        rec = self.env["fleetone.inventory.quick.receive"].create({
            "company_id": self.company.id,
            "vendor_id": self.vendor.id,
            "location_dest_id": self.location.id,
        })
        for qty in (1.0, 2.0):
            self.env["fleetone.inventory.quick.receive.line"].create({
                "receive_id": rec.id,
                "part_id": self.part.id,
                "quantity": qty,
                "unit_cost": 10.0,
            })
        with self.assertRaises(ValidationError):
            rec.action_mark_ready()

    def test_17_quick_receive_move_keeps_receipt_unit_cost(self):
        rec = self.env["fleetone.inventory.quick.receive"].create({
            "company_id": self.company.id,
            "vendor_id": self.vendor.id,
            "location_dest_id": self.location.id,
        })
        self.env["fleetone.inventory.quick.receive.line"].create({
            "receive_id": rec.id,
            "part_id": self.part.id,
            "quantity": 2.0,
            "unit_cost": 13.5,
        })
        picking = rec._create_receipt()
        self.assertAlmostEqual(picking.move_ids.price_unit, 13.5, places=2)

    def test_18_stock_picking_document_link_is_backend_protected(self):
        rec = self.env["fleetone.inventory.quick.receive"].create({
            "company_id": self.company.id,
            "vendor_id": self.vendor.id,
            "location_dest_id": self.location.id,
        })
        self.env["fleetone.inventory.quick.receive.line"].create({
            "receive_id": rec.id,
            "part_id": self.part.id,
            "quantity": 1.0,
            "unit_cost": 5.0,
        })
        picking = rec._create_receipt()
        with self.assertRaises(AccessError):
            picking.write({"fleetone_quick_receive_id": rec.id})

