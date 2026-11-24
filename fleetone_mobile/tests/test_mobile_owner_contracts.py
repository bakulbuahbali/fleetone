
# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneMobileOwnerContracts(TransactionCase):

    def test_01_tracker_mobile_bridge_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_mobile_bridge_payload"))

    def test_02_assignment_owner_actions_exist(self):
        model = self.env["fleetone.assignment"]
        for method in ("action_start", "action_hold", "action_resume"):
            self.assertTrue(hasattr(model, method))

    def test_03_trip_owner_services_exist(self):
        model = self.env["fleetone.trip"]
        self.assertTrue(hasattr(model, "_start_trip"))
        self.assertTrue(hasattr(model, "_complete_trip"))

    def test_04_trip_inspection_values_match_owner(self):
        selection = dict(self.env["fleetone.trip.inspection"]._fields["inspection_type"].selection)
        self.assertEqual(set(selection), {"pretrip", "posttrip"})

    def test_05_trip_inspection_comment_field_exists(self):
        self.assertIn("comment", self.env["fleetone.trip.inspection"]._fields)
        self.assertNotIn("notes", self.env["fleetone.trip.inspection"]._fields)

    def test_06_trip_inspection_line_values_match_owner(self):
        model = self.env["fleetone.trip.inspection.line"]
        self.assertEqual(set(dict(model._fields["result"].selection)), {"unchecked", "pass", "fail", "na"})

    def test_07_workshop_owner_actions_exist(self):
        model = self.env["fleetone.workshop.assignment"]
        for method in ("action_start", "action_pause", "action_complete"):
            self.assertTrue(hasattr(model, method))

    def test_08_meter_owner_service_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.vehicle.meter"], "create_reading_from_source"))

    def test_09_meter_source_has_api_value(self):
        selection = dict(self.env["fleetone.vehicle.meter.line"]._fields["source"].selection)
        self.assertIn("api", selection)

    def test_10_fuel_driver_is_hr_employee(self):
        self.assertEqual(self.env["fleetone.fuel.ticket"]._fields["driver_id"].comodel_name, "hr.employee")

    def test_11_fleetone_driver_has_employee_bridge(self):
        self.assertEqual(self.env["fleetone.driver"]._fields["employee_id"].comodel_name, "hr.employee")

    def test_12_fuel_source_kinds_match_owner(self):
        selection = dict(self.env["fleetone.fuel.ticket"]._fields["source_kind"].selection)
        self.assertIn("manual", selection)
        self.assertIn("external_vendor", selection)
        self.assertIn("pump_import", selection)

    def test_13_alert_owner_methods_exist(self):
        model = self.env["fleetone.alert.event"]
        self.assertTrue(hasattr(model, "_acknowledge"))
        self.assertTrue(hasattr(model, "_resolve"))

    def test_14_predecessor_mobile_smart_fields_exist(self):
        self.assertIn("fleetone_mobile_sync_count", self.env["fleetone.trip"]._fields)
        self.assertIn("fleetone_mobile_device_count", self.env["fleet.vehicle"]._fields)
        self.assertIn("fleetone_mobile_gps_count", self.env["fleetone.driver"]._fields)

