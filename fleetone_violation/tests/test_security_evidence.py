# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests import tagged
from .common import ViolationCase


@tagged("post_install","-at_install")
class TestSecurityEvidence(ViolationCase):
    def test_01_event_created(self): self.assertTrue(self.violation.event_ids)
    def test_02_event_immutable(self):
        with self.assertRaises(AccessError): self.violation.event_ids[:1].write({"message":"tamper"})
    def test_03_event_unlink_denied(self):
        with self.assertRaises(AccessError): self.violation.event_ids[:1].unlink()
    def test_04_ledger_direct_create_denied(self):
        with self.assertRaises(AccessError): self.env["fleetone.violation.point.ledger"].create({"name":"X","source_key":"X","company_id":self.company.id,"driver_id":self.driver.id,"violation_id":self.violation.id,"signed_points":1,"entry_type":"assessment"})
    def test_05_ledger_unlink_denied(self):
        self.violation.action_confirm()
        with self.assertRaises(AccessError):
            self.violation.point_ledger_ids[:1].unlink()
    def test_06_driver_point_metric_present(self): self.assertIn("violation_point_balance",self.driver._fields)
    def test_07_vehicle_violation_metric_present(self): self.assertIn("fleetone_violation_count",self.env["fleet.vehicle"]._fields)
    def test_08_trip_violation_metric_present(self): self.assertIn("violation_count",self.env["fleetone.trip"]._fields)
    def test_09_assignment_violation_metric_present(self): self.assertIn("violation_count",self.env["fleetone.assignment"]._fields)
    def test_10_payroll_reference_metric_present(self): self.assertIn("violation_settlement_count",self.env["fleetone.payroll.period"]._fields)
