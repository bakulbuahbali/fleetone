from datetime import timedelta
from odoo.exceptions import AccessError
from odoo.tests import tagged
from .common import FleetOneLicenseCertCommon


@tagged("post_install", "-at_install")
class TestEmployeeExpiryReport(FleetOneLicenseCertCommon):
    def test_expired_medical_and_expiring_license_are_combined(self):
        self.license.write({"expiry_date": self.today + timedelta(days=5)})
        medical = self.env["fleetone.driver.medical"].create({
            "driver_id": self.driver.id, "medical_kind": "drug_screen",
            "issue_date": self.today - timedelta(days=900),
            "expiry_date": self.today - timedelta(days=700),
        })
        wizard = self.env["fleetone.employee.expiry.report"].create({
            "employee_id": self.employee.id, "as_of_date": self.today, "warning_days": 30,
        })
        wizard.action_generate()
        self.assertEqual(set(wizard.line_ids.mapped("credential_kind")), {"license", "medical"})
        medical_line = wizard.line_ids.filtered(lambda line: line.source_model == medical._name)
        self.assertEqual(medical_line.days_remaining, -700)
        self.assertEqual(medical_line.expiry_status, "expired")
        self.assertEqual(medical_line.action_open_source()["res_id"], medical.id)
        first_count = len(wizard.line_ids)
        wizard.action_generate()
        self.assertEqual(len(wizard.line_ids), first_count)
        wizard.expiry_scope = "expired"
        self.assertFalse(wizard.line_ids)
        wizard.action_generate()
        self.assertEqual(wizard.line_ids.mapped("credential_kind"), ["medical"])

    def test_draft_credentials_are_not_operationally_valid(self):
        self.assertFalse(self.license.is_allowed_to_drive)
        self.assertFalse(self.certification.is_operationally_valid)

    def test_report_lines_cannot_be_forged(self):
        wizard = self.env["fleetone.employee.expiry.report"].create({})
        with self.assertRaises(AccessError):
            self.env["fleetone.employee.expiry.report.line"].create({"wizard_id": wizard.id})

    def test_driver_status_updates_after_profile_activation(self):
        self.assertEqual(self.license.driver_status, "inactive")
        self.driver.action_activate()
        self.assertEqual(self.license.driver_status, "active")
        self.license.action_activate_record()
        self.assertTrue(self.license.is_allowed_to_drive)
        self.driver._transition_state("suspended", reason="Test")
        self.assertEqual(self.license.driver_status, "suspended")
        self.assertFalse(self.license.is_allowed_to_drive)
