# -*- coding: utf-8 -*-

from odoo.exceptions import UserError, ValidationError

from .common import FleetOneTrackerCase


class TestFleetOneTrackerDevice(FleetOneTrackerCase):

    def _device(self, code, **extra):
        vals = {
            "name": "Device %s" % code,
            "code": code,
            "company_id": self.env.company.id,
        }
        vals.update(extra)
        return self.env["fleetone.vehicle.tracker.device"].create(vals)

    def test_25_device_code_normalizes(self):
        device = self._device(" gps-025 ")
        self.assertEqual(device.code, "GPS-025")

    def test_26_device_serial_is_unique(self):
        self._device("GPS-026-A", serial_number="SER-026")
        with self.assertRaises(ValidationError):
            self._device("GPS-026-B", serial_number="SER-026")

    def test_27_device_imei_is_unique(self):
        self._device("GPS-027-A", imei="860000000000027")
        with self.assertRaises(ValidationError):
            self._device("GPS-027-B", imei="860000000000027")

    def test_28_install_assignment_updates_device(self):
        vehicle = self._new_vehicle("TRK-UNIT-028")
        device = self._device("GPS-028")
        assignment = self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id,
            "vehicle_id": vehicle.id,
        })
        self.assertTrue(assignment.is_active_assignment)
        self.assertEqual(device.current_vehicle_id, vehicle)
        self.assertEqual(device.state, "installed")

    def test_29_install_creates_device_history(self):
        vehicle = self._new_vehicle("TRK-UNIT-029")
        device = self._device("GPS-029")
        self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id,
            "vehicle_id": vehicle.id,
        })
        events = self.env["fleetone.vehicle.tracker.history"].search([
            ("device_id", "=", device.id), ("event_type", "=", "installed")
        ])
        self.assertTrue(events)

    def test_30_remove_assignment_updates_device(self):
        vehicle = self._new_vehicle("TRK-UNIT-030")
        device = self._device("GPS-030")
        assignment = self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id, "vehicle_id": vehicle.id,
        })
        assignment.action_remove()
        self.assertFalse(assignment.is_active_assignment)
        self.assertEqual(device.state, "available")

    def test_31_one_open_device_per_vehicle(self):
        vehicle = self._new_vehicle("TRK-UNIT-031")
        first = self._device("GPS-031-A")
        second = self._device("GPS-031-B")
        self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": first.id, "vehicle_id": vehicle.id,
        })
        with self.assertRaises(ValidationError):
            self.env["fleetone.vehicle.tracker.assignment"].create({
                "device_id": second.id, "vehicle_id": vehicle.id,
            })

    def test_32_one_open_vehicle_per_device(self):
        first_vehicle = self._new_vehicle("TRK-UNIT-032-A")
        second_vehicle = self._new_vehicle("TRK-UNIT-032-B")
        device = self._device("GPS-032")
        self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id, "vehicle_id": first_vehicle.id,
        })
        with self.assertRaises(ValidationError):
            self.env["fleetone.vehicle.tracker.assignment"].create({
                "device_id": device.id, "vehicle_id": second_vehicle.id,
            })

    def test_33_device_history_is_immutable(self):
        vehicle = self._new_vehicle("TRK-UNIT-033")
        device = self._device("GPS-033")
        self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id, "vehicle_id": vehicle.id,
        })
        event = device.history_ids[:1]
        with self.assertRaises(UserError):
            event.write({"description": "changed"})

    def test_34_device_cannot_retire_while_installed(self):
        vehicle = self._new_vehicle("TRK-UNIT-034")
        device = self._device("GPS-034")
        self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id, "vehicle_id": vehicle.id,
        })
        with self.assertRaises(UserError):
            device.action_retire()

    def test_35_telemetry_coordinates_are_validated(self):
        device = self._device("GPS-035")
        with self.assertRaises(ValidationError):
            device.write({"last_latitude": 95.0})

    def test_36_vehicle_bridge_shows_current_device(self):
        vehicle = self._new_vehicle("TRK-UNIT-036")
        device = self._device("GPS-036")
        self.env["fleetone.vehicle.tracker.assignment"].create({
            "device_id": device.id, "vehicle_id": vehicle.id,
        })
        self.assertEqual(vehicle.fleetone_tracker_device_id, device)

