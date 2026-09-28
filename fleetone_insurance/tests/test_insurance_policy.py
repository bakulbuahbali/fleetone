# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import InsuranceCase


class TestInsurancePolicy(InsuranceCase):
    def test_01_policy_sequence_generated(self):
        self.assertNotIn(self.policy.policy_number, (False, "New", "/"))

    def test_02_policy_starts_draft(self):
        self.assertEqual(self.policy.state, "draft")

    def test_03_policy_has_created_event(self):
        self.assertTrue(self.policy.event_ids.filtered(lambda e: e.event_type == "policy_created"))

    def test_04_policy_activation_requires_real_children_and_succeeds(self):
        self.policy.action_activate()
        self.assertEqual(self.policy.state, "active")
        self.assertTrue(self.policy.activated_at)

    def test_05_suspend_resume(self):
        self.policy.action_activate(); self.policy.action_suspend()
        self.assertEqual(self.policy.state, "suspended")
        self.policy.action_resume(); self.assertEqual(self.policy.state, "active")

    def test_06_direct_state_write_blocked(self):
        with self.assertRaises(AccessError):
            self.policy.write({"state": "active"})

    def test_07_invalid_date_range_rejected(self):
        today = fields.Date.context_today(self.policy)
        with self.assertRaises(ValidationError):
            self.env["fleetone.insurance.policy"].create({
                "name": "Bad Dates", "insurer_id": self.insurer.id,
                "date_start": today, "date_end": today - timedelta(days=1),
            })

    def test_08_negative_insured_value_rejected(self):
        with self.assertRaises(ValidationError):
            self.policy.write({"insured_value": -1})

    def test_09_premium_totals(self):
        Premium = self.env["fleetone.insurance.premium"]
        Premium.create({"policy_id": self.policy.id, "premium_type": "base", "description": "Base", "amount": 1000})
        Premium.create({"policy_id": self.policy.id, "premium_type": "tax", "description": "Tax", "amount": 100})
        self.policy.invalidate_recordset()
        self.assertEqual(self.policy.premium_total, 1100)

    def test_10_mark_premium_paid(self):
        line = self.env["fleetone.insurance.premium"].create({"policy_id": self.policy.id, "premium_type": "base", "description": "Base", "amount": 1000})
        line.action_mark_paid(); self.assertTrue(line.paid)
        self.assertTrue(line.paid_date)

    def test_11_reset_premium_payment(self):
        line = self.env["fleetone.insurance.premium"].create({"policy_id": self.policy.id, "premium_type": "base", "description": "Base", "amount": 1000})
        line.action_mark_paid(); line.action_reset_payment(); self.assertFalse(line.paid)

    def test_12_primary_vehicle_summary_after_activation(self):
        self.policy.action_activate()
        self.vehicle.invalidate_recordset()
        self.assertEqual(self.vehicle.fleetone_primary_insurance_policy_id, self.policy)

    def test_13_policy_cancel_draft(self):
        self.policy.action_cancel(); self.assertEqual(self.policy.state, "cancelled")

    def test_14_terminal_policy_locked(self):
        self.policy.action_cancel()
        with self.assertRaises(AccessError):
            self.policy.write({"insured_value": 42})

    def test_15_renewal_wizard_action_available_only_after_activation(self):
        with self.assertRaises(UserError):
            self.policy.action_open_renewal_wizard()
        self.policy.action_activate()
        action = self.policy.action_open_renewal_wizard()
        self.assertEqual(action["res_model"], "fleetone.insurance.policy.renew.wizard")

