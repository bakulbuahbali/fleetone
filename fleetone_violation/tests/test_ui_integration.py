# -*- coding: utf-8 -*-
from odoo.tests import tagged
from .common import ViolationCase


@tagged("post_install","-at_install")
class TestUiIntegration(ViolationCase):
    def test_01_main_action(self): self.assertEqual(self.env.ref("fleetone_violation.action_driver_violation").res_model,"fleetone.driver.violation")
    def test_02_line_action(self): self.assertEqual(self.env.ref("fleetone_violation.action_driver_violation_line").res_model,"fleetone.driver.violation.line")
    def test_03_appeal_action(self): self.assertEqual(self.env.ref("fleetone_violation.action_violation_appeal").res_model,"fleetone.violation.appeal")
    def test_04_settlement_action(self): self.assertEqual(self.env.ref("fleetone_violation.action_violation_settlement").res_model,"fleetone.violation.settlement")
    def test_05_ledger_action(self): self.assertEqual(self.env.ref("fleetone_violation.action_violation_point_ledger").res_model,"fleetone.violation.point.ledger")
    def test_06_event_action(self): self.assertEqual(self.env.ref("fleetone_violation.action_violation_event").res_model,"fleetone.violation.event")
    def test_07_notice_report(self): self.assertEqual(self.env.ref("fleetone_violation.action_report_violation_notice").model,"fleetone.driver.violation")
    def test_08_case_report(self): self.assertEqual(self.env.ref("fleetone_violation.action_report_violation_case_file").model,"fleetone.driver.violation")
    def test_09_driver_smart_action(self): action=self.driver.action_view_fleetone_violations(); self.assertEqual(action["res_model"],"fleetone.driver.violation")
    def test_10_print_notice_action(self): action=self.violation.action_print_notice(); self.assertIsInstance(action,dict)
