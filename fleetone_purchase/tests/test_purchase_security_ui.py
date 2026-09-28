
# -*- coding: utf-8 -*-
"""Registry, security and enterprise UI contract tests."""

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOnePurchaseSecurityUI(TransactionCase):

    def test_01_no_parallel_purchase_order_model(self):
        self.assertNotIn("fleetone.purchase.order", self.env.registry.models)
        self.assertIn("purchase.order", self.env.registry.models)
        self.assertIn("stock.picking", self.env.registry.models)
        self.assertIn("product.supplierinfo", self.env.registry.models)

    def test_02_required_extensions_are_registered(self):
        self.assertIn("fleetone_purchase_managed", self.env["purchase.order"]._fields)
        self.assertIn("fleetone_part_id", self.env["purchase.order.line"]._fields)
        self.assertIn("fleetone_receipt_finalized", self.env["stock.picking"]._fields)
        self.assertIn("fleetone_received_unit_cost", self.env["stock.move"]._fields)

    def test_03_purchase_security_privilege_and_roles_exist(self):
        for xmlid in (
            "res_groups_privilege_fleetone_purchase",
            "group_fleetone_purchase_viewer",
            "group_fleetone_purchase_user",
            "group_fleetone_purchase_auditor",
            "group_fleetone_purchase_manager",
        ):
            self.assertTrue(self.env.ref("fleetone_purchase.%s" % xmlid))

    def test_04_legacy_acl_external_id_is_preserved(self):
        acl = self.env.ref("fleetone_purchase.access_fleetone_purchase_fleetone_purchase")
        self.assertEqual(acl.model_id.model, "purchase.order")
        self.assertFalse(acl.perm_unlink)

    def test_05_purchase_company_rules_exist(self):
        for xmlid in (
            "rule_fleetone_purchase_order_company",
            "rule_fleetone_purchase_line_company",
            "rule_fleetone_purchase_picking_company",
            "rule_fleetone_purchase_move_company",
        ):
            self.assertTrue(self.env.ref("fleetone_purchase.%s" % xmlid))

    def test_06_purchase_order_search_view_exists(self):
        view = self.env.ref("fleetone_purchase.view_fleetone_purchase_order_search")
        self.assertEqual(view.model, "purchase.order")
        self.assertIn("fleetone_vendor_id", view.arch_db)
        self.assertIn("group_by", view.arch_db)

    def test_07_purchase_order_list_is_odoo19_list(self):
        view = self.env.ref("fleetone_purchase.view_fleetone_purchase_order_list")
        self.assertIn("<list", view.arch_db)
        self.assertNotIn("<tree", view.arch_db)

    def test_08_purchase_form_has_real_workflow_and_statusbar(self):
        view = self.env.ref("fleetone_purchase.view_fleetone_purchase_order_form")
        for token in (
            "widget=\"statusbar\"",
            "action_fleetone_check",
            "action_fleetone_issue_po",
            "action_fleetone_approve_issue",
            "action_open_close_remaining_wizard",
        ):
            self.assertIn(token, view.arch_db)

    def test_09_purchase_form_has_smart_and_body_actions(self):
        view = self.env.ref("fleetone_purchase.view_fleetone_purchase_order_form")
        for token in (
            "action_view_fleetone_receipts",
            "action_view_fleetone_inventory_transactions",
            "action_view_fleetone_vendor_history",
            "action_view_fleetone_vendor_returns",
            "action_view_invoice",
            "action_duplicate_as_fleetone_draft",
            "action_print_fleetone_purchase",
        ):
            self.assertIn(token, view.arch_db)

    def test_10_one2many_row_buttons_exist(self):
        view = self.env.ref("fleetone_purchase.view_fleetone_purchase_order_form")
        for token in (
            "action_open_fleetone_part",
            "action_open_fleetone_inventory_profile",
            "action_open_fleetone_vendor_price",
        ):
            self.assertIn(token, view.arch_db)

    def test_11_receipt_search_and_inherited_form_exist(self):
        self.assertTrue(self.env.ref("fleetone_purchase.view_fleetone_purchase_receipt_search"))
        view = self.env.ref("fleetone_purchase.view_stock_picking_form_fleetone_purchase")
        self.assertEqual(view.model, "stock.picking")
        self.assertIn("action_fleetone_receive_po", view.arch_db)

    def test_12_purchase_line_analysis_views_exist(self):
        for xmlid in (
            "view_fleetone_purchase_line_list",
            "view_fleetone_purchase_line_search",
            "view_fleetone_purchase_line_pivot",
            "view_fleetone_purchase_line_graph",
        ):
            self.assertTrue(self.env.ref("fleetone_purchase.%s" % xmlid))

    def test_13_automated_po_wizard_and_close_wizard_exist(self):
        self.assertIn("fleetone.purchase.low.stock.wizard", self.env.registry.models)
        self.assertIn("fleetone.purchase.close.remaining.wizard", self.env.registry.models)
        self.assertTrue(self.env.ref("fleetone_purchase.view_fleetone_purchase_low_stock_wizard_form"))
        self.assertTrue(self.env.ref("fleetone_purchase.view_fleetone_purchase_close_remaining_wizard_form"))

    def test_14_reports_exist(self):
        for xmlid in (
            "action_report_fleetone_purchase_order",
            "action_report_fleetone_purchase_receipt",
            "action_report_fleetone_low_stock_review",
        ):
            self.assertTrue(self.env.ref("fleetone_purchase.%s" % xmlid))

    def test_15_menus_reuse_inventory_navigation(self):
        action = self.env.ref("fleetone_purchase.action_fleetone_purchase_order")
        self.assertEqual(action.res_model, "purchase.order")
        self.assertIn("list", action.view_mode)

