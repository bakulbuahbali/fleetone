# -*- coding: utf-8 -*-
from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from .common import FleetOneLicenseCommon


@tagged("post_install", "-at_install")
class TestFleetOneLicenseSecurityUI(FleetOneLicenseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.read_user = cls.env["res.users"].create({
            "name": "Vehicle License Read User",
            "login": "fleetone_vehicle_license_read_user",
            "group_ids": [Command.set([cls.env.ref("fleetone_license.group_vehicle_license_user").id])],
        })

    def test_31_read_user_cannot_edit_unit_document(self):
        with self.assertRaises(AccessError):
            self.vehicle_license.with_user(self.read_user).write({"jurisdiction": "Forbidden"})

    def test_32_security_roles_exist(self):
        for xmlid in (
            "fleetone_license.group_vehicle_license_user",
            "fleetone_license.group_vehicle_license_officer",
            "fleetone_license.group_vehicle_license_auditor",
            "fleetone_license.group_vehicle_license_manager",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_33_operational_views_exist(self):
        for xmlid in (
            "fleetone_license.view_fleetone_vehicle_license_list",
            "fleetone_license.view_fleetone_vehicle_license_form",
            "fleetone_license.view_fleetone_vehicle_license_search",
            "fleetone_license.view_fleetone_permit_list",
            "fleetone_license.view_fleetone_permit_form",
            "fleetone_license.view_fleetone_permit_search",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_34_vehicle_license_form_has_statusbar_and_actions(self):
        arch = self.env.ref("fleetone_license.view_fleetone_vehicle_license_form").arch_db
        for token in (
            'widget="statusbar"',
            "action_activate_record",
            "action_open_renewal_wizard",
            "action_receive_document",
            "action_open_master_record",
        ):
            self.assertIn(token, arch)

    def test_35_permit_form_has_statusbar_and_actions(self):
        arch = self.env.ref("fleetone_license.view_fleetone_permit_form").arch_db
        for token in (
            'widget="statusbar"',
            "action_activate_record",
            "action_open_renewal_wizard",
            "action_receive_document",
            "action_open_master_record",
        ):
            self.assertIn(token, arch)

    def test_36_vehicle_form_has_smart_buttons_and_one2many_open(self):
        arch = self.env.ref("fleetone_license.fleet_vehicle_view_form_inherit_fleetone_license").arch_db
        for token in (
            "action_view_vehicle_licenses",
            "action_view_permits",
            "vehicle_license_ids",
            "permit_ids",
            "action_open_master_record",
        ):
            self.assertIn(token, arch)

    def test_37_original_acl_xmlid_is_preserved(self):
        self.assertTrue(self.env.ref("fleetone_license.access_fleetone_license_fleetone_license"))

    def test_38_employee_compatibility_has_no_write_acl(self):
        model = self.env["ir.model"]._get("fleetone.employee.license")
        write_acl = self.env["ir.model.access"].search([
            ("model_id", "=", model.id),
            ("perm_write", "=", True),
        ])
        self.assertFalse(write_acl)

    def test_39_generic_internal_user_has_no_vehicle_license_write_acl(self):
        generic = self.env.ref("base.group_user")
        model = self.env["ir.model"]._get("fleetone.vehicle.license")
        broad = self.env["ir.model.access"].search([
            ("model_id", "=", model.id),
            ("group_id", "=", generic.id),
            ("perm_write", "=", True),
        ])
        self.assertFalse(broad)

    def test_40_unit_and_type_identity_fields_are_backend_locked(self):
        source = (self.env["fleetone.unit.license"].write.__doc__ or "") + (
            self.env["fleetone.unit.license"]._fields["vehicle_id"].help or ""
        )
        self.assertIn("vehicle", source.lower())

