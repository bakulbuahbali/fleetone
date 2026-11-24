# -*- coding: utf-8 -*-
from odoo.tests import tagged

from .common import PayrollTimeCase


@tagged("post_install", "-at_install")
class TestIntegrationContracts(PayrollTimeCase):
    def test_01_driver_time_handoff_fields_present(self):
        required = {"active","company_id","date","description","display_name","driver_id","duration_mode","employee_id","end_datetime","hours","name","notes","start_datetime","state","time_type"}
        self.assertTrue(required.issubset(self.env["fleetone.driver.time"]._fields))

    def test_02_tracker_bridge_method_present(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_payroll_time_bridge_payload"))

    def test_03_training_bridge_override_present(self):
        self.assertTrue(hasattr(self.env["fleetone.driver.training"], "_sync_time_tracker_create_or_update"))

    def test_04_repair_labor_contract_present(self):
        fields_map = self.env["fleetone.repair.labor"]._fields
        self.assertTrue({"mechanic_id","work_date","hours","amount"}.issubset(fields_map))

    def test_05_workshop_time_contract_present(self):
        fields_map = self.env["fleetone.workshop.time.entry"]._fields
        self.assertTrue({"mechanic_id","work_date","duration_hours","state"}.issubset(fields_map))

    def test_06_assignment_period_contract_present(self):
        fields_map = self.env["fleetone.driver.assignment"]._fields
        self.assertTrue({"driver_id","start_datetime","stop_datetime","state"}.issubset(fields_map))

    def test_07_trip_duration_contract_present(self):
        fields_map = self.env["fleetone.trip"]._fields
        self.assertTrue({"driver_id","actual_start","actual_end","actual_duration_hours","state"}.issubset(fields_map))

    def test_08_historical_acl_xmlid_exists(self):
        acl = self.env.ref("fleetone_payroll_time.access_fleetone_payroll_time_fleetone_payroll_time")
        self.assertEqual(acl.model_id.model, "fleetone.payroll.period")

    def test_09_reports_exist(self):
        self.assertEqual(self.env.ref("fleetone_payroll_time.action_report_payroll_register").model, "fleetone.payroll.period")
        self.assertEqual(self.env.ref("fleetone_payroll_time.action_report_payroll_productivity").model, "fleetone.payroll.period")

    def test_10_search_actions_exist(self):
        for xmlid in ("action_payroll_period", "action_payroll_time_line", "action_driver_time", "action_payroll_reason", "action_payroll_productivity", "action_payroll_event"):
            self.assertTrue(self.env.ref("fleetone_payroll_time.%s" % xmlid))

    def test_11_driver_smart_action_scoped(self):
        action = self.driver.action_view_payroll_time()
        self.assertEqual(action["res_model"], "fleetone.payroll.time.line")
        self.assertIn(("driver_id", "=", self.driver.id), action["domain"])

    def test_12_driver_productivity_action_scoped(self):
        action = self.driver.action_view_payroll_productivity()
        self.assertEqual(action["res_model"], "fleetone.payroll.productivity")
        self.assertIn(("driver_id", "=", self.driver.id), action["domain"])

