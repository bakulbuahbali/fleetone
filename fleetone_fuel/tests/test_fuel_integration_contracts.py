


# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_fuel")
class TestFuelIntegrationContracts(TransactionCase):
    def test_01_inventory_transaction_adds_fuel(self):
        selection = dict(self.env["fleetone.inventory.transaction"]._fields["transaction_type"].selection)
        self.assertIn("fuel", selection)

    def test_02_stock_picking_links_exist(self):
        fields = self.env["stock.picking"]._fields
        self.assertIn("fleetone_fuel_ticket_id", fields); self.assertIn("fleetone_fuel_tank_receipt_id", fields)

    def test_03_stock_move_links_exist(self):
        fields = self.env["stock.move"]._fields
        self.assertIn("fleetone_fuel_ticket_id", fields); self.assertIn("fleetone_fuel_tank_receipt_id", fields)

    def test_04_documents_fuel_scope_exists(self):
        selection = dict(self.env["fleetone.document"]._fields["document_scope"].selection)
        self.assertIn("fuel", selection)

    def test_05_documents_typed_link_exists(self):
        self.assertEqual(self.env["fleetone.document"]._fields["fuel_ticket_id"].comodel_name, "fleetone.fuel.ticket")

    def test_06_vehicle_fuel_navigation_exists(self):
        fields = self.env["fleet.vehicle"]._fields
        self.assertIn("fleetone_fuel_ticket_ids", fields); self.assertIn("fleetone_fuel_ticket_count", fields)

    def test_07_vehicle_efficiency_summary_exists(self):
        fields = self.env["fleet.vehicle"]._fields
        self.assertIn("fleetone_last_mpg", fields); self.assertIn("fleetone_last_gph", fields)

    def test_08_meter_service_available(self):
        self.assertTrue(callable(getattr(self.env["fleetone.vehicle.meter"], "create_reading_from_source")))

    def test_09_inventory_owner_service_available(self):
        self.assertTrue(callable(getattr(self.env["fleetone.inventory.master"], "get_or_create_controlled_profile")))

    def test_10_inventory_ledger_service_available(self):
        self.assertTrue(callable(getattr(self.env["fleetone.inventory.transaction"], "create_from_owner")))
