# -*- coding: utf-8 -*-
from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import InsuranceCase


class TestInsuranceClaim(InsuranceCase):
    def setUp(self):
        super().setUp()
        self.policy.action_activate()
        self.claim = self.env["fleetone.insurance.claim"].create({
            "policy_id": self.policy.id,
            "vehicle_id": self.vehicle.id,
            "company_id": self.company.id,
            "incident_datetime": fields.Datetime.now(),
            "description": "Minor collision at customer site.",
            "estimated_loss_amount": 5000,
        })

    def test_01_claim_sequence_generated(self):
        self.assertNotIn(self.claim.claim_number, (False, "New", "/"))

    def test_02_claim_registered_event(self):
        self.assertTrue(self.claim.event_ids.filtered(lambda e: e.event_type == "claim_registered"))

    def test_03_submit_claim(self):
        self.claim.action_submit(); self.assertEqual(self.claim.state, "submitted")
        self.assertTrue(self.claim.reported_datetime)

    def test_04_start_survey(self):
        self.claim.action_submit(); self.claim.action_start_survey(); self.assertEqual(self.claim.state, "survey")

    def test_05_claim_cost_drives_claimed_amount(self):
        self.env["fleetone.insurance.claim.cost"].create({"claim_id": self.claim.id, "description": "Repair", "cost_type": "repair", "claimed_amount": 3000})
        self.claim.invalidate_recordset(); self.assertEqual(self.claim.claimed_amount, 3000)

    def test_06_approve_claim(self):
        self.env["fleetone.insurance.claim.cost"].create({"claim_id": self.claim.id, "description": "Repair", "cost_type": "repair", "claimed_amount": 3000, "approved_amount": 2500})
        self.claim.action_submit(); self.claim.action_start_survey(); self.claim.action_approve()
        self.assertEqual(self.claim.state, "approved"); self.assertEqual(self.claim.approved_amount, 2500)

    def test_07_reject_requires_reason(self):
        self.claim.action_submit()
        with self.assertRaises(ValidationError):
            self.claim.action_reject()

    def test_08_reject_with_reason(self):
        self.claim.action_submit(); self.claim.rejection_reason = "Excluded incident"; self.claim.action_reject()
        self.assertEqual(self.claim.state, "rejected")

    def test_09_mark_paid_and_close(self):
        self.env["fleetone.insurance.claim.cost"].create({"claim_id": self.claim.id, "description": "Repair", "cost_type": "repair", "claimed_amount": 3000, "approved_amount": 2500, "paid_amount": 2500})
        self.claim.action_submit(); self.claim.action_start_survey(); self.claim.action_approve(); self.claim.action_mark_paid(); self.claim.action_close()
        self.assertEqual(self.claim.state, "closed"); self.assertTrue(self.claim.closed_datetime)

    def test_10_direct_claim_state_write_blocked(self):
        with self.assertRaises(AccessError):
            self.claim.write({"state": "submitted"})

    def test_11_paid_cannot_exceed_approved_cost(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.insurance.claim.cost"].create({"claim_id": self.claim.id, "description": "Bad", "cost_type": "repair", "claimed_amount": 100, "approved_amount": 80, "paid_amount": 90})

    def test_12_approved_cannot_exceed_claimed_cost(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.insurance.claim.cost"].create({"claim_id": self.claim.id, "description": "Bad", "cost_type": "repair", "claimed_amount": 100, "approved_amount": 110})

    def test_13_claim_open_navigation(self):
        self.assertEqual(self.claim.action_open_policy()["res_id"], self.policy.id)
        self.assertEqual(self.claim.action_open_vehicle()["res_id"], self.vehicle.id)

    def test_14_cannot_close_unsettled_claim(self):
        with self.assertRaises(UserError):
            self.claim.action_close()

    def test_15_claim_event_immutable(self):
        event = self.claim.event_ids[:1]
        with self.assertRaises(AccessError):
            event.write({"message": "tampered"})

