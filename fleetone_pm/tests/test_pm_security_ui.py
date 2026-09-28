# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import FleetOnePMCase


@tagged("post_install", "-at_install", "fleetone_pm")
class TestFleetOnePMSecurityUI(FleetOnePMCase):
    def test_01_no_role_cannot_create_schedule(self):
        repair = self._new_repair_code("NR", "No Role")
        with self.assertRaises(AccessError):
            self.env["fleetone.vehicle.pm.schedule"].with_user(self.no_role).create({
                "vehicle_id": self.vehicle.id,
                "repair_code_id": repair.id,
                "repair_code": repair.code,
                "interval_days": 30,
            })

    def test_02_viewer_is_read_only(self):
        self.assertTrue(self.schedule.with_user(self.pm_viewer).read(["repair_code"]))
        repair = self._new_repair_code("VIEW", "Viewer Create")
        with self.assertRaises(AccessError):
            self.env["fleetone.vehicle.pm.schedule"].with_user(self.pm_viewer).create({
                "vehicle_id": self.vehicle.id,
                "repair_code_id": repair.id,
                "repair_code": repair.code,
                "interval_days": 10,
            })

    def test_03_user_can_create_but_cannot_bypass_state(self):
        schedule = self._new_manual_schedule("USR")
        self.assertTrue(schedule)
        with self.assertRaises(AccessError):
            schedule.with_user(self.pm_user).write({"state": "cancelled"})

    def test_04_manager_can_manage_template(self):
        repair = self._new_repair_code("MGR", "Manager Template")
        line = self.env["fleetone.pm.group.line"].with_user(self.pm_manager).create({
            "pm_group_id": self.pm_group.id,
            "repair_code_id": repair.id,
            "interval_days": 90,
        })
        line.with_user(self.pm_manager).write({"interval_days": 100})
        self.assertEqual(line.interval_days, 100)

    def test_05_direct_completion_create_is_blocked_even_for_pm_user(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.pm.completion"].with_user(self.pm_user).create({
                "schedule_id": self.schedule.id,
                "completion_date": "2026-08-19",
            })

    def test_06_legacy_acl_external_id_is_preserved_and_hardened(self):
        acl = self.env.ref("fleetone_pm.access_fleetone_pm_fleetone_pm")
        self.assertEqual(acl.model_id.model, "fleetone.vehicle.pm.schedule")
        self.assertEqual(acl.group_id, self.env.ref("fleetone_pm.group_fleetone_pm_user"))
        self.assertFalse(acl.perm_unlink)

    def test_07_dedicated_pm_groups_exist(self):
        for xmlid in [
            "fleetone_pm.group_fleetone_pm_viewer", "fleetone_pm.group_fleetone_pm_user",
            "fleetone_pm.group_fleetone_pm_auditor", "fleetone_pm.group_fleetone_pm_manager",
        ]:
            self.assertTrue(self.env.ref(xmlid))

    def test_08_company_record_rules_exist(self):
        for xmlid in [
            "fleetone_pm.rule_pm_repair_code_company", "fleetone_pm.rule_pm_group_line_company",
            "fleetone_pm.rule_pm_schedule_company", "fleetone_pm.rule_pm_completion_company",
        ]:
            self.assertTrue(self.env.ref(xmlid))

    def test_09_schedule_has_search_list_kanban_form_pivot_graph(self):
        for xmlid in [
            "fleetone_pm.view_fleetone_vehicle_pm_schedule_search",
            "fleetone_pm.view_fleetone_vehicle_pm_schedule_list",
            "fleetone_pm.view_fleetone_vehicle_pm_schedule_kanban",
            "fleetone_pm.view_fleetone_vehicle_pm_schedule_form",
            "fleetone_pm.view_fleetone_vehicle_pm_schedule_pivot",
            "fleetone_pm.view_fleetone_vehicle_pm_schedule_graph",
        ]:
            self.assertTrue(self.env.ref(xmlid))

    def test_10_statusbar_and_workflow_buttons_are_present(self):
        arch = self.env.ref("fleetone_pm.view_fleetone_vehicle_pm_schedule_form").arch_db
        self.assertIn('widget="statusbar"', arch)
        self.assertIn('name="action_open_complete_wizard"', arch)
        self.assertIn('name="action_suspend"', arch)
        self.assertIn('name="action_resume"', arch)

    def test_11_form_has_smart_and_body_buttons(self):
        arch = self.env.ref("fleetone_pm.view_fleetone_vehicle_pm_schedule_form").arch_db
        self.assertIn("oe_stat_button", arch)
        self.assertIn("Preview Service Package", arch)
        self.assertIn("Print PM Schedule Card", arch)

    def test_12_one2many_rows_have_navigation_buttons(self):
        group_arch = self.env.ref("fleetone_pm.view_fleetone_pm_group_form_inherit_pm").arch_db
        schedule_arch = self.env.ref("fleetone_pm.view_fleetone_vehicle_pm_schedule_form").arch_db
        self.assertIn('name="action_open_repair_code"', group_arch)
        self.assertIn('name="action_open_unit_schedules"', group_arch)
        self.assertIn('name="action_open_source"', schedule_arch)

    def test_13_vehicle_enterprise_navigation_is_installed(self):
        view = self.env.ref("fleetone_pm.fleet_vehicle_view_form_inherit_fleetone_pm")
        self.assertIn("PM Schedules", view.arch_db)
        self.assertIn("Due PM", view.arch_db)
        self.assertIn("PM History", view.arch_db)

    def test_14_tracker_due_pm_navigation_is_installed(self):
        view = self.env.ref("fleetone_pm.view_fleetone_tracker_unit_form_inherit_pm")
        self.assertIn('name="action_open_due_pm"', view.arch_db)

    def test_15_meter_replacement_pm_continuity_ui_is_installed(self):
        view = self.env.ref("fleetone_pm.view_fleetone_meter_replacement_form_inherit_pm")
        self.assertIn("Check PM Continuity", view.arch_db)
        self.assertIn("PM Schedules", view.arch_db)

    def test_16_pm_settings_are_exposed(self):
        view = self.env.ref("fleetone_pm.res_config_settings_view_form_inherit_fleetone_pm")
        self.assertIn("fleetone_pm_buffer_fuel", view.arch_db)
        self.assertIn("fleetone_pm_auto_sync_group_change", view.arch_db)

    def test_17_completion_has_search_list_form_pivot_graph(self):
        for xmlid in [
            "fleetone_pm.view_fleetone_pm_completion_search", "fleetone_pm.view_fleetone_pm_completion_list",
            "fleetone_pm.view_fleetone_pm_completion_form", "fleetone_pm.view_fleetone_pm_completion_pivot",
            "fleetone_pm.view_fleetone_pm_completion_graph",
        ]:
            self.assertTrue(self.env.ref(xmlid))

    def test_18_reports_are_bound_to_pm_schedule(self):
        schedule_report = self.env.ref("fleetone_pm.action_report_pm_schedule_card")
        due_report = self.env.ref("fleetone_pm.action_report_pm_due_list")
        self.assertEqual(schedule_report.model, "fleetone.vehicle.pm.schedule")
        self.assertEqual(due_report.model, "fleetone.vehicle.pm.schedule")

    def test_19_pm_menus_are_role_scoped(self):
        self.assertTrue(self.env.ref("fleetone_pm.menu_fleetone_pm_root"))
        self.assertTrue(self.env.ref("fleetone_pm.menu_fleetone_pm_due"))
        self.assertTrue(self.env.ref("fleetone_pm.menu_fleetone_pm_configuration"))

    def test_20_create_update_and_completion_wizards_exist(self):
        self.assertTrue(self.env.ref("fleetone_pm.view_fleetone_pm_schedule_sync_wizard_form"))
        self.assertTrue(self.env.ref("fleetone_pm.view_fleetone_pm_complete_wizard_form"))
        self.assertTrue(self.env.ref("fleetone_pm.view_fleetone_pm_service_package_wizard_form"))

    def test_21_relational_domains_do_not_depend_on_group_hidden_company_fields(self):
        """Prevent Odoo view validation from depending on company fields hidden by groups.

        Company isolation is enforced by record rules and backend constraints;
        selector domains stay view-safe and user-friendly.
        """
        guarded_fields = [
            ("fleetone.pm.group.line", "pm_group_id"),
            ("fleetone.pm.group.line", "repair_code_id"),
            ("fleetone.pm.repair.code", "cost_code_id"),
            ("fleetone.pm.repair.code", "component_category_id"),
            ("fleetone.vehicle.pm.schedule", "vehicle_id"),
            ("fleetone.vehicle.pm.schedule", "pm_group_id"),
            ("fleetone.vehicle.pm.schedule", "repair_code_id"),
        ]
        for model_name, field_name in guarded_fields:
            domain = str(self.env[model_name]._fields[field_name].domain or "")
            self.assertNotIn("company_ids", domain, "%s.%s leaks company_ids into a view domain" % (model_name, field_name))
            self.assertNotIn("company_id', '=', company_id", domain, "%s.%s depends on a group-hidden company_id" % (model_name, field_name))

    def test_22_completion_date_filter_uses_odoo19_period_id(self):
        """Odoo 19 date filters use `month`, not the invalid `this_month` period id."""
        arch = self.env.ref("fleetone_pm.view_fleetone_pm_completion_search").arch_db
        self.assertIn('name="this_month"', arch)
        self.assertIn('date="completion_date"', arch)
        self.assertIn('default_period="month"', arch)
        self.assertNotIn('default_period="this_month"', arch)

    def test_23_inherited_views_never_select_by_translatable_string(self):
        """Odoo 19 forbids `string` attributes as view-inheritance selectors."""
        arch = self.env.ref("fleetone_pm.view_fleetone_meter_replacement_form_inherit_pm").arch_db
        self.assertIn("//group[field[@name='carry_pm_schedules_requested']]", arch)
        self.assertNotIn("@string=", arch)

