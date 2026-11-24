
# -*- coding: utf-8 -*-

from .common import ContractCase


class TestContractIntegrations(ContractCase):
    def test_01_vendor_contract_bridge_field_exists(self):
        self.assertIn("master_contract_id", self.env["fleetone.vendor.contract"]._fields)

    def test_02_vehicle_contract_fields_exist(self):
        model = self.env["fleet.vehicle"]
        for field_name in ("fleetone_contract_count", "fleetone_primary_contract_id", "fleetone_contract_code"):
            self.assertIn(field_name, model._fields)

    def test_03_tracker_unit_contract_fields_exist(self):
        model = self.env["fleetone.tracker.unit"]
        self.assertIn("current_contract_id", model._fields)
        self.assertIn("contract_count", model._fields)
        self.assertTrue(hasattr(model, "_prepare_contract_bridge_payload"))

    def test_04_tracker_history_bridge_fields_preserved(self):
        model = self.env["fleetone.tracker.history"]
        for field_name in ("contract_bridge_enabled", "contract_bridge_state", "contract_reference", "actual_revenue_amount", "revenue_variance_amount", "contract_bridge_note"):
            self.assertIn(field_name, model._fields)

    def test_05_tracker_history_bridge_methods_preserved(self):
        model = self.env["fleetone.tracker.history"]
        for method_name in ("_compute_revenue_variance_amount", "_prepare_contract_bridge_payload", "action_prepare_contract_bridge", "_check_actual_revenue_amount"):
            self.assertTrue(hasattr(model, method_name))

    def test_06_assignment_contract_field_exists(self):
        self.assertIn("contract_id", self.env["fleetone.assignment"]._fields)

    def test_07_trip_contract_field_exists(self):
        self.assertIn("contract_id", self.env["fleetone.trip"]._fields)

    def test_08_repair_contract_field_exists(self):
        self.assertIn("contract_id", self.env["fleetone.repair.order"]._fields)

    def test_09_tool_assignment_contract_field_exists(self):
        self.assertIn("contract_id", self.env["fleetone.tool.assignment"]._fields)

    def test_10_purchase_order_contract_field_exists(self):
        self.assertIn("fleetone_contract_id", self.env["purchase.order"]._fields)

