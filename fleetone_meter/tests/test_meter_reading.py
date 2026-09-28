# -*- coding: utf-8 -*-

from odoo.exceptions import UserError, ValidationError
from odoo.tests import tagged

from .common import FleetOneMeterCase


@tagged("post_install", "-at_install")
class TestFleetOneMeterReading(FleetOneMeterCase):

    def test_13_new_reading_starts_as_draft(self):
        meter = self._primary_meter(self._new_vehicle("READ-13"))
        reading = self._draft_reading(meter, 100.0)
        self.assertEqual(reading.state, "draft")
        self.assertEqual(reading.vehicle_id, meter.vehicle_id)

    def test_14_post_reading_changes_state_and_audit_fields(self):
        meter = self._primary_meter(self._new_vehicle("READ-14"))
        reading = self._draft_reading(meter, 100.0)
        reading.with_user(self.meter_user).action_post()
        self.assertEqual(reading.state, "posted")
        self.assertEqual(reading.posted_by_id, self.meter_user)
        self.assertTrue(reading.posted_at)

    def test_15_posted_reading_updates_meter_current_value(self):
        meter = self._primary_meter(self._new_vehicle("READ-15"))
        self._posted_reading(meter, 125.0)
        meter.invalidate_recordset()
        self.assertEqual(meter.current_value, 125.0)

    def test_16_delta_uses_previous_posted_reading(self):
        meter = self._primary_meter(self._new_vehicle("READ-16"))
        self._posted_reading(meter, 100.0)
        reading = self._posted_reading(meter, 135.0, self._next_day())
        self.assertEqual(reading.delta, 35.0)

    def test_17_effective_value_adds_meter_continuity_offset(self):
        vehicle = self._new_vehicle("READ-17")
        meter = self._new_secondary_meter(vehicle, name="Offset Meter")
        meter._internal_write({"reading_offset": 1000.0})
        reading = self._posted_reading(meter, 25.0)
        self.assertEqual(reading.effective_value, 1025.0)

    def test_18_decreasing_posted_value_is_rejected(self):
        meter = self._primary_meter(self._new_vehicle("READ-18"))
        self._posted_reading(meter, 100.0)
        reading = self._draft_reading(meter, 90.0, self._next_day())
        with self.assertRaises(ValidationError):
            reading.with_user(self.meter_user).action_post()

    def test_19_large_jump_can_be_recorded_as_warning(self):
        meter = self._primary_meter(self._new_vehicle("READ-19"))
        self._posted_reading(meter, 10.0)
        reading = self._posted_reading(meter, 2000.0, self._next_day())
        self.assertEqual(reading.validation_state, "warning")

    def test_20_posted_reading_business_values_are_immutable(self):
        meter = self._primary_meter(self._new_vehicle("READ-20"))
        reading = self._posted_reading(meter, 100.0)
        with self.assertRaises(UserError):
            reading.with_user(self.meter_user).write({"value": 101.0})

    def test_21_posted_reading_cannot_be_deleted(self):
        meter = self._primary_meter(self._new_vehicle("READ-21"))
        reading = self._posted_reading(meter, 100.0)
        with self.assertRaises(UserError):
            reading.with_user(self.meter_manager).unlink()

    def test_22_latest_posted_reading_can_reset_to_draft_by_manager(self):
        meter = self._primary_meter(self._new_vehicle("READ-22"))
        reading = self._posted_reading(meter, 100.0)
        reading.with_user(self.meter_manager).action_set_to_draft()
        self.assertEqual(reading.state, "draft")

    def test_23_historical_posted_reading_cannot_reset_to_draft(self):
        meter = self._primary_meter(self._new_vehicle("READ-23"))
        old = self._posted_reading(meter, 100.0)
        self._posted_reading(meter, 110.0, self._next_day())
        with self.assertRaises(UserError):
            old.with_user(self.meter_manager).action_set_to_draft()

    def test_24_void_posted_reading_requires_manager_and_preserves_row(self):
        meter = self._primary_meter(self._new_vehicle("READ-24"))
        reading = self._posted_reading(meter, 100.0)
        reading.with_user(self.meter_manager).action_void()
        self.assertEqual(reading.state, "void")
        self.assertTrue(reading.exists())

    def test_25_odometer_post_creates_native_odometer_evidence(self):
        meter = self._primary_meter(self._new_vehicle("READ-25"))
        reading = self._posted_reading(meter, 100.0)
        self.assertTrue(reading.fleet_odometer_id)
        self.assertEqual(reading.fleet_odometer_id.fleetone_meter_reading_id, reading)

    def test_26_hour_meter_post_does_not_create_native_odometer(self):
        meter = self._new_secondary_meter(self._new_vehicle("READ-26"))
        reading = self._posted_reading(meter, 25.0)
        self.assertFalse(reading.fleet_odometer_id)

