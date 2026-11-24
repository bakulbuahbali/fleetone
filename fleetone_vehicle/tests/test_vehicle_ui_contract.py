



# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase


class TestFleetOneVehicleUIContract(TransactionCase):
    def test_15_condition_has_list_form_search_views(self):
        View = self.env["ir.ui.view"]
        self.assertTrue(View.search([("model", "=", "fleetone.vehicle.condition"), ("type", "=", "list")], limit=1))
        self.assertTrue(View.search([("model", "=", "fleetone.vehicle.condition"), ("type", "=", "form")], limit=1))
        self.assertTrue(View.search([("model", "=", "fleetone.vehicle.condition"), ("type", "=", "search")], limit=1))

    def test_16_picture_has_list_form_search_views(self):
        View = self.env["ir.ui.view"]
        for view_type in ("list", "form", "search"):
            self.assertTrue(View.search([("model", "=", "fleetone.vehicle.picture"), ("type", "=", view_type)], limit=1))

    def test_17_change_unit_id_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_vehicle.action_fleetone_vehicle_change_unit_id").exists())

    def test_18_vehicle_action_exists(self):
        action = self.env.ref("fleetone_vehicle.action_fleetone_vehicle_units")
        self.assertEqual(action.res_model, "fleet.vehicle")


    def test_22_partner_reverse_navigation_view_exists(self):
        view = self.env.ref("fleetone_vehicle.res_partner_view_form_inherit_fleetone_vehicle")
        self.assertEqual(view.model, "res.partner")





