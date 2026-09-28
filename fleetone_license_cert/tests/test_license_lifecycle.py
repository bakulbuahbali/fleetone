# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCertCommon


@tagged("post_install", "-at_install")
class TestFleetOneLicenseLifecycle(FleetOneLicenseCertCommon):
    def test_10_new_license_starts_draft(self):
        self.assertEqual(self.license.state, "draft")

    def test_11_direct_state_write_is_blocked(self):
        with self.assertRaises(UserError):
            self.license.write({"state": "active"})

    def test_12_activate_license_uses_real_action(self):
        self.license.action_activate_record()
        self.assertEqual(self.license.state, "active")

    def test_13_suspend_and_reset_flow(self):
        self.license.action_activate_record()
        self.license.action_suspend_record()
        self.assertEqual(self.license.state, "suspended")
        self.license.action_set_to_draft()
        self.assertEqual(self.license.state, "draft")

    def test_14_expired_license_cannot_activate(self):
        expired = self.env["fleetone.driver.license"].create({
            "driver_id": self.driver.id,
            "license_type_id": self.license_type.id,
            "name": "Expired License",
            "issue_date": self.today - timedelta(days=365),
            "expiry_date": self.today - timedelta(days=1),
        })
        with self.assertRaises(ValidationError):
            expired.action_activate_record()

    def test_15_renewal_action_updates_dates(self):
        new_expiry = self.today + timedelta(days=365)
        self.license.action_renew_record(expiry_date=new_expiry, reason="Annual renewal")
        self.assertEqual(self.license.state, "active")
        self.assertEqual(self.license.expiry_date, new_expiry)
        self.assertEqual(self.license.lifecycle_note, "Annual renewal")

    def test_16_renewal_wizard_has_target(self):
        action = self.license.action_open_renewal_wizard()
        self.assertEqual(action["res_model"], "fleetone.license.cert.renewal.wizard")
        self.assertEqual(action["target"], "new")

    def test_17_certification_result_actions_are_real(self):
        self.certification.action_mark_pending_result()
        self.assertEqual(self.certification.result_status, "pending")
        self.certification.action_mark_passed()
        self.assertEqual(self.certification.result_status, "pass")
        self.certification.action_mark_failed()
        self.assertEqual(self.certification.result_status, "fail")

    def test_18_expiry_domain_contract(self):
        domain = self.license._domain_expiring_within(30)
        self.assertTrue(domain)
        self.assertIn(("expiry_date", "!=", False), domain)

