
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import FleetOneTicklerCase


@tagged("post_install", "-at_install", "fleetone_tickler")
class TestFleetOneTicklerSecurityUI(FleetOneTicklerCase):
    def test_01_no_role_cannot_read_ticklers(self):
        self._new_tickler()
        with self.assertRaises(AccessError):
            self.env["fleetone.vehicle.tickler"].with_user(self.no_role).search([]).check_access("read")

    def test_02_viewer_is_read_only(self):
        tickler = self._new_tickler()
        tickler.with_user(self.viewer).check_access("read")
        with self.assertRaises(AccessError):
            tickler.with_user(self.viewer).write({"name": "Changed"})

    def test_03_user_cannot_delete_operational_tickler(self):
        tickler = self._new_tickler()
        tickler.action_open()
        with self.assertRaises(AccessError):
            tickler.with_user(self.user).unlink()

    def test_04_manager_can_delete_only_safe_history(self):
        tickler = self._new_tickler()
        tickler.with_user(self.manager).unlink()
        self.assertFalse(tickler.exists())

    def test_05_legacy_acl_id_is_preserved(self):
        acl = self.env.ref("fleetone_tickler.access_fleetone_tickler_fleetone_tickler")
        self.assertEqual(acl.model_id.model, "fleetone.vehicle.tickler")
        self.assertTrue(acl.perm_read and acl.perm_write and acl.perm_create)
        self.assertFalse(acl.perm_unlink)

    def test_06_security_groups_are_registered(self):
        for xmlid in [
            "fleetone_tickler.group_fleetone_tickler_viewer",
            "fleetone_tickler.group_fleetone_tickler_user",
            "fleetone_tickler.group_fleetone_tickler_auditor",
            "fleetone_tickler.group_fleetone_tickler_manager",
        ]:
            self.assertTrue(self.env.ref(xmlid))

    def test_07_main_view_has_statusbar_and_workflow_buttons(self):
        arch = self.env.ref("fleetone_tickler.view_fleetone_tickler_form").arch_db
        self.assertIn('widget="statusbar"', arch)
        self.assertIn('name="action_open"', arch)
        self.assertIn('name="action_done"', arch)
        self.assertIn('name="action_prepare_repair_package"', arch)

    def test_08_main_search_and_enterprise_list_exist(self):
        self.assertTrue(self.env.ref("fleetone_tickler.view_fleetone_tickler_search"))
        arch = self.env.ref("fleetone_tickler.view_fleetone_tickler_list").arch_db
        self.assertIn("repair_code_id", arch)
        self.assertIn("status", arch)

    def test_09_vehicle_has_smart_buttons_and_one2many(self):
        arch = self.env.ref("fleetone_tickler.fleet_vehicle_view_form_inherit_fleetone_tickler").arch_db
        self.assertIn("fleetone_tickler_open_count", arch)
        self.assertIn("fleetone_tickler_due_count", arch)
        self.assertIn("fleetone_tickler_ids", arch)
        self.assertIn("action_report_tickler_finding", arch)

    def test_10_history_view_is_read_only(self):
        arch = self.env.ref("fleetone_tickler.view_fleetone_tickler_event_list").arch_db
        self.assertIn('create="0"', arch)
        self.assertIn('edit="0"', arch)
        self.assertIn('delete="0"', arch)

    def test_11_due_and_attention_actions_exist(self):
        due = self.env.ref("fleetone_tickler.action_fleetone_due_ticklers")
        attention = self.env.ref("fleetone_tickler.action_fleetone_tickler_attention")
        self.assertEqual(due.res_model, "fleetone.vehicle.tickler")
        self.assertEqual(attention.res_model, "fleetone.vehicle.tickler")

    def test_12_reports_and_configuration_views_exist(self):
        self.assertTrue(self.env.ref("fleetone_tickler.action_report_fleetone_tickler_detail"))
        self.assertTrue(self.env.ref("fleetone_tickler.view_fleetone_tickler_category_search"))
        self.assertTrue(self.env.ref("fleetone_tickler.view_fleetone_tickler_template_search"))
        self.assertTrue(self.env.ref("fleetone_tickler.res_config_settings_view_form_inherit_fleetone_tickler"))

    def test_13_manager_event_acl_is_narrow_owner_delete_bridge(self):
        acl = self.env.ref("fleetone_tickler.access_tickler_event_manager")
        self.assertEqual(acl.model_id.model, "fleetone.tickler.event")
        self.assertEqual(acl.group_id, self.env.ref("fleetone_tickler.group_fleetone_tickler_manager"))
        self.assertTrue(acl.perm_read and acl.perm_unlink)
        self.assertFalse(acl.perm_write or acl.perm_create)

        tickler = self._new_tickler()
        event = tickler.event_ids[:1].with_user(self.manager)
        event.check_access("unlink")
        with self.assertRaises(AccessError):
            event.unlink()
        self.assertTrue(event.exists())

    def test_14_search_views_use_odoo19_structure(self):
        """Odoo 19 search roots/groups do not accept legacy display attributes."""
        for xmlid in [
            "fleetone_tickler.view_fleetone_tickler_category_search",
            "fleetone_tickler.view_fleetone_tickler_template_search",
            "fleetone_tickler.view_fleetone_tickler_search",
            "fleetone_tickler.view_fleetone_tickler_event_search",
        ]:
            arch = self.env.ref(xmlid).arch_db
            self.assertNotIn("<search string=", arch)
            self.assertNotIn("<group expand=", arch)
            self.assertNotIn('string="Group By"', arch)


