# -*- coding: utf-8 -*-
from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneSecurityGuards(TransactionCase):

    def setUp(self):
        super().setUp()
        manager_group = self.env.ref("fleetone_security.group_fleetone_security_manager")
        self.manager = self.env["res.users"].sudo().create({
            "name": "FleetOne Guard Manager",
            "login": "fleetone-guard-manager",
            "email": "fleetone-guard-manager@example.test",
            "company_id": self.env.company.id,
            "company_ids": [Command.set([self.env.company.id])],
            "group_ids": [Command.set([manager_group.id])],
        })

    def test_audit_helper_creates_immutable_log(self):
        log = self.env["fleetone.security.audit.log"].create_log(
            name="Guard Test",
            event_type="config_change",
            severity="info",
            summary="Created by protected audit service.",
        )
        self.assertTrue(log)
        with self.assertRaises(AccessError):
            log.with_user(self.manager).write({"summary": "tamper"})

    def test_manager_can_create_role_but_not_delete_it(self):
        role = self.env["fleetone.security.role"].with_user(self.manager).create({
            "name": "Guarded Role",
            "code": "guarded_role_test",
            "group_ids": [Command.set([self.env.ref("base.group_user").id])],
        })
        self.assertTrue(role)
        with self.assertRaises(AccessError):
            role.with_user(self.manager).unlink()

    def test_portal_has_no_security_model_acl(self):
        portal_group = self.env.ref("base.group_portal")
        acl = self.env["ir.model.access"].sudo().search([
            ("model_id.model", "in", [
                "fleetone.security.role",
                "fleetone.security.role.line",
                "fleetone.security.access.review",
                "fleetone.security.access.review.line",
                "fleetone.security.audit.log",
            ]),
            ("group_id", "=", portal_group.id),
        ])
        self.assertFalse(acl)


    def test_audit_context_flags_cannot_authorize_tampering(self):
        log = self.env["fleetone.security.audit.log"].create_log(name="Original")
        Audit = self.env["fleetone.security.audit.log"].with_user(self.manager).with_context(
            fleetone_security_audit_internal=True, fleetone_security_audit_maintenance=True)
        with self.assertRaises(AccessError):
            Audit.create({"name": "Forged"})
        with self.assertRaises(AccessError):
            Audit.browse(log.id).write({"summary": "Forged"})
        with self.assertRaises(AccessError):
            Audit.browse(log.id).unlink()

    def test_audit_mixin_accepts_explicit_review_target(self):
        review = self.env["fleetone.security.access.review"].create({
            "name": "Target Regression", "company_id": self.env.company.id})
        logs = review._log_security_event(name="Target", target=self.manager)
        self.assertEqual(logs.target_model, "res.users")
        self.assertEqual(logs.target_res_id, self.manager.id)
