# -*- coding: utf-8 -*-

from .common import ComponentCase


class TestFleetOneComponentUIContract(ComponentCase):
    def test_24_all_browsed_component_models_have_form_list_search(self):
        View = self.env["ir.ui.view"]
        for model_name in (
            "fleetone.component.category", "fleetone.component.brand", "fleetone.component.model",
            "fleetone.component.template", "fleetone.component.registry", "fleetone.component.event",
            "fleetone.component.warranty", "fleetone.component.meter", "fleetone.component.attachment",
        ):
            for view_type in ("form", "list", "search"):
                self.assertTrue(View.search([("model", "=", model_name), ("type", "=", view_type)], limit=1), f"{model_name} missing {view_type}")

    def test_25_registry_has_real_lifecycle_action(self):
        registry = self._registry("UI-025")
        self.assertTrue(hasattr(registry, "action_open_install_wizard"))
        self.assertTrue(hasattr(registry, "action_open_replace_wizard"))

    def test_26_vehicle_component_view_inherits_finished_vehicle(self):
        view = self.env.ref("fleetone_component.fleetone_component_fleet_vehicle_view_form_inherit")
        self.assertEqual(view.model, "fleet.vehicle")
        self.assertEqual(view.inherit_id, self.env.ref("fleetone_vehicle.fleet_vehicle_view_form_inherit_fleetone_vehicle"))

    def test_27_component_settings_view_exists(self):
        view = self.env.ref("fleetone_component.res_config_settings_view_form_fleetone_component")
        self.assertEqual(view.model, "res.config.settings")

    def test_28_analysis_actions_are_preserved(self):
        for xmlid in (
            "fleetone_component.fleetone_component_event_analysis_action",
            "fleetone_component.fleetone_component_registry_analysis_action",
            "fleetone_component.fleetone_component_meter_analysis_action",
            "fleetone_component.fleetone_component_attachment_analysis_action",
        ):
            self.assertTrue(self.env.ref(xmlid).exists())




