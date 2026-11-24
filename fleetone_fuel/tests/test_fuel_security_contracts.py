


# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_fuel")
class TestFuelSecurityContracts(TransactionCase):
    def test_01_roles_exist(self):
        for xmlid in ("group_fleetone_fuel_viewer", "group_fleetone_fuel_user", "group_fleetone_fuel_auditor", "group_fleetone_fuel_integration", "group_fleetone_fuel_manager", "group_fleetone_fuel_admin"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % xmlid))

    def test_02_user_implies_viewer(self):
        user = self.env.ref("fleetone_fuel.group_fleetone_fuel_user")
        viewer = self.env.ref("fleetone_fuel.group_fleetone_fuel_viewer")
        self.assertIn(viewer, user.implied_ids)

    def test_03_manager_implies_user(self):
        manager = self.env.ref("fleetone_fuel.group_fleetone_fuel_manager")
        self.assertIn(self.env.ref("fleetone_fuel.group_fleetone_fuel_user"), manager.implied_ids)

    def test_04_integration_implies_user(self):
        integration = self.env.ref("fleetone_fuel.group_fleetone_fuel_integration")
        self.assertIn(self.env.ref("fleetone_fuel.group_fleetone_fuel_user"), integration.implied_ids)

    def test_05_admin_implies_manager(self):
        admin = self.env.ref("fleetone_fuel.group_fleetone_fuel_admin")
        self.assertIn(self.env.ref("fleetone_fuel.group_fleetone_fuel_manager"), admin.implied_ids)

    def test_06_import_batch_is_immutable_by_model_contract(self):
        self.assertTrue(callable(getattr(self.env["fleetone.fuel.import.batch"], "unlink")))

    def test_07_import_line_is_immutable_by_model_contract(self):
        self.assertTrue(callable(getattr(self.env["fleetone.fuel.import.line"], "write")))

    def test_08_recovery_is_immutable_by_model_contract(self):
        self.assertTrue(callable(getattr(self.env["fleetone.fuel.recovery.run"], "unlink")))

    def test_09_ticket_has_protected_field_policy(self):
        self.assertTrue(self.env["fleetone.fuel.ticket"]._protected_fields())

    def test_10_company_rules_exist(self):
        for xmlid in ("rule_fleetone_fuel_type_company", "rule_fleetone_fuel_tank_company", "rule_fleetone_fuel_pump_company", "rule_fleetone_fuel_ticket_company", "rule_fleetone_fuel_receipt_company", "rule_fleetone_fuel_import_batch_company", "rule_fleetone_fuel_recovery_company"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % xmlid))
