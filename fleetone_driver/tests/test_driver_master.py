

# -*- coding: utf-8 -*-

from odoo import Command, fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneDriverMaster(TransactionCase):
    """Meaningful business-flow tests for Driver identity and lifecycle."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Driver = cls.env["fleetone.driver"]
        cls.partner = cls.env["res.partner"].create({"name": "Driver Contact A"})
        cls.driver = cls.Driver.create({
            "name": "Driver A",
            "partner_id": cls.partner.id,
            "employee_number": "EMP-A",
            "date_hired": fields.Date.today(),
        })

    def test_01_new_driver_starts_draft(self):
        self.assertEqual(self.driver.state, "draft")
        self.assertTrue(self.driver.code)
        self.assertFalse(self.driver.operational_eligible)

    def test_02_driver_code_uses_sequence_contract(self):
        self.assertNotEqual(self.driver.code, "New")
        self.assertIn("DRV", self.driver.code)

    def test_03_manual_code_is_normalized(self):
        driver = self.Driver.create({"name": "Manual Code", "code": " drv special 01 "})
        self.assertEqual(driver.code, "DRV_SPECIAL_01")

    def test_04_duplicate_manual_code_is_disambiguated(self):
        first = self.Driver.create({"name": "First", "code": "DUP"})
        second = self.Driver.create({"name": "Second", "code": "DUP"})
        self.assertNotEqual(first.code, second.code)

    def test_05_negative_mechanic_rate_is_blocked(self):
        with self.assertRaises(ValidationError):
            self.Driver.create({"name": "Bad Rate", "ro_billing_rate": -1})

    def test_06_invalid_employment_date_is_blocked(self):
        with self.assertRaises(ValidationError):
            self.Driver.create({
                "name": "Bad Dates",
                "date_hired": "2026-08-10",
                "date_terminated": "2026-08-01",
            })

    def test_07_activate_creates_lifecycle_evidence(self):
        self.driver.action_activate()
        self.assertEqual(self.driver.state, "active")
        self.assertTrue(self.driver.operational_eligible)
        self.assertEqual(self.driver.status_history_count, 1)
        history = self.driver.status_history_ids
        self.assertEqual(history.previous_state, "draft")
        self.assertEqual(history.to_state, "active")

    def test_08_direct_state_write_is_blocked(self):
        with self.assertRaises(UserError):
            self.driver.write({"state": "active"})

    def test_09_leave_and_reinstate_flow(self):
        self.driver.action_activate()
        self.driver._transition_state("on_leave", reason="Annual leave")
        self.assertEqual(self.driver.state, "on_leave")
        self.assertFalse(self.driver.operational_eligible)
        self.driver.action_reinstate()
        self.assertEqual(self.driver.state, "active")
        self.assertTrue(self.driver.operational_eligible)
        self.assertEqual(self.driver.status_history_count, 3)

    def test_10_suspend_and_reinstate_flow(self):
        self.driver.action_activate()
        self.driver._transition_state("suspended", reason="Safety review")
        self.assertEqual(self.driver.state, "suspended")
        self.driver.action_reinstate()
        self.assertEqual(self.driver.state, "active")

    def test_11_terminate_sets_effective_date(self):
        self.driver.action_activate()
        self.driver._transition_state(
            "terminated",
            reason="Employment ended",
            effective_date=fields.Date.today(),
        )
        self.assertEqual(self.driver.state, "terminated")
        self.assertEqual(self.driver.date_terminated, fields.Date.today())
        self.assertFalse(self.driver.operational_eligible)

    def test_12_invalid_transition_is_blocked(self):
        with self.assertRaises(UserError):
            self.driver._transition_state("on_leave", reason="Not active yet")

    def test_13_code_locked_after_activation(self):
        self.driver.action_activate()
        with self.assertRaises(UserError):
            self.driver.write({"code": "CHANGED"})

    def test_14_structured_note_is_linked(self):
        note = self.env["fleetone.driver.note"].create({
            "driver_id": self.driver.id,
            "subject": "Operational note",
            "note": "Checked in at dispatch.",
        })
        self.assertEqual(note.driver_id, self.driver)
        self.assertEqual(self.driver.note_count, 1)

    def test_15_empty_structured_note_is_blocked(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.driver.note"].create({
                "driver_id": self.driver.id,
                "subject": "Empty",
                "note": "   ",
            })

    def test_16_lifecycle_history_is_immutable(self):
        self.driver.action_activate()
        history = self.driver.status_history_ids[:1]
        normal_user = self.env["res.users"].create({
            "name": "Driver Read User",
            "login": "driver_read_user_test",
            "group_ids": [Command.set([self.env.ref("fleetone_driver.group_driver_user").id])],
        })
        with self.assertRaises(AccessError):
            history.with_user(normal_user).write({"reason": "tamper"})

    def test_17_operational_driver_cannot_be_deleted(self):
        self.driver.action_activate()
        with self.assertRaises(UserError):
            self.driver.unlink()



