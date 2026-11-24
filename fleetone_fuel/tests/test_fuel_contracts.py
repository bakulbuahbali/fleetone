


# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_fuel")
class TestFuelMasterContracts(TransactionCase):
    def test_01_canonical_models_registered(self):
        for name in ("fleetone.fuel.type", "fleetone.fuel.tank", "fleetone.fuel.pump", "fleetone.fuel.ticket", "fleetone.fuel.tank.receipt", "fleetone.fuel.import.batch", "fleetone.fuel.import.line", "fleetone.fuel.recovery.run"):
            self.assertIn(name, self.env)

    def test_02_unit_master_not_duplicated(self):
        self.assertIn("fleet.vehicle", self.env)
        self.assertNotIn("fleetone.vehicle.master", self.env)

    def test_03_fuel_type_contract(self):
        fields = self.env["fleetone.fuel.type"]._fields
        for name in ("code", "fuel_class", "uom_id", "part_id", "efficiency_mode", "mpg_min", "mpg_max", "gph_min", "gph_max"):
            self.assertIn(name, fields)

    def test_04_tank_contract(self):
        fields = self.env["fleetone.fuel.tank"]._fields
        for name in ("stock_location_id", "quantity_on_hand", "average_cost", "capacity", "critical_level", "reorder_level", "pump_ids"):
            self.assertIn(name, fields)

    def test_05_pump_contract(self):
        fields = self.env["fleetone.fuel.pump"]._fields
        for name in ("tank_id", "external_pump_code", "meter_counter", "last_import_at", "state"):
            self.assertIn(name, fields)

    def test_06_tank_quantity_is_computed(self):
        self.assertIsNotNone(self.env["fleetone.fuel.tank"]._fields["quantity_on_hand"].compute)

    def test_07_tank_average_cost_is_computed(self):
        self.assertIsNotNone(self.env["fleetone.fuel.tank"]._fields["average_cost"].compute)

    def test_08_fuel_type_uses_current_uom_api(self):
        self.assertIn("uom_id", self.env["fleetone.fuel.type"]._fields)

    def test_09_receipt_wac_contract(self):
        fields = self.env["fleetone.fuel.tank.receipt"]._fields
        for name in ("quantity_before", "quantity_after", "average_cost_before", "average_cost_after", "picking_id", "stock_move_id"):
            self.assertIn(name, fields)

    def test_10_import_audit_contract(self):
        self.assertEqual(self.env["fleetone.fuel.import.line"]._fields["batch_id"].comodel_name, "fleetone.fuel.import.batch")
