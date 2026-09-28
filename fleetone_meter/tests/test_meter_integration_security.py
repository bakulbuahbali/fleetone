# -*- coding: utf-8 -*-

from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import FleetOneMeterCase


@tagged("post_install", "-at_install")
class TestFleetOneMeterIntegrationSecurity(FleetOneMeterCase):

    def test_37_tracker_unit_payload_preserves_original_bridge_keys(self):
        vehicle = self._new_vehicle("INT-37")
        payload = vehicle.tracker_unit_id._prepare_meter_bridge_payload()
        required = {
            "tracker_unit_id", "vehicle_id", "company_id", "status",
            "tracker_enabled", "current_location_id", "current_location_type",
            "current_start_datetime", "current_duration_hours", "current_duration_days",
        }
        self.assertFalse(required - set(payload))

    def test_38_tracker_history_extension_exposes_original_fields(self):
        model = self.env["fleetone.tracker.history"]
        for field_name in (
            "meter_bridge_enabled", "meter_validation_state", "meter_validation_note",
            "meter_log_reference", "meter_delta_variance", "meter_reading_id",
        ):
            self.assertIn(field_name, model._fields)

    def test_39_tracker_transfer_wizard_has_meter_bridge_mode(self):
        field = self.env["fleetone.transfer.unit.wizard"]._fields["meter_bridge_mode"]
        self.assertEqual(field.type, "selection")

    def test_40_document_register_accepts_meter_scope(self):
        field = self.env["fleetone.document"]._fields["document_scope"]
        keys = {key for key, _label in field.selection}
        self.assertIn("meter", keys)

    def test_41_meter_owns_vehicle_meter_models_without_parallel_unit_master(self):
        self.assertIn("fleetone.vehicle.meter", self.env.registry)
        self.assertIn("fleetone.vehicle.meter.line", self.env.registry)
        self.assertNotIn("fleetone.vehicle.master", self.env.registry)

    def test_42_viewer_cannot_create_meter_master(self):
        vehicle = self._new_vehicle("SEC-42")
        with self.assertRaises(AccessError):
            self.env["fleetone.vehicle.meter"].with_user(self.meter_viewer).create({
                "vehicle_id": vehicle.id,
                "name": "Forbidden Viewer Meter",
                "meter_type": "hours",
                "uom": "hours",
            })

    def test_43_meter_user_cannot_create_meter_master(self):
        vehicle = self._new_vehicle("SEC-43")
        with self.assertRaises(AccessError):
            self.env["fleetone.vehicle.meter"].with_user(self.meter_user).create({
                "vehicle_id": vehicle.id,
                "name": "Forbidden User Meter",
                "meter_type": "hours",
                "uom": "hours",
            })

    def test_44_manager_can_create_secondary_meter(self):
        meter = self._new_secondary_meter(self._new_vehicle("SEC-44"), name="Manager Meter")
        self.assertTrue(meter)
        self.assertFalse(meter.is_primary)

    def test_45_enterprise_actions_are_registered(self):
        for xmlid in (
            "fleetone_meter.action_fleetone_vehicle_meter",
            "fleetone_meter.action_fleetone_meter_reading",
            "fleetone_meter.action_fleetone_meter_replacement",
            "fleetone_meter.action_fleetone_meter_rule",
        ):
            self.assertTrue(self.env.ref(xmlid, raise_if_not_found=False))

    def test_46_search_views_are_registered_for_all_persistent_meter_models(self):
        for xmlid in (
            "fleetone_meter.view_fleetone_vehicle_meter_search",
            "fleetone_meter.view_fleetone_meter_reading_search",
            "fleetone_meter.view_fleetone_meter_replacement_search",
            "fleetone_meter.view_fleetone_meter_rule_search",
        ):
            self.assertTrue(self.env.ref(xmlid, raise_if_not_found=False))

    def test_47_company_meter_policy_is_available(self):
        company = self.env.company
        self.assertIn(company.fleetone_meter_tracker_transfer_mode, {"none", "draft", "post"})
        self.assertGreaterEqual(company.fleetone_meter_default_max_backdate_days, 0)

    def test_48_tracker_history_can_create_authoritative_draft_reading(self):
        vehicle = self._new_vehicle("INT-48")
        unit = vehicle.tracker_unit_id
        location = self.env["fleetone.tracker.location"].create({
            "code": "MTR-INT-48",
            "name": "Meter Integration Location",
            "location_type": "yard",
            "company_id": self.env.company.id,
        })
        history = self.env["fleetone.tracker.history"]._create_from_transfer({
            "tracker_unit_id": unit.id,
            "location_id": location.id,
            "start_datetime": self.base_datetime,
            "start_meter_value": 10.0,
        })
        history.action_close_history(
            end_datetime=self._next_day(),
            end_meter_value=20.0,
        )
        history.with_user(self.meter_user).action_create_meter_reading_from_tracker()
        self.assertTrue(history.meter_reading_id)
        self.assertEqual(history.meter_reading_id.source, "tracker")
        self.assertEqual(history.meter_reading_id.state, "draft")

