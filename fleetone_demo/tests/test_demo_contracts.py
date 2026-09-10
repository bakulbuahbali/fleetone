from odoo.tests.common import TransactionCase


class TestFleetOneDemoContracts(TransactionCase):
    def test_control_models_exist(self):
        for model in (
            "fleetone.demo.dataset", "fleetone.demo.record",
            "fleetone.demo.generation.log", "fleetone.demo.validation.line",
            "fleetone.demo.foundation", "fleetone.demo.foundation.record",
        ):
            self.assertIn(model, self.env)

    def test_control_services_exist(self):
        for model in (
            "fleetone.demo.compatibility.service", "fleetone.demo.operation.runtime",
            "fleetone.demo.registry.service", "fleetone.demo.reset.adapter.registry",
            "fleetone.demo.reset.service", "fleetone.demo.rebuild.service",
            "fleetone.demo.validation.service", "fleetone.demo.quick.composite",
            "fleetone.demo.quick.transaction.generator",
            "fleetone.demo.company.scope",
        ):
            self.assertIn(model, self.env)

    def test_official_stack_is_installed(self):
        official = self.env["fleetone.demo.compatibility.service"].OFFICIAL_40
        installed = self.env["ir.module.module"].search([
            ("name", "in", official), ("state", "=", "installed")
        ]).mapped("name")
        self.assertEqual(set(installed), set(official))


    def test_dedicated_fleetone_demo_root_menu(self):
        menu = self.env.ref("fleetone_demo.menu_fleetone_demo")
        self.assertFalse(menu.parent_id)
        self.assertEqual(menu.name, "FleetOne Demo")
        self.assertEqual(menu.action, self.env.ref("fleetone_demo.action_demo_datasets"))
        self.assertIn(self.env.ref("base.group_system"), menu.group_ids)
        self.assertIn(self.env.ref("fleetone_demo.group_demo_viewer"), menu.group_ids)

    def test_demo_safety_is_inside_canonical_fleetone_settings(self):
        view = self.env.ref("fleetone_demo.res_config_settings_view_fleetone_demo")
        self.assertEqual(
            view.inherit_id,
            self.env.ref("fleetone_base.res_config_settings_view_form_fleetone"),
        )
        arch = view.arch_db or ""
        self.assertIn("//app[@name='fleetone']", arch)
        self.assertNotIn('name="fleetone_demo"', arch)
        self.assertIn("fleetone_demo_allow_generation", arch)
        self.assertIn("fleetone_demo_allow_destructive_actions", arch)
    def test_demo_safety_backend_readback_fields_exist(self):
        Dataset = self.env["fleetone.demo.dataset"]
        for field_name in (
            "demo_generation_enabled",
            "demo_destructive_enabled",
            "demo_safety_summary",
        ):
            self.assertIn(field_name, Dataset._fields)

    def test_source_preflight_recovers_empty_failed_controller(self):
        dataset = self.env["fleetone.demo.dataset"].create({
            "name": "Preflight Recovery Contract Test",
            "profile": "quick",
        })
        dataset.with_context(_fleetone_demo_operation_internal=True).write({"state": "failed"})
        self.env["fleetone.demo.compatibility.service"].run_preflight(dataset)
        self.assertEqual(dataset.compatibility_status, "compatible")
        self.assertEqual(dataset.state, "draft")





