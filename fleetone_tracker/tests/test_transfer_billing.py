# -*- coding: utf-8 -*-

from datetime import datetime, timedelta

from odoo.exceptions import UserError, ValidationError

from .common import FleetOneTrackerCase


class TestFleetOneTransferAndBilling(FleetOneTrackerCase):

    def test_13_first_transfer_creates_open_history(self):
        vehicle = self._new_vehicle("TRK-UNIT-013")
        self._transfer(vehicle.tracker_unit_id, self.location_a)
        history = self.env["fleetone.tracker.history"].search([
            ("tracker_unit_id", "=", vehicle.tracker_unit_id.id)
        ])
        self.assertEqual(len(history), 1)
        self.assertEqual(history.state, "open")

    def test_14_transfer_updates_tracker_master_snapshot(self):
        vehicle = self._new_vehicle("TRK-UNIT-014")
        self._transfer(vehicle.tracker_unit_id, self.location_a)
        unit = vehicle.tracker_unit_id
        self.assertEqual(unit.current_location_id, self.location_a)
        self.assertEqual(unit.current_location_code, self.location_a.code)

    def test_15_second_transfer_closes_previous_history(self):
        vehicle = self._new_vehicle("TRK-UNIT-015")
        unit = vehicle.tracker_unit_id
        first = datetime(2026, 8, 18, 8, 0, 0)
        self._transfer(unit, self.location_a, first)
        self._transfer(unit, self.location_b, first + timedelta(hours=3))
        histories = self.env["fleetone.tracker.history"].search([
            ("tracker_unit_id", "=", unit.id)
        ], order="start_datetime asc")
        self.assertEqual(len(histories), 2)
        self.assertEqual(histories[0].state, "closed")
        self.assertEqual(histories[1].state, "open")

    def test_16_history_order_is_reverse_start_datetime(self):
        self.assertTrue(self.env["fleetone.tracker.history"]._order.startswith("start_datetime desc"))

    def test_17_same_location_transfer_is_blocked_by_default(self):
        vehicle = self._new_vehicle("TRK-UNIT-017")
        unit = vehicle.tracker_unit_id
        self._transfer(unit, self.location_a)
        with self.assertRaises(UserError):
            self._transfer(unit, self.location_a, datetime(2026, 8, 18, 9, 0, 0))

    def test_18_transfer_cannot_move_back_in_time(self):
        vehicle = self._new_vehicle("TRK-UNIT-018")
        unit = vehicle.tracker_unit_id
        self._transfer(unit, self.location_a, datetime(2026, 8, 18, 9, 0, 0))
        with self.assertRaises(ValidationError):
            self._transfer(unit, self.location_b, datetime(2026, 8, 18, 8, 0, 0))

    def test_19_history_direct_create_is_not_context_bypassable(self):
        vehicle = self._new_vehicle("TRK-UNIT-019")
        manager = self._new_tracker_user("manager19", "fleetone_tracker.group_fleetone_tracker_manager")
        with self.assertRaises(UserError):
            self.env["fleetone.tracker.history"].with_user(manager).with_context(
                fleetone_tracker_history_create=True
            ).create({
                "tracker_unit_id": vehicle.tracker_unit_id.id,
                "location_id": self.location_a.id,
                "start_datetime": datetime(2026, 8, 18, 8, 0, 0),
            })

    def test_20_rate_computes_hourly_should_have_earned(self):
        result = self.rate.compute_billing_result(
            datetime(2026, 8, 18, 8, 0, 0),
            datetime(2026, 8, 18, 11, 0, 0),
            location=self.location_a,
        )
        self.assertEqual(result["billable_units"], 3.0)
        self.assertEqual(result["earned_amount"], 60.0)

    def test_21_rate_minimum_amount_is_respected(self):
        rate = self.env["fleetone.tracker.rate"].create({
            "code": "TRK-MIN",
            "name": "Tracker Minimum",
            "rate_amount": 1.0,
            "billing_uom": "hour",
            "rounding_method": "exact",
            "rounding_interval": 1.0,
            "minimum_amount": 25.0,
            "company_id": self.env.company.id,
        })
        result = rate.compute_billing_result(
            datetime(2026, 8, 18, 8, 0, 0),
            datetime(2026, 8, 18, 9, 0, 0),
            location=self.location_a,
        )
        self.assertEqual(result["earned_amount"], 25.0)

    def test_22_location_code_normalizes_uppercase(self):
        loc = self.env["fleetone.tracker.location"].create({
            "code": " lower-code ", "name": "Lower Code", "location_type": "other"
        })
        self.assertEqual(loc.code, "LOWER-CODE")

    def test_23_rate_code_normalizes_uppercase(self):
        rate = self.env["fleetone.tracker.rate"].create({
            "code": " lower-rate ", "name": "Lower Rate", "rate_amount": 1.0
        })
        self.assertEqual(rate.code, "LOWER-RATE")

    def test_24_history_meter_must_not_regress(self):
        vehicle = self._new_vehicle("TRK-UNIT-024")
        history = self.env["fleetone.tracker.history"]._create_from_transfer({
            "tracker_unit_id": vehicle.tracker_unit_id.id,
            "location_id": self.location_a.id,
            "start_meter_value": 100.0,
        })
        with self.assertRaises(ValidationError):
            history.action_close_history(end_meter_value=90.0)

