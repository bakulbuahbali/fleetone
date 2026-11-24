


# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "fleetone_fuel")
class TestFuelUIContracts(TransactionCase):
    def test_01_fuel_type_views(self):
        for x in ("view_fleetone_fuel_type_list", "view_fleetone_fuel_type_form", "view_fleetone_fuel_type_search"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_02_tank_views(self):
        for x in ("view_fleetone_fuel_tank_list", "view_fleetone_fuel_tank_form", "view_fleetone_fuel_tank_search"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_03_pump_views(self):
        for x in ("view_fleetone_fuel_pump_list", "view_fleetone_fuel_pump_form", "view_fleetone_fuel_pump_search"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_04_ticket_views(self):
        for x in ("view_fleetone_fuel_ticket_list", "view_fleetone_fuel_ticket_form", "view_fleetone_fuel_ticket_search", "view_fleetone_fuel_ticket_pivot", "view_fleetone_fuel_ticket_graph"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_05_receipt_views(self):
        for x in ("view_fleetone_fuel_tank_receipt_list", "view_fleetone_fuel_tank_receipt_form", "view_fleetone_fuel_tank_receipt_search"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_06_import_views(self):
        for x in ("view_fleetone_fuel_import_batch_list", "view_fleetone_fuel_import_batch_form", "view_fleetone_fuel_import_batch_search"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_07_recovery_views(self):
        for x in ("view_fleetone_fuel_recovery_run_list", "view_fleetone_fuel_recovery_run_form", "view_fleetone_fuel_recovery_run_search"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_08_wizard_actions(self):
        for x in ("action_fleetone_fuel_post_wizard", "action_fleetone_fuel_recalculate_wizard", "action_fleetone_fuel_import_pump_wizard", "action_fleetone_fuel_update_tank_wizard", "action_fleetone_fuel_recover_wizard"):
            self.assertTrue(self.env.ref("fleetone_fuel.%s" % x))
    def test_09_report_action(self):
        self.assertTrue(self.env.ref("fleetone_fuel.action_report_fleetone_fuel_ticket"))
    def test_10_root_menu(self):
        self.assertTrue(self.env.ref("fleetone_fuel.menu_fleetone_fuel_root"))
