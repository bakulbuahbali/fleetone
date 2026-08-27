# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import tagged
from .common import ViolationCase


@tagged("post_install","-at_install")
class TestSettlementAppeal(ViolationCase):
    def _settlement(self,amount=100.0):
        self.violation.action_confirm()
        return self.env["fleetone.violation.settlement"].create({"violation_id":self.violation.id,"violation_line_id":self.line.id,"company_id":self.company.id,"amount":amount,"method":"external_payment","reference":"PAY-1"})
    def test_01_post_settlement(self): s=self._settlement(); s.action_post(); self.assertEqual(s.state,"posted")
    def test_02_post_settlement_updates_balance(self): s=self._settlement(); s.action_post(); self.assertEqual(self.violation.balance_amount,0.0)
    def test_03_full_settlement_marks_line_paid(self): s=self._settlement(); s.action_post(); self.assertTrue(self.line.is_paid)
    def test_04_mark_paid_requires_zero_balance(self):
        self.violation.action_confirm()
        with self.assertRaises(ValidationError):
            self.violation.action_mark_paid()
    def test_05_overpayment_rejected(self):
        self.violation.action_confirm()
        with self.assertRaises(ValidationError): self.env["fleetone.violation.settlement"].create({"violation_id":self.violation.id,"violation_line_id":self.line.id,"company_id":self.company.id,"amount":101.0,"method":"external_payment"})
    def test_06_posted_settlement_not_cancelled(self):
        s=self._settlement(); s.action_post()
        with self.assertRaises(UserError): s.action_cancel()
    def test_07_appeal_wizard_action_available(self): self.violation.action_confirm(); action=self.violation.action_open_appeal_wizard(); self.assertEqual(action["res_model"],"fleetone.violation.appeal.wizard")
    def test_08_settlement_wizard_action_available(self): self.violation.action_confirm(); action=self.violation.action_open_settle_wizard(); self.assertEqual(action["res_model"],"fleetone.violation.settle.wizard")
    def test_09_appeal_model_exists(self): self.assertTrue(self.env.registry.get("fleetone.violation.appeal"))
    def test_10_settlement_model_exists(self): self.assertTrue(self.env.registry.get("fleetone.violation.settlement"))
