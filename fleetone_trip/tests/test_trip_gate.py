



"""ORM gate tests. Readiness is isolated; existing readiness owner remains unchanged."""
from unittest.mock import patch
from odoo import fields
from odoo.tests import TransactionCase, tagged
from odoo.exceptions import AccessError, UserError, ValidationError


@tagged('post_install', '-at_install', 'fleetone_trip_gate')
class TestTripGate(TransactionCase):
    def setUp(self):
        super().setUp()
        self.unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({
            'fleetone_unit_id': 'GATE-TEST', 'company_id': self.env.company.id})
        self.driver = self.env['fleetone.driver'].create({'name': 'Gate Driver', 'code': 'GATE-TEST', 'company_id': self.env.company.id})
        self.origin = self.env['fleetone.location'].create({'name': 'Gate Origin', 'code': 'GATE-ORIG', 'company_id': self.env.company.id})
        self.dest = self.env['fleetone.location'].create({'name': 'Gate Destination', 'code': 'GATE-DEST', 'company_id': self.env.company.id})
        self.meter = self.env['fleetone.vehicle.meter'].create({'vehicle_id': self.unit.id,
            'name': 'Gate Odometer', 'meter_type': 'odometer', 'uom': self.unit.odometer_unit, 'is_primary': True})
        self.trip = self.env['fleetone.trip'].create({'title': 'Gate Round Trip', 'vehicle_id': self.unit.id,
            'driver_id': self.driver.id, 'gate_control_enabled': True, 'require_pretrip_inspection': False,
            'origin_location_id': self.origin.id, 'destination_location_id': self.dest.id,
            'stop_ids': [(0, 0, {'name': 'Customer stop', 'location_id': self.dest.id})]})
        self.readiness = patch.object(type(self.trip), '_validate_operational_readiness', return_value=True)
        self.readiness.start(); self.addCleanup(self.readiness.stop)
        self.trip.action_plan()

    def checkout(self):
        self.trip._start_trip(start_datetime=fields.Datetime.now(), odometer=100, hour_meter=0)

    def checkin(self):
        self.trip._check_in(end_datetime=fields.Datetime.now(), end_odometer=257,
                            end_hour_meter=0, location=self.origin)

    def test_flow_posts_exactly_two_readings_and_completion_reuses_them(self):
        self.assertEqual(self.trip.operational_phase, 'assigned')
        self.checkout()
        self.assertEqual(self.trip.operational_phase, 'checked_out')
        self.trip.action_mark_in_transit()
        self.trip.stop_ids.action_arrive(); self.trip.stop_ids.action_depart()
        self.checkin()
        self.assertEqual(self.trip.operational_phase, 'checked_in')
        self.assertEqual(self.trip.state, 'en_route')
        readings = self.trip.checkpoint_ids.mapped('meter_reading_ids')
        self.assertEqual(len(readings), 2)
        self.assertTrue(all(r.state == 'posted' for r in readings))
        self.assertEqual(self.trip.actual_distance, 157)
        self.trip.action_review_complete(); self.trip.action_review_complete()
        self.assertEqual(self.trip.operational_phase, 'completed')
        self.assertEqual(self.trip.checkpoint_ids.mapped('meter_reading_ids'), readings)
        self.assertTrue(self.trip.finalized_at)

    def test_checkout_retry_reuses_same_checkpoint(self):
        self.checkout(); cp = self.trip.checkout_checkpoint_id
        self.trip._start_trip(start_datetime=cp.checkpoint_datetime, odometer=100, hour_meter=0)
        self.assertEqual(self.trip.checkout_checkpoint_id, cp)
        self.assertEqual(len(cp.meter_reading_ids), 1)
        with self.assertRaises(ValidationError):
            self.trip._start_trip(start_datetime=cp.checkpoint_datetime, odometer=101, hour_meter=0)

    def test_missing_meter_rolls_back_state_and_checkpoint(self):
        self.meter.action_retire()
        with self.assertRaises(ValidationError):
            self.checkout()
        self.trip.invalidate_recordset()
        self.assertEqual(self.trip.state, 'planned')
        self.assertFalse(self.trip.checkpoint_ids)

    def test_checkin_before_transit_is_blocked(self):
        self.checkout()
        with self.assertRaises(UserError):
            self.checkin()
        self.assertFalse(self.trip.checkin_checkpoint_id)

    def test_completion_requires_checkin_and_closed_stops(self):
        self.checkout(); self.trip.action_mark_in_transit()
        with self.assertRaises(UserError):
            self.trip.action_review_complete()
        self.checkin()
        with self.assertRaises(ValidationError):
            self.trip.action_review_complete()
        self.assertEqual(self.trip.operational_phase, 'checked_in')

    def test_wrong_location_and_meter_decrease_are_blocked(self):
        self.checkout(); self.trip.action_mark_in_transit()
        with self.assertRaises(ValidationError):
            self.trip._check_in(end_datetime=fields.Datetime.now(), end_odometer=257,
                                end_hour_meter=0, location=self.dest)
        with self.assertRaises(ValidationError):
            self.trip._check_in(end_datetime=fields.Datetime.now(), end_odometer=99,
                                end_hour_meter=0, location=self.origin)
        self.assertFalse(self.trip.checkin_checkpoint_id)

    def test_evidence_cannot_be_written_directly(self):
        with self.assertRaises(AccessError):
            self.trip.write({'operational_phase': 'completed'})
        self.checkout()
        with self.assertRaises(AccessError):
            self.trip.checkout_checkpoint_id.write({'odometer': 999})
        with self.assertRaises(AccessError):
            self.trip.checkout_checkpoint_id.unlink()

    def test_authorized_location_change_retains_audit(self):
        self.checkout(); self.trip.action_mark_in_transit()
        self.trip._authorize_gate_location(self.dest, 'Authorized diversion for test.')
        self.assertEqual(self.trip.return_location_id, self.dest)
        self.trip._check_in(end_datetime=fields.Datetime.now(), end_odometer=257,
                            end_hour_meter=0, location=self.dest)
        self.assertEqual(self.trip.checkin_checkpoint_id.location_id, self.dest)
        self.assertTrue(self.trip.event_ids.filtered(lambda row: row.reason == 'Authorized diversion for test.'))
        with self.assertRaises(UserError):
            self.trip._authorize_gate_location(self.origin, 'Too late.')




