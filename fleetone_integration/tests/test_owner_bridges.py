# -*- coding: utf-8 -*-
from .common import IntegrationCase
from odoo.addons.fleetone_integration.services.adapter_registry import (
    DASHBOARD_WORKSPACE_PAYLOAD_KEYS, TRACKER_RATE_PAYLOAD_KEYS, TRACKER_UNIT_PAYLOAD_KEYS,
)


class TestOwnerBridges(IntegrationCase):
    def test_01_tracker_unit_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_external_integration_payload"))

    def test_02_tracker_unit_contract_has_ten_keys(self):
        self.assertEqual(len(TRACKER_UNIT_PAYLOAD_KEYS), 10)

    def test_03_tracker_unit_contract_identity_key(self):
        self.assertIn("tracker_unit_id", TRACKER_UNIT_PAYLOAD_KEYS)

    def test_04_tracker_unit_contract_location_keys(self):
        self.assertIn("current_location_code", TRACKER_UNIT_PAYLOAD_KEYS)
        self.assertIn("current_location_name", TRACKER_UNIT_PAYLOAD_KEYS)

    def test_05_tracker_rate_fields_preserved(self):
        fields = self.env["fleetone.tracker.rate"]._fields
        for field_name in ("external_sync_enabled", "external_source", "external_reference", "last_external_sync_at", "integration_note"):
            self.assertIn(field_name, fields)

    def test_06_tracker_rate_payload_method_preserved(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.rate"], "_prepare_external_rate_payload"))

    def test_07_tracker_rate_predecessor_export_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.rate"], "_prepare_rate_export_payload"))

    def test_08_tracker_rate_payload_contract_is_broad(self):
        self.assertGreaterEqual(len(TRACKER_RATE_PAYLOAD_KEYS), 26)

    def test_09_meter_owner_service_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.vehicle.meter"], "create_reading_from_source"))

    def test_10_fuel_owner_models_exist(self):
        for model in ("fleetone.fuel.tank", "fleetone.fuel.pump", "fleetone.fuel.ticket"):
            self.assertIn(model, self.env)

    def test_11_dashboard_payload_keys_are_fixed(self):
        self.assertEqual(set(DASHBOARD_WORKSPACE_PAYLOAD_KEYS), {"workspace", "company", "period", "tiles", "alerts", "recent_runs", "permissions", "refreshed_at"})

    def test_12_reporting_run_publish_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.reporting.run"], "action_push_to_integration"))
