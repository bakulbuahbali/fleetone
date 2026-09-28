# -*- coding: utf-8 -*-

from odoo.exceptions import UserError, ValidationError
from odoo.tests import tagged

from .common import FleetOneMeterCase


@tagged("post_install", "-at_install")
class TestFleetOneMeterMaster(FleetOneMeterCase):

    def test_01_managed_unit_auto_provisions_primary_meter(self):
        vehicle = self._new_vehicle("MASTER-01")
        meter = self._primary_meter(vehicle)
        self.assertTrue(meter)
        self.assertEqual(meter.vehicle_id, vehicle)
        self.assertTrue(meter.is_primary)

    def test_02_primary_meter_type_follows_vehicle_master(self):
        vehicle = self._new_vehicle("MASTER-02", fleetone_primary_meter_type="hours")
        meter = self._primary_meter(vehicle)
        self.assertEqual(meter.meter_type, "hours")
        self.assertEqual(meter.uom, "hours")

    def test_03_device_serial_is_normalized(self):
        vehicle = self._new_vehicle("MASTER-03")
        meter = self._new_secondary_meter(vehicle, device_serial="  sn-abc  ")
        self.assertEqual(meter.device_serial, "SN-ABC")

    def test_04_meter_name_is_unique_per_unit(self):
        vehicle = self._new_vehicle("MASTER-04")
        self._new_secondary_meter(vehicle, name="Hour A")
        with self.assertRaises(ValidationError):
            self._new_secondary_meter(vehicle, name="Hour A")

    def test_05_serial_is_unique_per_company(self):
        vehicle_a = self._new_vehicle("MASTER-05A")
        vehicle_b = self._new_vehicle("MASTER-05B")
        self._new_secondary_meter(vehicle_a, name="Serial A", device_serial="MTR-SERIAL-05")
        with self.assertRaises(ValidationError):
            self._new_secondary_meter(vehicle_b, name="Serial B", device_serial="MTR-SERIAL-05")

    def test_06_only_one_active_primary_meter_is_allowed(self):
        vehicle = self._new_vehicle("MASTER-06")
        with self.assertRaises(ValidationError):
            self.env["fleetone.vehicle.meter"].with_user(self.meter_manager).create({
                "vehicle_id": vehicle.id,
                "name": "Second Primary",
                "meter_type": "hours",
                "uom": "hours",
                "is_primary": True,
            })

    def test_07_direct_lifecycle_write_is_blocked(self):
        meter = self._primary_meter(self._new_vehicle("MASTER-07"))
        with self.assertRaises(UserError):
            meter.with_user(self.meter_manager).write({"state": "retired"})

    def test_08_direct_primary_flag_write_is_blocked(self):
        meter = self._primary_meter(self._new_vehicle("MASTER-08"))
        with self.assertRaises(UserError):
            meter.with_user(self.meter_manager).write({"is_primary": False})

    def test_09_identity_is_locked_after_evidence_exists(self):
        meter = self._primary_meter(self._new_vehicle("MASTER-09"))
        self._draft_reading(meter, 10.0)
        with self.assertRaises(UserError):
            meter.with_user(self.meter_manager).write({"meter_type": "hours"})

    def test_10_retire_action_preserves_master_and_closes_activity(self):
        meter = self._new_secondary_meter(self._new_vehicle("MASTER-10"))
        meter.with_user(self.meter_manager).action_retire()
        self.assertEqual(meter.state, "retired")
        self.assertFalse(meter.active)
        self.assertFalse(meter.is_primary)

    def test_11_retired_meter_can_be_reactivated(self):
        meter = self._new_secondary_meter(self._new_vehicle("MASTER-11"))
        meter.with_user(self.meter_manager).action_retire()
        meter.with_user(self.meter_manager).action_reactivate()
        self.assertEqual(meter.state, "active")
        self.assertTrue(meter.active)

    def test_12_set_primary_demotes_previous_primary(self):
        vehicle = self._new_vehicle("MASTER-12")
        original = self._primary_meter(vehicle)
        secondary = self._new_secondary_meter(vehicle, name="Promoted Meter")
        secondary.with_user(self.meter_manager).action_set_primary()
        self.assertTrue(secondary.is_primary)
        self.assertFalse(original.is_primary)

