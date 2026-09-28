from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneNavigationContract(TransactionCase):
    def test_nine_home_menu_roots_and_legacy_wrapper(self):
        contract = self.env["fleetone.navigation.contract"]
        contract.reconcile()

        legacy_root = self.env.ref("fleetone_base.menu_fleetone_root")
        self.assertFalse(legacy_root.active)
        self.assertFalse(legacy_root.parent_id)

        keys = (
            "master", "maintenance", "fluid", "operations", "cost",
            "compliance", "tools", "analytics", "admin",
        )
        for key in keys:
            menu = self.env.ref("fleetone_base.menu_fleetone_domain_%s" % key)
            self.assertFalse(menu.parent_id)
            self.assertTrue(menu.active)

        units = self.env.ref("fleetone_base.menu_fleetone_units")
        self.assertEqual(
            units.parent_id,
            self.env.ref("fleetone_base.menu_fleetone_domain_master"),
        )

        class_code = self.env.ref("fleetone_base.menu_fleetone_class_code")
        self.assertEqual(
            class_code.parent_id,
            self.env.ref("fleetone_base.menu_fleetone_domain_master"),
        )

        tools = self.env.ref("fleetone_base.menu_fleetone_tools")
        self.assertEqual(
            tools.parent_id,
            self.env.ref("fleetone_base.menu_fleetone_domain_tools"),
        )

        settings = self.env.ref("fleetone_base.menu_fleetone_settings")
        self.assertEqual(
            settings.parent_id,
            self.env.ref("fleetone_base.menu_fleetone_domain_admin"),
        )

        configuration = self.env.ref("fleetone_base.menu_fleetone_configuration")
        master_data = self.env.ref("fleetone_base.menu_fleetone_master_data")
        self.assertFalse(configuration.active)
        self.assertFalse(master_data.active)
        self.assertFalse(configuration.parent_id)
        self.assertFalse(master_data.parent_id)

    def test_reconciliation_is_idempotent(self):
        contract = self.env["fleetone.navigation.contract"]
        first = contract.reconcile()
        second = contract.reconcile()
        self.assertEqual(second["menus_reparented"], 0)
        self.assertEqual(second["legacy_containers_deactivated"], 0)
        self.assertEqual(first["home_menu_roots"], 9)
