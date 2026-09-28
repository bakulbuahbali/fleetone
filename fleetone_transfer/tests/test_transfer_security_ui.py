
# -*- coding: utf-8 -*-
from lxml import etree
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneInventoryTransferSecurityUI(TransactionCase):
    def test_01_acl_ids_exist(self):
        for xmlid in (
            "access_fleetone_transfer_fleetone_transfer",
            "access_fleetone_transfer_viewer",
            "access_fleetone_transfer_manager",
            "access_fleetone_transfer_auditor",
            "access_fleetone_transfer_line_user",
        ):
            self.assertTrue(self.env.ref(f"fleetone_transfer.{xmlid}"), xmlid)

    def test_02_company_rules_exist(self):
        self.assertTrue(self.env.ref("fleetone_transfer.rule_fleetone_inventory_transfer_company"))
        self.assertTrue(self.env.ref("fleetone_transfer.rule_fleetone_inventory_transfer_line_company"))

    def test_03_primary_search_view_exists(self):
        view = self.env.ref("fleetone_transfer.view_fleetone_inventory_transfer_search")
        self.assertEqual(view.type, "search")

    def test_04_primary_list_uses_odoo19_list(self):
        arch = etree.fromstring(
            self.env.ref("fleetone_transfer.view_fleetone_inventory_transfer_list").arch.encode()
        )
        self.assertEqual(arch.tag, "list")

    def test_05_form_has_statusbar_and_workflow_buttons(self):
        arch = self.env.ref("fleetone_transfer.view_fleetone_inventory_transfer_form").arch
        self.assertIn('widget="statusbar"', arch)
        for method in (
            "action_check_availability",
            "action_mark_ready",
            "action_post_transfer",
            "action_sync_stock_result",
            "action_cancel",
            "action_reset_to_draft",
        ):
            self.assertIn(method, arch)

    def test_06_form_has_enterprise_smart_buttons(self):
        arch = self.env.ref("fleetone_transfer.view_fleetone_inventory_transfer_form").arch
        for method in (
            "action_open_picking",
            "action_view_transactions",
            "action_view_source_inventory",
            "action_view_destination_inventory",
        ):
            self.assertIn(method, arch)

    def test_07_one2many_row_buttons_exist(self):
        arch = self.env.ref("fleetone_transfer.view_fleetone_inventory_transfer_form").arch
        for method in (
            "action_open_part",
            "action_open_source_inventory",
            "action_open_destination_inventory",
            "action_open_stock_move",
        ):
            self.assertIn(method, arch)

    def test_08_report_exists(self):
        self.assertTrue(self.env.ref("fleetone_transfer.action_report_fleetone_inventory_transfer"))

    def test_09_menu_reuses_inventory_operations(self):
        menu = self.env.ref("fleetone_transfer.menu_fleetone_inventory_transfer")
        self.assertEqual(menu.parent_id, self.env.ref("fleetone_inventory.menu_fleetone_inventory_operations"))

    def test_10_stock_picking_bridge_view_exists(self):
        view = self.env.ref("fleetone_transfer.view_stock_picking_form_fleetone_inventory_transfer")
        self.assertEqual(view.inherit_id, self.env.ref("stock.view_picking_form"))

