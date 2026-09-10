from odoo.tests.common import TransactionCase


class TestFleetOneDemoSecurity(TransactionCase):
    def test_odoo19_privilege_hierarchy(self):
        privilege = self.env.ref("fleetone_demo.res_groups_privilege_fleetone_demo")
        self.assertEqual(privilege._name, "res.groups.privilege")
        for xmlid in (
            "fleetone_demo.group_demo_viewer",
            "fleetone_demo.group_demo_manager",
            "fleetone_demo.group_demo_auditor",
        ):
            group = self.env.ref(xmlid)
            self.assertEqual(group.privilege_id, privilege)

    def test_safety_latches_default_false(self):
        params = self.env["ir.config_parameter"].sudo()
        self.assertNotEqual(str(params.get_param("fleetone_demo.allow_generation")).lower(), "true")
        self.assertNotEqual(str(params.get_param("fleetone_demo.allow_destructive_actions")).lower(), "true")

    def test_registry_model_name_is_not_user_dispatch(self):
        self.assertIn("model_name", self.env["fleetone.demo.record"]._fields)
        self.assertIn("model_key", self.env["fleetone.demo.record"]._fields)

    def test_demo_manager_has_no_predecessor_role_escalation(self):
        manager = self.env.ref("fleetone_demo.group_demo_manager")
        forbidden = {
            "fleetone_inventory.group_fleetone_inventory_manager",
            "fleetone_fuel.group_fleetone_fuel_manager",
            "fleetone_fluid.group_fleetone_fluid_manager",
            "fleetone_supplies.group_fleetone_supplies_manager",
            "fleetone_purchase.group_fleetone_purchase_manager",
            "fleetone_tire.group_fleetone_tire_manager",
            "fleetone_pm.group_fleetone_pm_manager",
            "fleetone_tickler.group_fleetone_tickler_manager",
            "fleetone_workshop.group_fleetone_workshop_manager",
            "fleetone_assignment.group_fleetone_assignment_manager",
            "fleetone_trip.group_fleetone_trip_manager",
            "fleetone_tool_inventory.group_tool_inventory_manager",
            "fleetone_tool.group_fleetone_tool_manager",
        }
        implied_xmlids = {
            xmlid for xmlid in forbidden
            if self.env.ref(xmlid) in manager.implied_ids
        }
        self.assertFalse(implied_xmlids)
    def test_settings_generation_latch_roundtrip_matches_runtime_readback(self):
        settings = self.env["res.config.settings"].create({
            "fleetone_demo_allow_generation": True,
            "fleetone_demo_allow_destructive_actions": False,
        })
        settings.set_values()
        self.assertTrue(self.env["fleetone.demo.safety"].generation_enabled())
        self.assertFalse(self.env["fleetone.demo.safety"].destructive_enabled())





