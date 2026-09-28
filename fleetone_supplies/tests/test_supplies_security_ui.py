
# -*- coding: utf-8 -*-
from lxml import etree

from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneSuppliesSecurityUI(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.company.id)], limit=1
        )
        cls.source = cls.warehouse.lot_stock_id
        cls.source.write({"fleetone_inventory_enabled": True})
        cls.consumption = cls.env["stock.location"].create({
            "name": "Supplies Security Consumption",
            "usage": "inventory",
            "company_id": cls.company.id,
        })
        cls.recipient = cls.env["fleetone.driver"].create({
            "name": "Supplies Security Recipient",
            "company_id": cls.company.id,
            "is_driver": False,
        })
        cls.recipient.action_activate()
        product = cls.env["product.product"].create({
            "name": "Supplies Security Part",
            "default_code": "F17-SEC-PART",
            "is_storable": True,
            "company_id": cls.company.id,
        })
        cls.part = cls.env["fleetone.part"].create({
            "company_id": cls.company.id,
            "product_id": product.id,
        })
        cls.part.action_activate()
        cls.env["stock.quant"]._update_available_quantity(product, cls.source, 10.0)

        def make_user(login, group_xmlid):
            return cls.env["res.users"].sudo().create({
                "name": login.replace("_", " ").title(),
                "login": login,
                "company_id": cls.company.id,
                "company_ids": [Command.set([cls.company.id])],
                "group_ids": [Command.set([cls.env.ref(group_xmlid).id])],
            })

        cls.no_role = make_user("supplies_no_role_test", "base.group_user")
        cls.inventory_only = make_user(
            "supplies_inventory_only_test",
            "fleetone_inventory.group_fleetone_inventory_user",
        )
        cls.viewer = make_user(
            "supplies_viewer_test",
            "fleetone_supplies.group_fleetone_supplies_viewer",
        )
        cls.user = make_user(
            "supplies_user_test",
            "fleetone_supplies.group_fleetone_supplies_user",
        )
        cls.manager = make_user(
            "supplies_manager_test",
            "fleetone_supplies.group_fleetone_supplies_manager",
        )

        cls.existing_issue = cls.env["fleetone.supplies.tx"].create({
            "company_id": cls.company.id,
            "source_location_id": cls.source.id,
            "consumption_location_id": cls.consumption.id,
            "recipient_id": cls.recipient.id,
        })
        cls.env["fleetone.supplies.tx.line"].create({
            "transaction_id": cls.existing_issue.id,
            "part_id": cls.part.id,
            "quantity": 1.0,
        })

    def _issue_values(self):
        return {
            "company_id": self.company.id,
            "source_location_id": self.source.id,
            "consumption_location_id": self.consumption.id,
            "recipient_id": self.recipient.id,
        }

    def test_01_acl_ids_and_dedicated_groups_exist(self):
        for xmlid in (
            "access_fleetone_supplies_fleetone_supplies",
            "access_fleetone_supplies_tx_viewer",
            "access_fleetone_supplies_tx_manager",
            "access_fleetone_supplies_tx_auditor",
            "access_fleetone_supplies_line_user",
            "group_fleetone_supplies_viewer",
            "group_fleetone_supplies_user",
            "group_fleetone_supplies_auditor",
            "group_fleetone_supplies_manager",
        ):
            self.assertTrue(self.env.ref(f"fleetone_supplies.{xmlid}"), xmlid)

    def test_02_company_rules_and_supporting_read_rules_exist(self):
        for xmlid in (
            "rule_fleetone_supplies_tx_company",
            "rule_fleetone_supplies_tx_line_company",
            "rule_fleetone_driver_supplies_company",
            "rule_fleet_vehicle_supplies_company",
        ):
            self.assertTrue(self.env.ref(f"fleetone_supplies.{xmlid}"), xmlid)

    def test_03_no_role_and_inventory_only_cannot_create_supplies_issue(self):
        for user in (self.no_role, self.inventory_only):
            with self.assertRaises(AccessError):
                self.env["fleetone.supplies.tx"].with_user(user).create(self._issue_values())

    def test_04_viewer_is_read_only(self):
        issue = self.existing_issue.with_user(self.viewer)
        self.assertEqual(issue.read(["name"])[0]["name"], self.existing_issue.name)
        with self.assertRaises(AccessError):
            issue.write({"purpose": "forbidden"})
        with self.assertRaises(AccessError):
            self.env["fleetone.supplies.tx"].with_user(self.viewer).create(self._issue_values())

    def test_05_supplies_user_can_create_but_cannot_bypass_state(self):
        issue = self.env["fleetone.supplies.tx"].with_user(self.user).create(self._issue_values())
        self.env["fleetone.supplies.tx.line"].with_user(self.user).create({
            "transaction_id": issue.id,
            "part_id": self.part.id,
            "quantity": 1.0,
        })
        issue.action_mark_ready()
        self.assertEqual(issue.state, "ready")
        with self.assertRaises(AccessError):
            issue.write({"state": "posted"})

    def test_06_manager_can_cancel_before_physical_posting(self):
        issue = self.env["fleetone.supplies.tx"].with_user(self.manager).create(self._issue_values())
        self.env["fleetone.supplies.tx.line"].with_user(self.manager).create({
            "transaction_id": issue.id,
            "part_id": self.part.id,
            "quantity": 1.0,
        })
        issue.action_mark_ready()
        issue.action_cancel()
        self.assertEqual(issue.state, "cancelled")

    def test_07_primary_search_and_odoo19_list_exist(self):
        search = self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_search")
        self.assertEqual(search.type, "search")
        arch = etree.fromstring(
            self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_list").arch.encode()
        )
        self.assertEqual(arch.tag, "list")

    def test_08_form_has_statusbar_and_real_workflow_buttons(self):
        arch = self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_form").arch
        self.assertIn('widget="statusbar"', arch)
        for method in (
            "action_check_availability",
            "action_mark_ready",
            "action_post_issue",
            "action_sync_stock_result",
            "action_cancel",
            "action_reset_to_draft",
        ):
            self.assertIn(method, arch)
        self.assertIn("fleetone_supplies.group_fleetone_supplies_user", arch)
        self.assertIn("fleetone_supplies.group_fleetone_supplies_manager", arch)

    def test_09_form_has_enterprise_smart_and_body_buttons(self):
        arch = self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_form").arch
        for method in (
            "action_open_picking",
            "action_view_transactions",
            "action_view_source_inventory",
            "action_open_recipient",
            "action_open_vehicle",
            "action_duplicate_as_draft",
        ):
            self.assertIn(method, arch)
        self.assertIn("Print Issue Note", arch)

    def test_10_one2many_row_buttons_exist(self):
        arch = self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_form").arch
        for method in (
            "action_open_part",
            "action_open_source_inventory",
            "action_open_stock_move",
        ):
            self.assertIn(method, arch)

    def test_11_analysis_has_list_search_pivot_graph_and_tags(self):
        action = self.env.ref("fleetone_supplies.action_fleetone_supplies_tx_lines")
        self.assertEqual(action.view_mode, "list,pivot,graph")
        self.assertEqual(
            self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_line_search").type,
            "search",
        )
        self.assertEqual(
            etree.fromstring(
                self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_line_pivot").arch.encode()
            ).tag,
            "pivot",
        )
        self.assertEqual(
            etree.fromstring(
                self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_line_graph").arch.encode()
            ).tag,
            "graph",
        )
        self.assertIn(
            "analytic_tag_ids",
            self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_line_list").arch,
        )

    def test_12_report_and_stock_bridge_view_exist(self):
        self.assertTrue(self.env.ref("fleetone_supplies.action_report_fleetone_supplies_issue"))
        view = self.env.ref("fleetone_supplies.view_stock_picking_form_fleetone_supplies")
        self.assertEqual(view.inherit_id, self.env.ref("stock.view_picking_form"))

    def test_13_menus_reuse_inventory_roots_with_supplies_roles(self):
        operations = self.env.ref("fleetone_supplies.menu_fleetone_supplies_tx")
        analysis = self.env.ref("fleetone_supplies.menu_fleetone_supplies_tx_lines")
        self.assertEqual(
            operations.parent_id,
            self.env.ref("fleetone_inventory.menu_fleetone_inventory_operations"),
        )
        self.assertEqual(
            analysis.parent_id,
            self.env.ref("fleetone_inventory.menu_fleetone_inventory_analysis"),
        )

    def test_14_header_has_kanban_and_master_navigation_views(self):
        action = self.env.ref("fleetone_supplies.action_fleetone_supplies_tx")
        self.assertEqual(action.view_mode, "list,kanban,form")
        kanban = etree.fromstring(
            self.env.ref("fleetone_supplies.view_fleetone_supplies_tx_kanban").arch.encode()
        )
        self.assertEqual(kanban.tag, "kanban")
        for xmlid in (
            "view_fleetone_driver_form_inherit_supplies",
            "view_fleetone_part_form_inherit_supplies",
            "view_fleet_vehicle_form_inherit_supplies",
        ):
            self.assertTrue(self.env.ref(f"fleetone_supplies.{xmlid}"), xmlid)


