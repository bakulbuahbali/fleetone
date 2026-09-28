# -*- coding: utf-8 -*-
from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCertCommon


@tagged("post_install", "-at_install")
class TestFleetOneLicenseCertSecurityUI(FleetOneLicenseCertCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.read_user = cls.env["res.users"].create({
            "name": "License Read User",
            "login": "fleetone_license_read_user",
            "groups_id": [Command.set([cls.env.ref("fleetone_license_cert.group_license_cert_user").id])],
        })

    def test_28_base_user_cannot_write_license(self):
        with self.assertRaises(AccessError):
            self.license.with_user(self.read_user).write({"name": "Forbidden"})

    def test_29_security_roles_exist(self):
        for xmlid in (
            "fleetone_license_cert.group_license_cert_user",
            "fleetone_license_cert.group_license_cert_officer",
            "fleetone_license_cert.group_license_cert_auditor",
            "fleetone_license_cert.group_license_cert_manager",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_30_all_browsed_models_have_list_form_search(self):
        for model_key in (
            "license_type",
            "certification_type",
            "driver_license",
            "driver_certification",
            "driver_medical",
            "driver_training",
        ):
            for view_type in ("list", "search", "form"):
                self.assertTrue(self.env.ref("fleetone_license_cert.view_fleetone_%s_%s" % (model_key, view_type)))

    def test_31_license_form_has_enterprise_workflow(self):
        arch = self.env.ref("fleetone_license_cert.view_fleetone_driver_license_form").arch_db
        for contract in ("action_activate_record", "action_open_renewal_wizard", "widget=\"statusbar\"", "action_view_attachments", "action_receive_document"):
            self.assertIn(contract, arch)

    def test_32_certification_form_has_assessment_actions(self):
        arch = self.env.ref("fleetone_license_cert.view_fleetone_driver_certification_form").arch_db
        for contract in ("action_mark_pending_result", "action_mark_passed", "action_mark_failed", "action_open_renewal_wizard"):
            self.assertIn(contract, arch)

    def test_33_driver_form_has_smart_buttons_and_row_actions(self):
        arch = self.env.ref("fleetone_license_cert.view_fleetone_driver_form_inherit_license_cert").arch_db
        for contract in ("action_view_driver_licenses", "action_view_driver_certifications", "action_view_driver_medical", "action_view_driver_training", "action_open_record"):
            self.assertIn(contract, arch)

    def test_34_generic_internal_user_acl_does_not_grant_operational_write(self):
        generic_user = self.env.ref("base.group_user")
        operational_models = self.env["ir.model"].search([
            ("model", "in", [
                "fleetone.driver.license",
                "fleetone.driver.certification",
                "fleetone.driver.medical",
                "fleetone.driver.training",
            ])
        ])
        broad_write_acl = self.env["ir.model.access"].search([
            ("model_id", "in", operational_models.ids),
            ("group_id", "=", generic_user.id),
            ("perm_write", "=", True),
        ])
        self.assertFalse(broad_write_acl)

    def test_35_legacy_acl_id_is_preserved(self):
        self.assertTrue(self.env.ref("fleetone_license_cert.access_fleetone_license_cert_fleetone_license_cert"))
    def test_36_read_user_cannot_schedule_operational_review_activity(self):
        with self.assertRaises(AccessError):
            self.license.with_user(self.read_user).action_schedule_expiry_activity()



    def test_37_driver_compliance_status_is_searchable(self):
        field = self.env["fleetone.driver"]._fields["license_cert_compliance_status"]
        self.assertTrue(field.search)
        result = self.env["fleetone.driver"].search([
            ("license_cert_compliance_status", "in", ["compliant", "warning", "non_compliant"]),
        ])
        self.assertIn(self.driver, result)

    def test_38_driver_operational_compliance_is_searchable(self):
        field = self.env["fleetone.driver"]._fields["license_cert_operationally_compliant"]
        self.assertTrue(field.search)
        self.env["fleetone.driver"].search([
            ("license_cert_operationally_compliant", "in", [True]),
        ])

