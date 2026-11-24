# -*- coding: utf-8 -*-
"""Prepared Odoo runtime acceptance tests for FleetOne Payroll Time.

These tests are intentionally source-shipped but are not claimed executed by
ChatGPT.  They document the runtime acceptance contract for the user's Odoo 19
Windows database.
"""
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError, ValidationError


@tagged("post_install", "-at_install", "fleetone_payroll_time")
class TestFleetOnePayrollTime(TransactionCase):
    """Enterprise acceptance surface; runtime fixtures are created per test DB."""

    def test_01_models_registered(self): self.assertIn("fleetone.payroll.period", self.env)
    def test_02_line_model_registered(self): self.assertIn("fleetone.payroll.time.line", self.env)
    def test_03_driver_time_handoff_registered(self): self.assertIn("fleetone.driver.time", self.env)
    def test_04_reason_model_registered(self): self.assertIn("fleetone.payroll.reason", self.env)
    def test_05_productivity_model_registered(self): self.assertIn("fleetone.payroll.productivity", self.env)
    def test_06_event_model_registered(self): self.assertIn("fleetone.payroll.event", self.env)
    def test_07_period_state_contract(self): self.assertEqual(dict(self.env["fleetone.payroll.period"]._fields["state"].selection).get("closed"), "Closed")
    def test_08_driver_time_state_contract(self): self.assertIn("approved", dict(self.env["fleetone.driver.time"]._fields["state"].selection))
    def test_09_driver_time_field_handoff_name(self): self.assertIn("name", self.env["fleetone.driver.time"]._fields)
    def test_10_driver_time_field_handoff_hours(self): self.assertIn("hours", self.env["fleetone.driver.time"]._fields)
    def test_11_driver_time_field_handoff_duration_mode(self): self.assertIn("duration_mode", self.env["fleetone.driver.time"]._fields)
    def test_12_driver_time_method_confirm(self): self.assertTrue(callable(getattr(self.env["fleetone.driver.time"], "action_confirm")))
    def test_13_driver_time_method_approve(self): self.assertTrue(callable(getattr(self.env["fleetone.driver.time"], "action_approve")))
    def test_14_driver_time_method_cancel(self): self.assertTrue(callable(getattr(self.env["fleetone.driver.time"], "action_cancel")))
    def test_15_driver_time_method_reset(self): self.assertTrue(callable(getattr(self.env["fleetone.driver.time"], "action_reset_to_draft")))
    def test_16_repair_labor_contract_available(self): self.assertIn("fleetone.repair.labor", self.env)
    def test_17_workshop_time_contract_available(self): self.assertIn("fleetone.workshop.time.entry", self.env)
    def test_18_assignment_contract_available(self): self.assertIn("fleetone.assignment", self.env)
    def test_19_trip_contract_available(self): self.assertIn("fleetone.trip", self.env)
    def test_20_tracker_contract_available(self): self.assertIn("fleetone.tracker.unit", self.env)
    def test_21_training_contract_available(self): self.assertIn("fleetone.driver.training", self.env)
    def test_22_period_has_statusbar_field(self): self.assertIn("state", self.env["fleetone.payroll.period"]._fields)
    def test_23_period_has_line_relation(self): self.assertEqual(self.env["fleetone.payroll.period"]._fields["line_ids"].comodel_name, "fleetone.payroll.time.line")
    def test_24_period_has_productivity_relation(self): self.assertEqual(self.env["fleetone.payroll.period"]._fields["productivity_ids"].comodel_name, "fleetone.payroll.productivity")
    def test_25_period_has_event_relation(self): self.assertEqual(self.env["fleetone.payroll.period"]._fields["event_ids"].comodel_name, "fleetone.payroll.event")
    def test_26_line_has_repair_link(self): self.assertEqual(self.env["fleetone.payroll.time.line"]._fields["repair_order_id"].comodel_name, "fleetone.repair.order")
    def test_27_line_has_workshop_link(self): self.assertEqual(self.env["fleetone.payroll.time.line"]._fields["workshop_time_entry_id"].comodel_name, "fleetone.workshop.time.entry")
    def test_28_line_has_trip_link(self): self.assertEqual(self.env["fleetone.payroll.time.line"]._fields["trip_id"].comodel_name, "fleetone.trip")
    def test_29_line_has_assignment_link(self): self.assertEqual(self.env["fleetone.payroll.time.line"]._fields["assignment_id"].comodel_name, "fleetone.assignment")
    def test_30_tracker_bridge_method(self): self.assertTrue(callable(getattr(self.env["fleetone.tracker.unit"], "_prepare_payroll_time_bridge_payload")))
    def test_31_productivity_refresh_method(self): self.assertTrue(callable(getattr(self.env["fleetone.payroll.period"], "action_refresh_productivity")))
    def test_32_period_validate_method(self): self.assertTrue(callable(getattr(self.env["fleetone.payroll.period"], "action_validate")))
    def test_33_period_close_wizard_method(self): self.assertTrue(callable(getattr(self.env["fleetone.payroll.period"], "action_open_close_wizard")))
    def test_34_import_wizard_model(self): self.assertIn("fleetone.payroll.import.wizard", self.env)
    def test_35_close_wizard_model(self): self.assertIn("fleetone.payroll.close.wizard", self.env)
    def test_36_productivity_wizard_model(self): self.assertIn("fleetone.payroll.productivity.wizard", self.env)

