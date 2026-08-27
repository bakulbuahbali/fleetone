# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import tagged
from .common import ViolationCase


@tagged("post_install","-at_install")
class TestViolationFlow(ViolationCase):
    def test_01_sequence_assigned(self): self.assertNotEqual(self.violation.name,"New")
    def test_02_line_defaults_from_code(self): self.assertEqual(self.line.cost,100.0); self.assertEqual(self.line.points,3.0)
    def test_03_total_cost_computed(self): self.assertEqual(self.violation.total_cost,100.0)
    def test_04_submit_review(self): self.violation.action_submit_review(); self.assertEqual(self.violation.state,"review")
    def test_05_confirm_from_draft(self): self.violation.action_confirm(); self.assertEqual(self.violation.state,"confirmed")
    def test_06_confirm_posts_points(self): self.violation.action_confirm(); self.assertEqual(self.violation.effective_points,3.0)
    def test_07_confirm_sets_deadlines(self): self.violation.action_confirm(); self.assertTrue(self.violation.fine_due_date); self.assertTrue(self.violation.appeal_deadline)
    def test_08_direct_state_write_blocked_for_noninternal(self):
        with self.assertRaises(AccessError):
            self.violation.write({"state":"confirmed"})
    def test_09_negative_cost_rejected(self):
        with self.assertRaises(ValidationError): self.line.write({"cost":-1})
    def test_10_cancel_reverses_points(self): self.violation.action_confirm(); self.violation.action_cancel(); self.assertEqual(self.violation.effective_points,0.0); self.assertEqual(self.violation.state,"cancelled")
    def test_11_reset_reverses_points(self): self.violation.action_confirm(); self.violation.action_reset_to_draft(); self.assertEqual(self.violation.state,"draft"); self.assertEqual(self.violation.effective_points,0.0)
    def test_12_resolve_context_action_contract(self): self.assertTrue(hasattr(self.violation,"action_resolve_operational_context"))
