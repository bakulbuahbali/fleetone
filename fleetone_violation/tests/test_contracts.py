# -*- coding: utf-8 -*-
from odoo.tests import tagged
from .common import ViolationCase


@tagged("post_install","-at_install")
class TestViolationContracts(ViolationCase):
    def test_01_driver_violation_model_exists(self): self.assertTrue(self.env.registry.get("fleetone.driver.violation"))
    def test_02_driver_violation_line_model_exists(self): self.assertTrue(self.env.registry.get("fleetone.driver.violation.line"))
    def test_03_original_event_fields_preserved(self):
        req={"active","company_id","currency_id","driver_id","line_ids","name","notes","state","total_cost","vehicle_id","violation_date"}; self.assertTrue(req.issubset(self.env["fleetone.driver.violation"]._fields))
    def test_04_original_event_methods_preserved(self):
        for name in ("_compute_total_cost","_onchange_driver_id","action_cancel","action_close","action_confirm","action_mark_paid","action_reset_to_draft","create"): self.assertTrue(hasattr(self.env["fleetone.driver.violation"],name))
    def test_05_original_line_fields_preserved(self):
        req={"active","company_id","cost","currency_id","driver_id","is_paid","is_payroll_deduct","note","violation_code_id","violation_id"}; self.assertTrue(req.issubset(self.env["fleetone.driver.violation.line"]._fields))
    def test_06_original_line_methods_preserved(self):
        for name in ("_check_company_consistency","_check_cost"): self.assertTrue(hasattr(self.env["fleetone.driver.violation.line"],name))
    def test_07_tracker_bridge_preserved(self): self.assertTrue(hasattr(self.env["fleetone.tracker.unit"],"_prepare_violation_bridge_payload"))
    def test_08_assignment_contract_present(self): self.assertTrue({"line_ids","state"}.issubset(self.env["fleetone.assignment"]._fields))
    def test_09_driver_assignment_contract_present(self): self.assertTrue({"driver_id","vehicle_id","start_datetime","stop_datetime","state"}.issubset(self.env["fleetone.driver.assignment"]._fields))
    def test_10_trip_contract_present(self): self.assertTrue({"driver_id","vehicle_id","actual_start","actual_end","state"}.issubset(self.env["fleetone.trip"]._fields))
    def test_11_payroll_reference_contract_present(self): self.assertTrue({"date_start","date_end","state"}.issubset(self.env["fleetone.payroll.period"]._fields))
    def test_12_historical_acl_xmlid_preserved(self): self.assertEqual(self.env.ref("fleetone_violation.access_fleetone_violation_fleetone_violation").model_id.model,"fleetone.driver.violation")
