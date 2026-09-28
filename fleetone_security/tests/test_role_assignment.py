
# -*- coding: utf-8 -*-
from odoo import Command
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneSecurityRole(TransactionCase):

    def setUp(self):
        super().setUp()
        self.company = self.env.company
        self.user = self.env["res.users"].sudo().create({
            "name": "FleetOne Role Test User",
            "login": "fleetone-role-test-user",
            "email": "fleetone-role-test-user@example.test",
            "company_id": self.company.id,
            "company_ids": [Command.set([self.company.id])],
            "group_ids": [Command.set([self.env.ref("base.group_user").id])],
        })

    def test_role_code_format_and_constraint_object(self):
        role = self.env["fleetone.security.role"].create({
            "name": "Workshop User",
            "code": "workshop_user_test",
            "group_ids": [Command.set([self.env.ref("fleet.fleet_group_user").id])],
        })
        self.assertEqual(role.code, "workshop_user_test")
        self.assertTrue(hasattr(role, "_code_unique"))
        with self.assertRaises(ValidationError):
            self.env["fleetone.security.role"].create({
                "name": "Bad Code",
                "code": "Bad Code",
            })

    def test_assign_and_remove_role_uses_odoo19_group_ids(self):
        group = self.env.ref("fleet.fleet_group_user")
        role = self.env["fleetone.security.role"].create({
            "name": "Fleet Access",
            "code": "fleet_access_test",
            "group_ids": [Command.set([group.id])],
        })
        role.assign_to_users(self.user, with_notifications=False)
        self.assertIn(self.user, role.user_ids)
        self.assertIn(group, self.user.all_group_ids)

        role.remove_from_users(self.user, with_notifications=False)
        self.assertNotIn(self.user, role.user_ids)

    def test_fleetwise_business_scope_helper(self):
        department = self.env["fleetone.department"].create({
            "name": "Security Test Department",
            "code": "SECDEPT",
            "company_id": self.company.id,
        })
        location = self.env["fleetone.location"].create({
            "name": "Security Test Location",
            "code": "SECLOC",
            "company_id": self.company.id,
        })
        role = self.env["fleetone.security.role"].create({
            "name": "Scoped Role",
            "code": "scoped_role_test",
            "is_global": False,
            "company_id": self.company.id,
            "allowed_company_ids": [Command.set([self.company.id])],
            "allowed_department_ids": [Command.set([department.id])],
            "allowed_location_ids": [Command.set([location.id])],
            "group_ids": [Command.set([self.env.ref("base.group_user").id])],
        })
        scope = role.get_effective_scope()
        self.assertFalse(scope["is_global"])
        self.assertIn(self.company.id, scope["company_ids"])
        self.assertIn(department.id, scope["department_ids"])
        self.assertIn(location.id, scope["location_ids"])

    def test_security_manager_cannot_grant_settings_admin(self):
        manager_group = self.env.ref("fleetone_security.group_fleetone_security_manager")
        manager = self.env["res.users"].sudo().create({
            "name": "FleetOne Security Manager Test",
            "login": "fleetone-security-manager-test",
            "email": "fleetone-security-manager-test@example.test",
            "company_id": self.company.id,
            "company_ids": [Command.set([self.company.id])],
            "group_ids": [Command.set([manager_group.id])],
        })
        role = self.env["fleetone.security.role"].create({
            "name": "Forbidden Settings Role",
            "code": "forbidden_settings_role_test",
            "group_ids": [Command.set([self.env.ref("base.group_system").id])],
        })
        with self.assertRaises(AccessError):
            role.with_user(manager)._check_no_privilege_escalation()

