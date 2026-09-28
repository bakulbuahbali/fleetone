# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo.exceptions import ValidationError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCertCommon


@tagged("post_install", "-at_install")
class TestFleetOneLicenseMaster(FleetOneLicenseCertCommon):
    def test_01_required_models_are_registered(self):
        for model in (
            "fleetone.license.type",
            "fleetone.certification.type",
            "fleetone.driver.license",
            "fleetone.driver.certification",
            "fleetone.driver.medical",
            "fleetone.driver.training",
        ):
            self.assertIn(model, self.env.registry.models)

    def test_02_license_type_code_is_normalized(self):
        record = self.env["fleetone.license.type"].create({"name": "Special", "code": " sim a ", "company_id": self.env.company.id})
        self.assertEqual(record.code, "SIM_A")

    def test_03_license_type_negative_reminder_is_blocked(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.license.type"].create({"name": "Bad", "code": "BAD", "company_id": self.env.company.id, "default_reminder_days": -1})

    def test_04_driver_license_reclaims_driver_relation(self):
        self.assertEqual(self.license.driver_id, self.driver)
        self.assertEqual(self.license.employee_id, self.employee)

    def test_05_driver_license_legacy_number_alias(self):
        self.assertEqual(self.license.license_number, "DL-TEST-001")
        self.license.license_number = "DL-TEST-002"
        self.assertEqual(self.license.reference, "DL-TEST-002")

    def test_06_driver_license_legacy_expiry_aliases_exist(self):
        self.assertIn("days_to_expire", self.license._fields)
        self.assertIn("is_due_soon", self.license._fields)
        self.assertIn("is_certification", self.license._fields)

    def test_07_driver_license_wrong_date_is_blocked(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.driver.license"].create({
                "driver_id": self.driver.id,
                "license_type_id": self.license_type.id,
                "name": "Bad Dates",
                "issue_date": self.today,
                "expiry_date": self.today - timedelta(days=1),
            })

    def test_08_certification_links_driver_and_employee(self):
        self.assertEqual(self.certification.driver_id, self.driver)
        self.assertEqual(self.certification.employee_id, self.employee)

    def test_09_driver_profile_has_compliance_navigation(self):
        self.assertEqual(self.driver.license_count, 1)
        self.assertEqual(self.driver.certification_count, 1)
        self.assertIn(self.driver.license_cert_compliance_status, ("compliant", "warning", "non_compliant"))

