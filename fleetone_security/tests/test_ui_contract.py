
# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneSecurityUIContract(TransactionCase):

    def test_required_actions_views_and_menus_exist(self):
        xmlids = [
            "fleetone_security.view_fleetone_security_role_list",
            "fleetone_security.view_fleetone_security_role_form",
            "fleetone_security.view_fleetone_security_role_search",
            "fleetone_security.view_fleetone_security_access_review_list",
            "fleetone_security.view_fleetone_security_access_review_form",
            "fleetone_security.view_fleetone_security_access_review_search",
            "fleetone_security.view_fleetone_security_audit_log_list",
            "fleetone_security.view_fleetone_security_audit_log_form",
            "fleetone_security.view_fleetone_security_audit_log_search",
            "fleetone_security.action_fleetone_security_role",
            "fleetone_security.action_fleetone_security_access_review",
            "fleetone_security.action_fleetone_security_audit_log",
            "fleetone_security.menu_fleetone_security_root",
        ]
        for xmlid in xmlids:
            self.assertTrue(self.env.ref(xmlid, raise_if_not_found=False), xmlid)

    def test_security_group_hierarchy_does_not_grant_settings_admin(self):
        settings = self.env.ref("base.group_system")
        for xmlid in (
            "fleetone_security.group_fleetone_security_auditor",
            "fleetone_security.group_fleetone_security_manager",
            "fleetone_security.group_fleetone_security_admin",
        ):
            group = self.env.ref(xmlid)
            self.assertNotIn(settings, group.all_implied_ids)

