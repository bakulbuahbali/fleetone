

# -*- coding: utf-8 -*-

from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneDriverSecurityUI(TransactionCase):
    """Security and UI contract tests; buttons never replace backend authorization."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.driver = cls.env["fleetone.driver"].create({"name": "Security Driver"})
        cls.user = cls.env["res.users"].create({
            "name": "FleetOne Driver User Test",
            "login": "fleetone_driver_user_test",
            "group_ids": [Command.set([cls.env.ref("fleetone_driver.group_driver_user").id])],
        })
        cls.compliance = cls.env["res.users"].create({
            "name": "FleetOne Driver Compliance Test",
            "login": "fleetone_driver_compliance_test",
            "group_ids": [Command.set([cls.env.ref("fleetone_driver.group_compliance_officer").id])],
        })

    def test_26_driver_user_cannot_edit_master(self):
        with self.assertRaises(AccessError):
            self.driver.with_user(self.user).write({"name": "Forbidden"})

    def test_27_compliance_cannot_activate_driver(self):
        with self.assertRaises(AccessError):
            self.driver.with_user(self.compliance).action_activate()

    def test_28_compliance_can_create_structured_note(self):
        note = self.env["fleetone.driver.note"].with_user(self.compliance).create({
            "driver_id": self.driver.id,
            "subject": "Compliance Review",
            "note": "Documentation checked.",
        })
        self.assertEqual(note.driver_id, self.driver)

    def test_29_driver_views_have_explicit_search_list_form(self):
        for xmlid in (
            "fleetone_driver.view_fleetone_driver_list",
            "fleetone_driver.view_fleetone_driver_search",
            "fleetone_driver.view_fleetone_driver_form",
            "fleetone_driver.view_fleetone_driver_note_list",
            "fleetone_driver.view_fleetone_driver_note_search",
            "fleetone_driver.view_fleetone_driver_status_history_list",
            "fleetone_driver.view_fleetone_driver_status_history_search",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_30_driver_form_contains_enterprise_actions(self):
        arch = self.env.ref("fleetone_driver.view_fleetone_driver_form").arch_db
        for contract in (
            "action_activate",
            "action_open_leave_wizard",
            "action_open_suspend_wizard",
            "action_open_terminate_wizard",
            "widget=\"statusbar\"",
            "action_open_vehicles",
            "action_sync_profile_links",
            "action_open_note",
            "action_open_history",
        ):
            self.assertIn(contract, arch)

    def test_31_security_groups_are_separate_roles(self):
        self.assertTrue(self.env.ref("fleetone_driver.group_driver_user"))
        self.assertTrue(self.env.ref("fleetone_driver.group_compliance_officer"))
        self.assertTrue(self.env.ref("fleetone_driver.group_driver_auditor"))
        self.assertTrue(self.env.ref("fleetone_driver.group_driver_manager"))

    def test_32_status_history_has_no_mutating_acl(self):
        access = self.env["ir.model.access"].search([
            ("model_id.model", "=", "fleetone.driver.status.history"),
        ])
        self.assertFalse(any(a.perm_write or a.perm_create or a.perm_unlink for a in access))



