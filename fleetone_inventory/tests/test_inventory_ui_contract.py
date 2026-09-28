# -*- coding: utf-8 -*-
from lxml import etree
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneInventoryUIContract(TransactionCase):
    def test_01_all_primary_actions_exist(self):
        for xmlid in (
            "action_fleetone_part", "action_fleetone_inventory_bin",
            "action_fleetone_inventory_master", "action_fleetone_inventory_adjustment",
            "action_fleetone_inventory_quick_receive", "action_fleetone_inventory_return",
            "action_fleetone_inventory_transaction",
        ):
            self.assertTrue(self.env.ref(f"fleetone_inventory.{xmlid}"), xmlid)

    def test_02_all_primary_search_views_exist(self):
        for xmlid in (
            "view_fleetone_part_search", "view_fleetone_inventory_bin_search",
            "view_fleetone_inventory_master_search", "view_fleetone_inventory_adjustment_search",
            "view_fleetone_inventory_quick_receive_search", "view_fleetone_inventory_return_search",
            "view_fleetone_inventory_transaction_search",
        ):
            view = self.env.ref(f"fleetone_inventory.{xmlid}")
            self.assertEqual(view.type, "search")

    def test_03_primary_list_views_use_odoo19_list_root(self):
        for xmlid in (
            "view_fleetone_part_list", "view_fleetone_inventory_bin_list",
            "view_fleetone_inventory_master_list", "view_fleetone_inventory_adjustment_list",
            "view_fleetone_inventory_quick_receive_list", "view_fleetone_inventory_return_list",
            "view_fleetone_inventory_transaction_list",
        ):
            arch = etree.fromstring(self.env.ref(f"fleetone_inventory.{xmlid}").arch.encode())
            self.assertEqual(arch.tag, "list")

    def test_04_workflow_forms_expose_statusbar(self):
        for xmlid in (
            "view_fleetone_inventory_adjustment_form",
            "view_fleetone_inventory_quick_receive_form",
            "view_fleetone_inventory_return_form",
        ):
            arch = self.env.ref(f"fleetone_inventory.{xmlid}").arch
            self.assertIn('widget="statusbar"', arch)

    def test_05_part_form_has_lifecycle_buttons(self):
        arch = self.env.ref("fleetone_inventory.view_fleetone_part_form").arch
        for method in ("action_activate", "action_block", "action_mark_obsolete"):
            self.assertIn(method, arch)

    def test_06_inventory_master_has_low_stock_filter(self):
        arch = self.env.ref("fleetone_inventory.view_fleetone_inventory_master_search").arch
        self.assertIn("is_low_stock", arch)

    def test_07_one2many_row_buttons_exist(self):
        combined = " ".join(
            self.env.ref(f"fleetone_inventory.{xmlid}").arch
            for xmlid in (
                "view_fleetone_inventory_adjustment_form",
                "view_fleetone_inventory_quick_receive_form",
                "view_fleetone_inventory_return_form",
            )
        )
        self.assertIn("action_open_part", combined)
        self.assertIn("action_refresh_system_quantity", combined)

    def test_08_reports_exist(self):
        for xmlid in (
            "action_report_fleetone_inventory_low_stock",
            "action_report_fleetone_inventory_valuation",
            "action_report_fleetone_inventory_transaction",
        ):
            self.assertTrue(self.env.ref(f"fleetone_inventory.{xmlid}"))

    def test_09_root_menu_is_fleetone_root(self):
        menu = self.env.ref("fleetone_inventory.menu_fleetone_inventory_root")
        self.assertEqual(menu.parent_id, self.env.ref("fleetone_base.menu_fleetone_root"))

    def test_10_settings_extension_exists(self):
        view = self.env.ref("fleetone_inventory.res_config_settings_view_form_inventory")
        self.assertEqual(view.inherit_id, self.env.ref("fleetone_base.res_config_settings_view_form_fleetone"))

@tagged("post_install", "-at_install")
class TestFleetOneInventoryUIHardening(TransactionCase):
    def test_11_inventory_master_exposes_fleetwise_cost_and_alternate_supplier(self):
        arch = self.env.ref("fleetone_inventory.view_fleetone_inventory_master_form").arch
        self.assertIn("average_cost", arch)
        self.assertIn("cost_quantity_basis", arch)
        self.assertIn("alternate_vendor_id", arch)

    def test_12_adjustment_ui_supports_quantity_and_cost_modes(self):
        arch = self.env.ref("fleetone_inventory.view_fleetone_inventory_adjustment_form").arch
        for token in ("adjustment_type", "system_unit_cost", "new_unit_cost", "action_open_inventory_master"):
            self.assertIn(token, arch)

    def test_13_receipt_and_return_expose_commercial_and_cost_snapshots(self):
        combined = " ".join([
            self.env.ref("fleetone_inventory.view_fleetone_inventory_quick_receive_form").arch,
            self.env.ref("fleetone_inventory.view_fleetone_inventory_return_form").arch,
        ])
        for token in ("freight_amount", "tax_rate", "total_amount", "average_cost_before"):
            self.assertIn(token, combined)

    def test_14_transaction_ui_exposes_before_after_audit_values(self):
        arch = self.env.ref("fleetone_inventory.view_fleetone_inventory_transaction_form").arch
        for token in ("quantity_before", "quantity_after", "cost_before", "cost_after"):
            self.assertIn(token, arch)

