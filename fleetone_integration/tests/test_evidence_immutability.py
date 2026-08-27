# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError

from .common import IntegrationCase
from odoo.addons.fleetone_integration.models.common import internal_context


class TestEvidenceImmutability(IntegrationCase):
    def test_01_event_unlink_forbidden(self):
        event = self.create_event("101")
        with self.assertRaises(AccessError):
            event.unlink()

    def test_02_event_direct_write_forbidden(self):
        event = self.create_event("102")
        with self.assertRaises(AccessError):
            event.write({"state": "done"})

    def test_03_attempt_direct_create_forbidden(self):
        event = self.create_event("103")
        with self.assertRaises(AccessError):
            self.env["fleetone.integration.attempt"].create({
                "event_id": event.id, "attempt_no": 1, "started_at": event.received_at, "state": "failed",
            })

    def test_04_attempt_internal_create_allowed(self):
        event = self.create_event("104")
        attempt = self.env["fleetone.integration.attempt"].sudo().with_context(**internal_context()).create({
            "event_id": event.id, "attempt_no": 1, "started_at": event.received_at, "state": "failed",
        })
        self.assertTrue(attempt)

    def test_05_attempt_write_forbidden(self):
        event = self.create_event("105")
        attempt = self.env["fleetone.integration.attempt"].sudo().with_context(**internal_context()).create({
            "event_id": event.id, "attempt_no": 1, "started_at": event.received_at, "state": "failed",
        })
        with self.assertRaises(AccessError):
            attempt.write({"error_message": "rewrite"})

    def test_06_attempt_unlink_forbidden(self):
        event = self.create_event("106")
        attempt = self.env["fleetone.integration.attempt"].sudo().with_context(**internal_context()).create({
            "event_id": event.id, "attempt_no": 1, "started_at": event.received_at, "state": "failed",
        })
        with self.assertRaises(AccessError):
            attempt.unlink()

    def test_07_telemetry_direct_create_forbidden(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.integration.telemetry.message"].create({})

    def test_08_sync_run_direct_create_forbidden(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.integration.sync.run"].create({})

    def test_09_event_internal_state_write_allowed(self):
        event = self.create_event("109")
        event.with_context(**internal_context()).write({"state": "cancelled"})
        self.assertEqual(event.state, "cancelled")

    def test_10_event_attempt_relation_exists(self):
        self.assertEqual(self.env["fleetone.integration.event"]._fields["attempt_ids"].comodel_name, "fleetone.integration.attempt")

    def test_11_telemetry_meter_relation_exists(self):
        self.assertEqual(self.env["fleetone.integration.telemetry.message"]._fields["meter_reading_id"].comodel_name, "fleetone.vehicle.meter.line")

    def test_12_sync_run_profile_relation_exists(self):
        self.assertEqual(self.env["fleetone.integration.sync.run"]._fields["profile_id"].comodel_name, "fleetone.integration.sync.profile")
