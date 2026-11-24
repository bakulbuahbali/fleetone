



# -*- coding: utf-8 -*-
"""Runtime contract checks prepared for the user's real Odoo 19 environment."""

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneTripContracts(TransactionCase):

    def test_01_owned_models_registered(self):
        for model in (
            "fleetone.trip", "fleetone.trip.route", "fleetone.trip.route.stop",
            "fleetone.trip.stop", "fleetone.trip.line", "fleetone.trip.expense",
            "fleetone.trip.inspection.template", "fleetone.trip.inspection.template.line",
            "fleetone.trip.inspection", "fleetone.trip.inspection.line",
            "fleetone.trip.event", "fleetone.trip.tag",
        ):
            self.assertIn(model, self.env)

    def test_02_transient_models_registered(self):
        for model in (
            "fleetone.trip.plan.wizard", "fleetone.trip.start.wizard",
            "fleetone.trip.end.wizard", "fleetone.trip.cancel.wizard",
            "fleetone.trip.skip.stop.wizard", "fleetone.trip.reject.expense.wizard",
        ):
            self.assertIn(model, self.env)

    def test_03_trip_lifecycle_contract(self):
        state = dict(self.env["fleetone.trip"]._fields["state"].selection)
        self.assertEqual(set(state), {"draft", "planned", "en_route", "completed", "cancelled"})

    def test_04_trip_core_resource_contract(self):
        fields = self.env["fleetone.trip"]._fields
        for name in ("vehicle_id", "driver_id", "assignment_id", "assignment_line_id", "driver_assignment_id"):
            self.assertIn(name, fields)

    def test_05_assignment_contract_is_read_link_not_redefinition(self):
        field = self.env["fleetone.trip"]._fields["assignment_line_id"]
        self.assertEqual(field.comodel_name, "fleetone.assignment.line")
        period = self.env["fleetone.trip"]._fields["driver_assignment_id"]
        self.assertEqual(period.comodel_name, "fleetone.driver.assignment")

    def test_06_tracker_bridge_preserved(self):
        Tracker = self.env["fleetone.tracker.unit"]
        self.assertTrue(hasattr(Tracker, "_prepare_trip_bridge_payload"))

    def test_07_trip_tracking_evidence_fields(self):
        fields = self.env["fleetone.trip"]._fields
        for name in ("tracker_unit_id", "tracker_start_location_id", "tracker_end_location_id", "tracker_start_location_code", "tracker_end_location_code"):
            self.assertIn(name, fields)

    def test_08_meter_evidence_fields(self):
        fields = self.env["fleetone.trip"]._fields
        for name in ("start_odometer", "end_odometer", "start_hour_meter", "end_hour_meter", "actual_distance"):
            self.assertIn(name, fields)

    def test_09_route_contract(self):
        Route = self.env["fleetone.trip.route"]
        for name in ("origin_location_id", "destination_location_id", "stop_ids", "planned_distance", "planned_duration_hours"):
            self.assertIn(name, Route._fields)

    def test_10_stop_lifecycle_contract(self):
        state = dict(self.env["fleetone.trip.stop"]._fields["state"].selection)
        self.assertEqual(set(state), {"planned", "arrived", "departed", "skipped"})

    def test_11_stop_backend_actions_exist(self):
        Stop = self.env["fleetone.trip.stop"]
        for method in ("action_arrive", "action_depart", "action_skip"):
            self.assertTrue(hasattr(Stop, method))

    def test_12_manifest_contract(self):
        Line = self.env["fleetone.trip.line"]
        for name in ("quantity", "weight_kg", "volume_m3", "loaded_at", "delivered_at"):
            self.assertIn(name, Line._fields)

    def test_13_manifest_actions_exist(self):
        Line = self.env["fleetone.trip.line"]
        for method in ("action_mark_loaded", "action_mark_delivered", "action_cancel"):
            self.assertTrue(hasattr(Line, method))

    def test_14_expense_is_operational_not_accounting_move(self):
        Expense = self.env["fleetone.trip.expense"]
        self.assertIn("amount", Expense._fields)
        self.assertIn("cost_code_id", Expense._fields)
        self.assertNotIn("move_id", Expense._fields)

    def test_15_expense_manager_actions_exist(self):
        Expense = self.env["fleetone.trip.expense"]
        self.assertTrue(hasattr(Expense, "action_approve"))
        self.assertTrue(hasattr(Expense, "action_reject"))

    def test_16_inspection_fleetwise_identity_contract(self):
        Inspection = self.env["fleetone.trip.inspection"]
        for name in ("trip_id", "vehicle_id", "driver_id", "employee_id", "odometer", "hour_meter", "passed", "comment"):
            self.assertIn(name, Inspection._fields)

    def test_17_inspection_posted_state_contract(self):
        state = dict(self.env["fleetone.trip.inspection"]._fields["state"].selection)
        self.assertEqual(set(state), {"draft", "posted"})

    def test_18_inspection_line_failure_contract(self):
        Line = self.env["fleetone.trip.inspection.line"]
        for name in ("result", "repair_code_id", "tickler_id", "comment"):
            self.assertIn(name, Line._fields)
        self.assertTrue(hasattr(Line, "action_create_tickler"))

    def test_19_tickler_trip_provenance_extension(self):
        Tickler = self.env["fleetone.vehicle.tickler"]
        for name in ("trip_id", "trip_inspection_id", "trip_inspection_line_id"):
            self.assertIn(name, Tickler._fields)

    def test_20_trip_event_immutable_api_shape(self):
        Event = self.env["fleetone.trip.event"]
        for name in ("event_type", "event_datetime", "message", "reason", "user_id"):
            self.assertIn(name, Event._fields)
        self.assertTrue(hasattr(Event, "action_open_trip"))

    def test_21_trip_workflow_actions_exist(self):
        Trip = self.env["fleetone.trip"]
        for method in ("action_plan", "action_back_to_draft", "action_open_start_wizard", "action_open_end_wizard", "action_open_cancel_wizard"):
            self.assertTrue(hasattr(Trip, method))

    def test_22_trip_navigation_actions_exist(self):
        Trip = self.env["fleetone.trip"]
        for method in ("action_view_stops", "action_view_inspections", "action_view_expenses", "action_view_events", "action_view_manifest", "action_view_ticklers", "action_open_assignment", "action_open_meter_readings", "action_open_fuel_window"):
            self.assertTrue(hasattr(Trip, method))

    def test_23_historical_acl_xml_id_preserved(self):
        acl = self.env.ref("fleetone_trip.access_fleetone_trip_fleetone_trip")
        self.assertEqual(acl.model_id.model, "fleetone.trip")

    def test_24_security_groups_registered(self):
        for xid in (
            "fleetone_trip.group_fleetone_trip_viewer",
            "fleetone_trip.group_fleetone_trip_user",
            "fleetone_trip.group_fleetone_trip_auditor",
            "fleetone_trip.group_fleetone_trip_manager",
            "fleetone_trip.group_fleetone_trip_admin",
        ):
            self.assertTrue(self.env.ref(xid))

    def test_25_professional_main_views_registered(self):
        for xid in (
            "fleetone_trip.view_trip_search", "fleetone_trip.view_trip_list",
            "fleetone_trip.view_trip_form", "fleetone_trip.view_trip_kanban",
            "fleetone_trip.view_trip_calendar",
        ):
            self.assertTrue(self.env.ref(xid))

    def test_26_route_views_registered(self):
        for xid in ("fleetone_trip.view_trip_route_search", "fleetone_trip.view_trip_route_list", "fleetone_trip.view_trip_route_form"):
            self.assertTrue(self.env.ref(xid))

    def test_27_inspection_views_registered(self):
        for xid in ("fleetone_trip.view_trip_inspection_search", "fleetone_trip.view_trip_inspection_list", "fleetone_trip.view_trip_inspection_form"):
            self.assertTrue(self.env.ref(xid))

    def test_28_reports_registered(self):
        self.assertTrue(self.env.ref("fleetone_trip.action_report_trip_sheet"))
        self.assertTrue(self.env.ref("fleetone_trip.action_report_trip_completion"))

    def test_29_schedule_review_cron_registered(self):
        cron = self.env.ref("fleetone_trip.ir_cron_fleetone_trip_deadline_review")
        self.assertEqual(cron.model_id.model, "fleetone.trip")

    def test_30_assignment_predecessor_navigation_extension(self):
        Assignment = self.env["fleetone.assignment"]
        self.assertIn("trip_ids", Assignment._fields)
        self.assertTrue(hasattr(Assignment, "action_view_trips"))

    def test_31_vehicle_predecessor_navigation_extension(self):
        Vehicle = self.env["fleet.vehicle"]
        self.assertIn("fleetone_trip_count", Vehicle._fields)
        self.assertTrue(hasattr(Vehicle, "action_open_fleetone_trips"))

    def test_32_driver_predecessor_navigation_extension(self):
        Driver = self.env["fleetone.driver"]
        self.assertIn("trip_count", Driver._fields)
        self.assertTrue(hasattr(Driver, "action_open_trips"))

    def test_33_trip_sequences_registered(self):
        self.assertTrue(self.env.ref("fleetone_trip.seq_fleetone_trip"))
        self.assertTrue(self.env.ref("fleetone_trip.seq_fleetone_trip_inspection"))

    def test_34_no_parallel_assignment_status_contract(self):
        self.assertIn("state", self.env["fleetone.driver.assignment"]._fields)
        self.assertNotIn("status", self.env["fleetone.driver.assignment"]._fields)

    def test_35_cron_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.trip"], "_cron_review_trip_deadlines"))




