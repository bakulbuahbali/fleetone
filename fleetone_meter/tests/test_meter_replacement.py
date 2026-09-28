# -*- coding: utf-8 -*-

from odoo.exceptions import UserError, ValidationError
from odoo.tests import tagged

from .common import FleetOneMeterCase


@tagged("post_install", "-at_install")
class TestFleetOneMeterReplacement(FleetOneMeterCase):

    def _replace(self, meter, *, close_value=500.0, start_value=5.0, copy_recent=False):
        wizard = self.env["fleetone.wiz.create.new.meter"].with_user(self.meter_manager).create({
            "vehicle_id": meter.vehicle_id.id,
            "meter_id": meter.id,
            "close_old_date": self._next_day(2),
            "close_old_value": close_value,
            "new_meter_name": "%s Replacement" % meter.name,
            "new_device_serial": "REPL-%s" % meter.id,
            "start_new_date": self._next_day(2),
            "start_new_value": start_value,
            "new_is_primary": True,
            "new_sync_to_fleet_odometer": meter.meter_type == "odometer",
            "copy_recent_readings": copy_recent,
            "carry_pm_schedules": True,
            "note": "Physical meter replacement test",
        })
        wizard.action_confirm()
        replacement = self.env["fleetone.meter.replacement"].search([
            ("old_meter_id", "=", meter.id)
        ], limit=1)
        return replacement

    def test_27_replacement_preserves_lifetime_continuity(self):
        meter = self._primary_meter(self._new_vehicle("REPL-27"))
        self._posted_reading(meter, 400.0)
        replacement = self._replace(meter, close_value=500.0, start_value=5.0)
        self.assertEqual(replacement.old_lifetime_value, 500.0)
        self.assertEqual(replacement.new_reading_offset, 495.0)
        self.assertEqual(replacement.new_meter_id.current_effective_value, 500.0)

    def test_28_old_meter_is_closed_as_replaced(self):
        meter = self._primary_meter(self._new_vehicle("REPL-28"))
        replacement = self._replace(meter)
        self.assertEqual(replacement.old_meter_id.state, "replaced")
        self.assertFalse(replacement.old_meter_id.active)

    def test_29_new_meter_becomes_primary(self):
        vehicle = self._new_vehicle("REPL-29")
        replacement = self._replace(self._primary_meter(vehicle))
        self.assertTrue(replacement.new_meter_id.is_primary)
        self.assertEqual(vehicle.fleetone_primary_meter_id, replacement.new_meter_id)

    def test_30_replacement_evidence_is_immutable(self):
        replacement = self._replace(self._primary_meter(self._new_vehicle("REPL-30")))
        with self.assertRaises(UserError):
            replacement.with_user(self.meter_manager).write({"note": "Changed"})

    def test_31_replacement_evidence_cannot_be_deleted(self):
        replacement = self._replace(self._primary_meter(self._new_vehicle("REPL-31")))
        with self.assertRaises(UserError):
            replacement.with_user(self.meter_manager).unlink()

    def test_32_same_old_meter_cannot_be_replaced_twice(self):
        meter = self._primary_meter(self._new_vehicle("REPL-32"))
        self._replace(meter)
        with self.assertRaises(UserError):
            self._replace(meter)

    def test_33_negative_cutover_value_is_rejected(self):
        meter = self._primary_meter(self._new_vehicle("REPL-33"))
        wizard = self.env["fleetone.wiz.create.new.meter"].with_user(self.meter_manager).create({
            "vehicle_id": meter.vehicle_id.id,
            "meter_id": meter.id,
            "close_old_value": -1.0,
            "new_meter_name": "Invalid Replacement",
            "start_new_value": 0.0,
            "note": "Invalid negative cutover",
        })
        with self.assertRaises(ValidationError):
            wizard.action_confirm()

    def test_34_new_install_date_cannot_precede_old_close_date(self):
        meter = self._primary_meter(self._new_vehicle("REPL-34"))
        wizard = self.env["fleetone.wiz.create.new.meter"].with_user(self.meter_manager).create({
            "vehicle_id": meter.vehicle_id.id,
            "meter_id": meter.id,
            "close_old_date": self._next_day(2),
            "close_old_value": 100.0,
            "new_meter_name": "Invalid Date Replacement",
            "start_new_date": self._next_day(1),
            "start_new_value": 0.0,
            "note": "Invalid cutover chronology",
        })
        with self.assertRaises(ValidationError):
            wizard.action_confirm()

    def test_35_copy_recent_readings_creates_reference_only_void_rows(self):
        meter = self._primary_meter(self._new_vehicle("REPL-35"))
        self._posted_reading(meter, 100.0)
        self._posted_reading(meter, 150.0, self._next_day())
        replacement = self._replace(meter, close_value=200.0, copy_recent=True)
        copied = replacement.new_meter_id.line_ids.filtered(
            lambda row: row.source == "replacement_copy"
        )
        self.assertTrue(copied)
        self.assertTrue(all(row.state == "void" for row in copied))

    def test_36_pm_continuity_intent_is_recorded_without_pm_dependency(self):
        replacement = self._replace(self._primary_meter(self._new_vehicle("REPL-36")))
        self.assertTrue(replacement.carry_pm_schedules_requested)

