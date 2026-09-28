# -*- coding: utf-8 -*-

from odoo.exceptions import UserError, ValidationError

from .common import FleetOneTrackerCase


class TestFleetOneTrackerMaster(FleetOneTrackerCase):

    def test_01_vehicle_create_provisions_tracker_master(self):
        vehicle = self._new_vehicle("TRK-UNIT-001")
        unit = self.env["fleetone.tracker.unit"].search([("vehicle_id", "=", vehicle.id)])
        self.assertEqual(len(unit), 1)

    def test_02_tracker_master_is_one_per_vehicle(self):
        vehicle = self._new_vehicle("TRK-UNIT-002")
        with self.assertRaises(ValidationError):
            self.env["fleetone.tracker.unit"].sudo().with_context(
                allow_tracker_unit_create=True
            ).create({"vehicle_id": vehicle.id})

    def test_03_manual_tracker_master_create_is_blocked(self):
        vehicle = self._new_vehicle("TRK-UNIT-003")
        other = self.env["fleet.vehicle"].create({"model_id": self.vehicle_model.id})
        with self.assertRaises(UserError):
            self.env["fleetone.tracker.unit"].with_context(
                allow_tracker_unit_create=True
            ).create({"vehicle_id": other.id})
        self.assertTrue(vehicle.tracker_unit_id)

    def test_04_unmanaged_vehicle_cannot_own_tracker_master(self):
        vehicle = self.env["fleet.vehicle"].create({"model_id": self.vehicle_model.id})
        with self.assertRaises(ValidationError):
            self.env["fleetone.tracker.unit"].sudo().with_context(
                allow_tracker_unit_create=True
            ).create({"vehicle_id": vehicle.id})

    def test_05_tracker_master_location_is_transfer_owned(self):
        vehicle = self._new_vehicle("TRK-UNIT-005")
        unit = vehicle.tracker_unit_id
        with self.assertRaises(UserError):
            unit.write({"current_location_id": self.location_a.id})

    def test_06_tracker_master_status_is_workflow_owned(self):
        vehicle = self._new_vehicle("TRK-UNIT-006")
        with self.assertRaises(UserError):
            vehicle.tracker_unit_id.write({"status": "hold"})

    def test_07_hold_action_changes_status(self):
        vehicle = self._new_vehicle("TRK-UNIT-007")
        vehicle.tracker_unit_id.action_hold()
        self.assertEqual(vehicle.tracker_unit_id.status, "hold")

    def test_08_activate_action_changes_status(self):
        vehicle = self._new_vehicle("TRK-UNIT-008")
        unit = vehicle.tracker_unit_id
        unit.action_hold()
        unit.action_activate()
        self.assertEqual(unit.status, "active")

    def test_09_retire_action_disables_tracker(self):
        vehicle = self._new_vehicle("TRK-UNIT-009")
        unit = vehicle.tracker_unit_id
        unit.action_retire()
        self.assertEqual(unit.status, "retired")
        self.assertFalse(unit.tracker_enabled)

    def test_10_vehicle_tracker_payload_has_location_contract(self):
        vehicle = self._new_vehicle("TRK-UNIT-010")
        payload = vehicle._prepare_vehicle_tracker_payload()
        self.assertEqual(payload["vehicle_id"], vehicle.id)
        self.assertIn("current_tracker_location_id", payload)

    def test_11_search_tracker_unit_bridge_resolves_vehicle(self):
        vehicle = self._new_vehicle("TRK-UNIT-011")
        found = self.env["fleet.vehicle"].search([("tracker_unit_id", "=", vehicle.tracker_unit_id.id)])
        self.assertIn(vehicle, found)

    def test_12_tracker_master_preserves_canonical_fleet_vehicle(self):
        self.assertIn("fleet.vehicle", self.env)
        self.assertNotIn("fleetone.vehicle.master", self.env)

