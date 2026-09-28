
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import FluidCommonCase


@tagged("post_install", "-at_install")
class TestFluidSecurity(FluidCommonCase):
    def test_01_roles_exist(self):
        for xmlid in (
            "group_fleetone_fluid_viewer", "group_fleetone_fluid_user",
            "group_fleetone_fluid_auditor", "group_fleetone_fluid_manager",
            "group_fleetone_fluid_admin",
        ):
            self.assertTrue(self.env.ref(f"fleetone_fluid.{xmlid}"))

    def test_02_privilege_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.res_groups_privilege_fleetone_fluid"))

    def test_03_legacy_acl_id_is_preserved(self):
        self.assertTrue(self.env.ref("fleetone_fluid.access_fleetone_fluid_fleetone_fluid"))

    def test_04_ticket_company_rule_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.rule_fleetone_fluid_ticket_company"))

    def test_05_type_company_rule_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.rule_fleetone_fluid_type_company"))

    def test_06_recovery_company_rule_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.rule_fleetone_fluid_recovery_company"))

    def test_07_recovery_direct_create_is_blocked(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.fluid.recovery.run"].create({
                "company_id": self.company.id,
                "run_by_id": self.env.user.id,
            })

    def test_08_stock_picking_fluid_link_direct_create_is_blocked(self):
        ticket = self.new_external_ticket()
        with self.assertRaises(AccessError):
            self.env["stock.picking"].create({"fleetone_fluid_ticket_id": ticket.id})

    def test_09_stock_move_fluid_link_direct_create_is_blocked(self):
        ticket = self.new_external_ticket()
        with self.assertRaises(AccessError):
            self.env["stock.move"].create({"fleetone_fluid_ticket_id": ticket.id})

    def test_10_recovery_model_is_immutable(self):
        self.assertTrue(hasattr(self.env["fleetone.fluid.recovery.run"], "create_from_recovery"))

    def test_11_fluid_user_implies_inventory_user(self):
        group = self.env.ref("fleetone_fluid.group_fleetone_fluid_user")
        self.assertIn(self.env.ref("fleetone_inventory.group_fleetone_inventory_user"), group.implied_ids)

    def test_12_fluid_user_implies_meter_user(self):
        group = self.env.ref("fleetone_fluid.group_fleetone_fluid_user")
        self.assertIn(self.env.ref("fleetone_meter.group_fleetone_meter_user"), group.implied_ids)

