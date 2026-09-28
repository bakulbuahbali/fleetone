# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from .common import FleetOneInventoryCase


@tagged("post_install", "-at_install")
class TestFleetOneInventorySecurityHistory(FleetOneInventoryCase):
    def test_01_direct_history_create_denied(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.transaction"].create({
                "company_id": self.company.id,
                "transaction_type": "other",
                "part_id": self.part.id,
                "quantity": 1.0,
                "source_model": "x.test",
                "source_res_id": 1,
            })

    def test_02_wrong_owner_token_denied(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.transaction"].create_from_owner({
                "company_id": self.company.id,
                "transaction_type": "other",
                "part_id": self.part.id,
                "quantity": 1.0,
                "source_model": "x.test",
                "source_res_id": 1,
            }, object())

    def test_03_history_write_is_always_denied(self):
        self.assertEqual(self.env["fleetone.inventory.transaction"]._fields["name"].readonly, True)
        self.assertEqual(self.env["fleetone.inventory.transaction"]._fields["quantity"].readonly, True)

    def test_04_future_transaction_types_reserved_without_later_dependency(self):
        selection = dict(self.env["fleetone.inventory.transaction"]._fields["transaction_type"].selection)
        for key in ("transfer", "supplies", "purchase", "repair"):
            self.assertIn(key, selection)

    def test_05_inventory_user_implies_stock_user(self):
        group = self.env.ref("fleetone_inventory.group_fleetone_inventory_user")
        self.assertIn(self.env.ref("stock.group_stock_user"), group.implied_ids)

    def test_06_inventory_manager_implies_stock_manager(self):
        group = self.env.ref("fleetone_inventory.group_fleetone_inventory_manager")
        self.assertIn(self.env.ref("stock.group_stock_manager"), group.implied_ids)

    def test_07_inventory_auditor_does_not_imply_stock_manager(self):
        group = self.env.ref("fleetone_inventory.group_fleetone_inventory_auditor")
        self.assertNotIn(self.env.ref("stock.group_stock_manager"), group.implied_ids)

    def test_08_company_record_rules_exist(self):
        for xmlid in (
            "rule_fleetone_part_company", "rule_fleetone_inventory_master_company",
            "rule_fleetone_adjustment_company", "rule_fleetone_receive_company",
            "rule_fleetone_return_company", "rule_fleetone_transaction_company",
        ):
            self.assertTrue(self.env.ref(f"fleetone_inventory.{xmlid}"))

    def test_09_component_stock_move_vehicle_field_is_reused(self):
        move = self.env["stock.move"]
        self.assertIn("fleetone_vehicle_id", move._fields)
        self.assertIn("fleet_vehicle_id", move._fields)
        self.assertEqual(move._fields["fleet_vehicle_id"].related, ("fleetone_vehicle_id",))

    def test_10_canonical_unit_remains_fleet_vehicle(self):
        self.assertTrue(self.env.registry.get("fleet.vehicle"))
        self.assertFalse(self.env.registry.get("fleetone.vehicle.master"))

@tagged("post_install", "-at_install")
class TestFleetOneInventorySecurityHardening(FleetOneInventoryCase):
    def _access_row(self, xmlid):
        return self.env.ref(f"fleetone_inventory.{xmlid}")

    def test_11_controlled_inventory_master_acl_exists_for_operator_workflow(self):
        access = self._access_row("access_master_user")
        self.assertTrue(access.perm_read)
        self.assertTrue(access.perm_create)
        self.assertTrue(access.perm_write)
        self.assertFalse(access.perm_unlink)

    def test_12_controlled_transaction_acl_exists_but_history_create_stays_guarded(self):
        access = self._access_row("access_transaction_user")
        self.assertTrue(access.perm_create)
        self.assertFalse(access.perm_write)
        self.assertFalse(access.perm_unlink)
        with self.assertRaises(AccessError):
            self.env["fleetone.inventory.transaction"].create({
                "company_id": self.company.id,
                "transaction_type": "other",
                "part_id": self.part.id,
                "quantity": 0.0,
                "source_model": "security.test",
                "source_res_id": 12,
            })

    def test_13_posted_history_contains_before_after_cost_contract(self):
        model = self.env["fleetone.inventory.transaction"]
        for field_name in ("quantity_before", "quantity_after", "cost_before", "cost_after"):
            self.assertIn(field_name, model._fields)
            self.assertTrue(model._fields[field_name].readonly)

    def test_14_stock_picking_owner_links_are_readonly_fields(self):
        picking = self.env["stock.picking"]
        self.assertTrue(picking._fields["fleetone_quick_receive_id"].readonly)
        self.assertTrue(picking._fields["fleetone_return_id"].readonly)

    def test_15_no_later_owner_model_is_required_for_inventory_core(self):
        for later_model in (
            "fleetone.inventory.transfer",
            "fleetone.supplies.issue",
            "fleetone.purchase.order",
        ):
            self.assertFalse(self.env.registry.get(later_model))

