
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneInventoryTransferCore(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.company.id)], limit=1
        )
        if not cls.warehouse:
            cls.warehouse = cls.env["stock.warehouse"].create({
                "name": "Transfer Test Warehouse",
                "code": "F16T",
                "company_id": cls.company.id,
            })
        cls.source = cls.warehouse.lot_stock_id
        cls.source.write({"fleetone_inventory_enabled": True})
        cls.destination = cls.env["stock.location"].create({
            "name": "FleetOne Transfer Destination",
            "location_id": cls.warehouse.view_location_id.id,
            "usage": "internal",
            "company_id": cls.company.id,
            "fleetone_inventory_enabled": True,
        })
        cls.product = cls.env["product.product"].create({
            "name": "FleetOne Transfer Test Part",
            "default_code": "F16-PART-001",
            "is_storable": True,
            "company_id": cls.company.id,
        })
        cls.part = cls.env["fleetone.part"].create({
            "company_id": cls.company.id,
            "product_id": cls.product.id,
        })
        cls.part.action_activate()
        cls.env["stock.quant"]._update_available_quantity(
            cls.product, cls.source, 20.0
        )

    def _transfer(self, quantity=3.0):
        transfer = self.env["fleetone.inventory.transfer"].create({
            "company_id": self.company.id,
            "source_location_id": self.source.id,
            "destination_location_id": self.destination.id,
        })
        self.env["fleetone.inventory.transfer.line"].create({
            "transfer_id": transfer.id,
            "part_id": self.part.id,
            "quantity": quantity,
        })
        return transfer

    def test_01_required_models_registered(self):
        self.assertTrue(self.env.registry.get("fleetone.inventory.transfer"))
        self.assertTrue(self.env.registry.get("fleetone.inventory.transfer.line"))

    def test_02_document_starts_draft(self):
        self.assertEqual(self._transfer().state, "draft")

    def test_03_non_draft_create_is_blocked(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.transfer"].create({
                "company_id": self.company.id,
                "source_location_id": self.source.id,
                "destination_location_id": self.destination.id,
                "state": "posted",
            })

    def test_04_same_location_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.inventory.transfer"].create({
                "company_id": self.company.id,
                "source_location_id": self.source.id,
                "destination_location_id": self.source.id,
            })

    def test_05_zero_quantity_rejected(self):
        transfer = self.env["fleetone.inventory.transfer"].create({
            "source_location_id": self.source.id,
            "destination_location_id": self.destination.id,
        })
        with self.assertRaises(Exception):
            self.env["fleetone.inventory.transfer.line"].create({
                "transfer_id": transfer.id,
                "part_id": self.part.id,
                "quantity": 0.0,
            })

    def test_06_duplicate_part_rejected(self):
        transfer = self._transfer()
        with self.assertRaises(Exception):
            self.env["fleetone.inventory.transfer.line"].create({
                "transfer_id": transfer.id,
                "part_id": self.part.id,
                "quantity": 1.0,
            })

    def test_07_ready_requires_stock(self):
        transfer = self._transfer(quantity=999.0)
        with self.assertRaises(ValidationError):
            transfer.action_mark_ready()

    def test_08_ready_locks_header(self):
        transfer = self._transfer()
        transfer.action_mark_ready()
        with self.assertRaises(AccessError):
            transfer.write({"external_reference": "BYPASS"})

    def test_09_ready_locks_lines(self):
        transfer = self._transfer()
        line = transfer.line_ids
        transfer.action_mark_ready()
        with self.assertRaises(AccessError):
            line.write({"quantity": 4.0})

    def test_10_owner_profiles_are_prepared(self):
        transfer = self._transfer()
        transfer.action_mark_ready()
        transfer._prepare_profiles()
        self.assertTrue(transfer.line_ids.source_inventory_master_id)
        self.assertTrue(transfer.line_ids.destination_inventory_master_id)

    def test_11_availability_action_is_human_friendly(self):
        action = self._transfer().action_check_availability()
        self.assertEqual(action.get("tag"), "display_notification")

    def test_12_stock_bridge_fields_exist(self):
        self.assertIn("fleetone_inventory_transfer_id", self.env["stock.picking"]._fields)
        self.assertIn("fleetone_inventory_transfer_line_id", self.env["stock.move"]._fields)

    def test_13_tracker_bridge_contract_preserved(self):
        self.assertTrue(callable(getattr(self.env["fleetone.tracker.unit"], "_prepare_transfer_bridge_payload")))
        self.assertIn("transfer_bridge_state", self.env["fleetone.tracker.history"]._fields)

    def test_14_transaction_type_transfer_is_reserved_by_inventory(self):
        selection = dict(self.env["fleetone.inventory.transaction"]._fields["transaction_type"].selection)
        self.assertIn("transfer", selection)

