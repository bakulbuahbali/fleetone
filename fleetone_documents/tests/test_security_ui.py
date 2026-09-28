# -*- coding: utf-8 -*-
from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from .common import FleetOneDocumentsCommon


@tagged("post_install", "-at_install")
class TestFleetOneDocumentsSecurityUI(FleetOneDocumentsCommon):

    def _make_document_user(self, login):
        group = self.env.ref("fleetone_documents.group_document_user")
        return self.env["res.users"].with_context(no_reset_password=True).create(
            {
                "name": login,
                "login": login,
                "email": "%s@example.invalid" % login,
                "company_id": self.env.company.id,
                "company_ids": [Command.set([self.env.company.id])],
                "groups_id": [Command.link(group.id)],
            }
        )

    def test_21_groups_and_privilege_exist(self):
        for xmlid in (
            "fleetone_documents.group_document_user",
            "fleetone_documents.group_document_officer",
            "fleetone_documents.group_document_auditor",
            "fleetone_documents.group_document_manager",
            "fleetone_documents.res_groups_privilege_fleetone_documents",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_22_original_acl_xmlid_is_preserved(self):
        self.assertTrue(
            self.env.ref("fleetone_documents.access_fleetone_documents_fleetone_documents")
        )

    def test_23_generic_internal_user_does_not_receive_documents_acl(self):
        model = self.env["ir.model"]._get("fleetone.document")
        generic_group = self.env.ref("base.group_user")
        acl = self.env["ir.model.access"].search(
            [
                ("model_id", "=", model.id),
                ("group_id", "=", generic_group.id),
                "|", "|", "|",
                ("perm_read", "=", True),
                ("perm_write", "=", True),
                ("perm_create", "=", True),
                ("perm_unlink", "=", True),
            ]
        )
        self.assertFalse(acl)

    def test_24_ordinary_user_cannot_call_officer_lifecycle(self):
        user = self._make_document_user("fleetone-doc-user-24")
        with self.assertRaises(AccessError):
            self.document.with_user(user).action_confirm_document()

    def test_25_ordinary_user_cannot_reassign_non_draft(self):
        self.document.action_confirm_document()
        user = self._make_document_user("fleetone-doc-user-25")
        with self.assertRaises(AccessError):
            self.document.with_user(user).write({"vehicle_id": self.vehicle.id})

    def test_26_restricted_document_is_hidden_from_unassigned_user(self):
        user = self._make_document_user("fleetone-doc-user-26")
        restricted = self.document.copy(
            {
                "name": "Restricted Evidence",
                "confidentiality": "restricted",
                "responsible_id": self.env.user.id,
            }
        )
        visible_ids = self.env["fleetone.document"].with_user(user).search([]).ids
        self.assertNotIn(restricted.id, visible_ids)

    def test_27_responsible_user_can_read_restricted_document(self):
        user = self._make_document_user("fleetone-doc-user-27")
        restricted = self.document.copy(
            {
                "name": "Responsible Restricted Evidence",
                "confidentiality": "restricted",
                "responsible_id": user.id,
            }
        )
        self.assertIn(
            restricted.id,
            self.env["fleetone.document"].with_user(user).search([]).ids,
        )

    def test_28_document_form_has_real_statusbar_and_actions(self):
        arch = self.env.ref("fleetone_documents.view_fleetone_document_form").arch_db
        for token in (
            'widget="statusbar"',
            "action_confirm_document",
            "action_open_upload_wizard",
            "action_open_link_existing_wizard",
            "action_open_reassign_wizard",
            "action_set_as_current",
        ):
            self.assertIn(token, arch)

    def test_29_independent_models_have_search_views(self):
        for xmlid in (
            "fleetone_documents.view_fleetone_document_search",
            "fleetone_documents.view_fleetone_document_line_search",
            "fleetone_documents.view_fleetone_document_type_search",
            "fleetone_documents.view_fleetone_document_tag_search",
            "fleetone_documents.view_fleetone_driver_document_compat_search",
            "fleetone_documents.view_fleetone_driver_document_type_compat_search",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_30_predecessor_views_have_document_smart_buttons(self):
        for xmlid in (
            "fleetone_documents.fleet_vehicle_view_form_inherit_documents",
            "fleetone_documents.view_fleetone_driver_form_inherit_documents",
            "fleetone_documents.hr_employee_view_form_inherit_documents",
            "fleetone_documents.view_fleetone_component_registry_form_inherit_documents",
            "fleetone_documents.view_driver_license_form_inherit_documents",
            "fleetone_documents.view_vehicle_license_form_inherit_documents",
        ):
            arch = self.env.ref(xmlid).arch_db
            self.assertIn("Document", arch)

