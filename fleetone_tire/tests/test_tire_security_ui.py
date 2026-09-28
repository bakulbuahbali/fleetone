
# -*- coding: utf-8 -*-

from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "fleetone_tire")
class TestFleetOneTireSecurityUI(TransactionCase):
    def test_01_legacy_acl_xmlid_is_preserved_and_hardened(self):
        acl = self.env.ref("fleetone_tire.access_fleetone_tire_fleetone_tire")
        self.assertEqual(acl.model_id.model, "fleetone.tire")
        self.assertEqual(acl.group_id, self.env.ref("fleetone_tire.group_fleetone_tire_user"))
        self.assertTrue(acl.perm_read and acl.perm_write and acl.perm_create)
        self.assertFalse(acl.perm_unlink)

    def test_02_dedicated_role_chain_exists(self):
        viewer = self.env.ref("fleetone_tire.group_fleetone_tire_viewer")
        user = self.env.ref("fleetone_tire.group_fleetone_tire_user")
        auditor = self.env.ref("fleetone_tire.group_fleetone_tire_auditor")
        manager = self.env.ref("fleetone_tire.group_fleetone_tire_manager")
        self.assertIn(viewer, user.implied_ids)
        self.assertIn(viewer, auditor.implied_ids)
        self.assertIn(user, manager.implied_ids)
        self.assertIn(auditor, manager.implied_ids)

    def test_03_all_tire_models_have_company_rules(self):
        models = {
            "fleetone.tire", "fleetone.tire.definition", "fleetone.tire.manufacturer",
            "fleetone.tire.location", "fleetone.tire.move", "fleetone.tire.flat",
            "fleetone.tire.retread", "fleetone.tire.inspection",
        }
        for model in models:
            self.assertTrue(self.env["ir.rule"].search_count([("model_id.model", "=", model)]), model)

    def test_04_movement_has_no_write_or_unlink_acl(self):
        rows = self.env["ir.model.access"].search([("model_id.model", "=", "fleetone.tire.move")])
        self.assertTrue(rows)
        self.assertFalse(any(rows.mapped("perm_write")))
        self.assertFalse(any(rows.mapped("perm_unlink")))

    def test_05_viewer_has_no_tire_write_acl(self):
        acl = self.env.ref("fleetone_tire.access_fleetone_tire_viewer")
        self.assertTrue(acl.perm_read)
        self.assertFalse(acl.perm_write or acl.perm_create or acl.perm_unlink)

    def test_06_tire_has_list_form_search_and_kanban_views(self):
        views = self.env["ir.ui.view"].search([("model", "=", "fleetone.tire")])
        types = set(views.mapped("type"))
        self.assertTrue({"list", "form", "search", "kanban", "pivot", "graph"}.issubset(types))

    def test_07_each_browse_model_has_search_view(self):
        for model in (
            "fleetone.tire", "fleetone.tire.definition", "fleetone.tire.manufacturer",
            "fleetone.tire.location", "fleetone.tire.move", "fleetone.tire.flat",
            "fleetone.tire.retread", "fleetone.tire.inspection",
        ):
            self.assertTrue(self.env["ir.ui.view"].search_count([("model", "=", model), ("type", "=", "search")]), model)

    def test_08_flat_retread_inspection_have_analytics_views(self):
        for model in ("fleetone.tire.flat", "fleetone.tire.retread", "fleetone.tire.inspection"):
            types = set(self.env["ir.ui.view"].search([("model", "=", model)]).mapped("type"))
            self.assertIn("pivot", types)
            self.assertIn("graph", types)

    def test_09_tire_form_has_real_statusbar_and_actions(self):
        arch = self.env.ref("fleetone_tire.view_fleetone_tire_form").arch_db
        self.assertIn('widget="statusbar"', arch)
        for method in (
            "action_open_move_wizard", "action_record_inspection", "action_record_flat",
            "action_record_retread", "action_open_scrap_wizard",
        ):
            self.assertIn(method, arch)

    def test_10_tire_form_has_smart_and_body_buttons(self):
        arch = self.env.ref("fleetone_tire.view_fleetone_tire_form").arch_db
        self.assertIn("oe_button_box", arch)
        self.assertIn("action_view_moves", arch)
        self.assertIn("action_duplicate_as_new", arch)
        self.assertIn("action_print_tire_card", arch)
        self.assertIn("action_print_tire_label", arch)

    def test_11_one2many_history_rows_have_navigation_buttons(self):
        arch = self.env.ref("fleetone_tire.view_fleetone_tire_form").arch_db
        self.assertGreaterEqual(arch.count("action_open_record"), 4)

    def test_12_vehicle_integration_has_smart_buttons_and_bulk_inspection(self):
        arch = self.env.ref("fleetone_tire.view_fleet_vehicle_form_inherit_tire").arch_db
        self.assertIn("action_view_fleetone_mounted_tires", arch)
        self.assertIn("action_view_fleetone_tire_history", arch)
        self.assertIn("action_open_fleetone_bulk_tire_inspection", arch)

    def test_13_purchase_integration_is_serialization_not_stock_reception(self):
        arch = self.env.ref("fleetone_tire.view_purchase_order_form_inherit_tire").arch_db
        self.assertIn("action_create_fleetone_tires", arch)
        self.assertIn("fleetone_tire_available_create_qty", arch)
        self.assertNotIn("stock.quant", arch)

    def test_14_tire_reports_exist(self):
        card = self.env.ref("fleetone_tire.action_report_fleetone_tire_card")
        label = self.env.ref("fleetone_tire.action_report_fleetone_tire_label")
        self.assertEqual(card.model, "fleetone.tire")
        self.assertEqual(label.model, "fleetone.tire")

    def test_15_tire_menu_reuses_inventory_root(self):
        menu = self.env.ref("fleetone_tire.menu_fleetone_tire_root")
        self.assertEqual(menu.parent_id, self.env.ref("fleetone_inventory.menu_fleetone_inventory_root"))

    def test_16_no_parallel_stock_quantity_field_on_tire_master(self):
        fields = self.env["fleetone.tire"]._fields
        self.assertNotIn("qty_on_hand", fields)
        self.assertNotIn("quantity", fields)
        self.assertNotIn("stock_quant_id", fields)

    def test_17_meter_and_purchase_bridges_are_installed(self):
        self.assertIn("fleetone_tire_count", self.env["purchase.order.line"]._fields)
        self.assertIn("fleetone_mounted_tire_count", self.env["fleetone.fuel.ticket"]._fields)
        self.assertTrue(hasattr(self.env["fleetone.vehicle.meter.line"], "action_post"))

    def test_18_tire_analysis_action_exists(self):
        action = self.env.ref("fleetone_tire.action_fleetone_tire_analysis")
        self.assertEqual(action.res_model, "fleetone.tire")
        self.assertIn("pivot", action.view_mode)
        self.assertIn("graph", action.view_mode)

