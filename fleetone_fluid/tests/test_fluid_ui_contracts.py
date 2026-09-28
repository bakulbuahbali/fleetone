
# -*- coding: utf-8 -*-
from odoo.tests import tagged

from .common import FluidCommonCase


@tagged("post_install", "-at_install")
class TestFluidUIContracts(FluidCommonCase):
    def test_01_ticket_list_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_ticket_list"))

    def test_02_ticket_search_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_ticket_search"))

    def test_03_ticket_form_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_ticket_form"))

    def test_04_type_list_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_type_list"))

    def test_05_type_search_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_type_search"))

    def test_06_type_form_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_type_form"))

    def test_07_recovery_list_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_recovery_run_list"))

    def test_08_recovery_search_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_recovery_run_search"))

    def test_09_recovery_form_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.view_fleetone_fluid_recovery_run_form"))

    def test_10_post_wizard_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.action_fleetone_fluid_post_wizard"))

    def test_11_recover_wizard_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.action_fleetone_fluid_recover_wizard"))

    def test_12_report_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.action_report_fleetone_fluid_ticket"))

    def test_13_vehicle_inherited_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.fleet_vehicle_view_form_inherit_fleetone_fluid"))

    def test_14_component_inherited_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.component_registry_view_form_inherit_fleetone_fluid"))

    def test_15_settings_inherited_view_exists(self):
        self.assertTrue(self.env.ref("fleetone_fluid.res_config_settings_view_form_fleetone_fluid"))

