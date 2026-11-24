


# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_fuel")
class TestFuelTicketContracts(TransactionCase):
    def test_01_state_contract(self):
        selection = dict(self.env["fleetone.fuel.ticket"]._fields["state"].selection)
        for key in ("draft", "validated", "waiting_stock", "posted", "waiting_void_stock", "voided", "cancelled"):
            self.assertIn(key, selection)

    def test_02_tagged_post_contract(self):
        self.assertIn("tagged", self.env["fleetone.fuel.ticket"]._fields)
        self.assertTrue(callable(getattr(self.env["fleetone.fuel.ticket"], "action_post")))

    def test_03_meter_owner_contract(self):
        fields = self.env["fleetone.fuel.ticket"]._fields
        self.assertEqual(fields["meter_id"].comodel_name, "fleetone.vehicle.meter")
        self.assertEqual(fields["meter_reading_id"].comodel_name, "fleetone.vehicle.meter.line")

    def test_04_inventory_owner_contract(self):
        fields = self.env["fleetone.fuel.ticket"]._fields
        self.assertEqual(fields["inventory_master_id"].comodel_name, "fleetone.inventory.master")
        self.assertEqual(fields["picking_id"].comodel_name, "stock.picking")

    def test_05_efficiency_contract(self):
        fields = self.env["fleetone.fuel.ticket"]._fields
        for name in ("previous_ticket_id", "meter_delta", "efficiency_mode", "mpg", "gph", "cost_per_meter_unit"):
            self.assertIn(name, fields)

    def test_06_anomaly_is_stored_searchable(self):
        field = self.env["fleetone.fuel.ticket"]._fields["anomaly"]
        self.assertTrue(field.store)
        self.assertTrue(field.index)

    def test_07_source_modes(self):
        selection = dict(self.env["fleetone.fuel.ticket"]._fields["source_kind"].selection)
        self.assertIn("manual", selection); self.assertIn("pump_import", selection); self.assertIn("external_vendor", selection)

    def test_08_void_evidence_contract(self):
        fields = self.env["fleetone.fuel.ticket"]._fields
        for name in ("void_reason", "void_picking_id", "void_stock_move_id", "voided_by_id", "voided_at"):
            self.assertIn(name, fields)

    def test_09_validation_evidence_contract(self):
        fields = self.env["fleetone.fuel.ticket"]._fields
        for name in ("validation_state", "validation_note", "validated_by_id", "validated_at", "posted_by_id", "posted_at"):
            self.assertIn(name, fields)

    def test_10_recovery_callable(self):
        self.assertTrue(callable(getattr(self.env["fleetone.fuel.ticket"], "recover_ticket_sequence")))
