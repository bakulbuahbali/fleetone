

from odoo.tests.common import TransactionCase


class TestFleetOneDemoContracts(TransactionCase):
    def test_control_models_exist(self):
        for model in (
            "fleetone.demo.dataset", "fleetone.demo.record",
            "fleetone.demo.generation.log", "fleetone.demo.validation.line",
            "fleetone.demo.foundation", "fleetone.demo.foundation.record",
            "fleetone.demo.journey",
        ):
            self.assertIn(model, self.env)

    def test_control_services_exist(self):
        for model in (
            "fleetone.demo.compatibility.service", "fleetone.demo.operation.runtime",
            "fleetone.demo.registry.service", "fleetone.demo.reset.adapter.registry",
            "fleetone.demo.reset.service", "fleetone.demo.rebuild.service",
            "fleetone.demo.validation.service", "fleetone.demo.quick.composite",
            "fleetone.demo.quick.transaction.generator",
            "fleetone.demo.company.scope", "fleetone.demo.journey.engine",
        ):
            self.assertIn(model, self.env)

    def test_official_stack_is_installed(self):
        official = self.env["fleetone.demo.compatibility.service"].OFFICIAL_40
        installed = self.env["ir.module.module"].search([
            ("name", "in", official), ("state", "=", "installed")
        ]).mapped("name")
        self.assertEqual(set(installed), set(official))


    def test_dedicated_fleetone_demo_menu_is_inside_canonical_admin_domain(self):
        menu = self.env.ref("fleetone_demo.menu_fleetone_demo")
        self.assertEqual(
            menu.parent_id,
            self.env.ref("fleetone_base.menu_fleetone_domain_admin"),
        )
        self.assertEqual(menu.name, "FleetOne Demo")
        self.assertEqual(menu.action, self.env.ref("fleetone_demo.action_demo_datasets"))
        self.assertIn(self.env.ref("base.group_user"), menu.group_ids)
        self.assertIn(self.env.ref("base.group_system"), menu.group_ids)
        self.assertIn(self.env.ref("fleetone_demo.group_demo_viewer"), menu.group_ids)

    def test_n7_legacy_recovery_root_is_retired_when_present(self):
        reconciler = self.env["fleetone.demo.navigation.reconciler"]
        result = reconciler.reconcile()
        self.assertEqual(result["reconciliation"], "deterministic")
        legacy = self.env.ref("fleetone_demo.menu_fleet_demo_entry", raise_if_not_found=False)
        if legacy:
            self.assertFalse(legacy.active)
            self.assertFalse(legacy.parent_id)
            self.assertFalse(legacy.action)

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

    def test_source_preflight_does_not_own_failed_state(self):
        dataset = self.env["fleetone.demo.dataset"].create({
            "name": "Preflight Failed-State Preservation Contract Test",
            "profile": "quick",
        })
        dataset.with_context(_fleetone_demo_operation_internal=True).write({"state": "failed"})
        self.env["fleetone.demo.compatibility.service"].run_preflight(dataset)
        self.assertEqual(dataset.compatibility_status, "compatible")
        self.assertEqual(dataset.state, "failed")

    def test_source_preflight_does_not_own_ready_state(self):
        dataset = self.env["fleetone.demo.dataset"].create({
            "name": "Preflight Ready-State Preservation Contract Test",
            "profile": "quick",
        })
        dataset.with_context(
            _fleetone_demo_operation_internal=True,
            _fleetone_demo_validation_ready=True,
        ).write({"state": "ready"})
        self.env["fleetone.demo.compatibility.service"].run_preflight(dataset)
        self.assertEqual(dataset.compatibility_status, "compatible")
        self.assertEqual(dataset.state, "ready")
    def test_model_by_model_shared_engine_contract(self):
        dataset = self.env["fleetone.demo.dataset"].create({
            "name": "Model-by-Model Contract Test",
            "profile": "quick",
        })
        engine = self.env["fleetone.demo.journey.engine"]
        rows = engine.ensure_catalog(dataset)
        self.assertEqual(len(rows), 15)
        self.assertEqual(rows[0].journey_key, "source.compatibility")
        self.assertEqual(rows[-1].journey_key, "final.validation")
        self.assertEqual(sum(rows.filtered(lambda r: r.journey_key == "quick.master.supplement").mapped("expected_count")), 23)
        self.assertEqual(
            sum(rows.filtered(lambda r: r.journey_key.startswith("quick.") and r.journey_key not in ("quick.foundation", "quick.master.supplement")).mapped("expected_count")),
            31,
        )
        for method in (
            "reconcile", "execute_current", "execute_next", "generate_full",
            "execute_key", "_refresh_progress_chain",
            "_repair_stale_failed_controller_state",
        ):
            self.assertTrue(callable(getattr(engine, method)))

    def test_model_by_model_state_and_classification_contract(self):
        state_values = set(dict(self.env["fleetone.demo.journey"]._fields["state"].selection))
        self.assertEqual(state_values, {"waiting", "ready", "running", "pass", "partial", "blocked", "failed"})
        classification_values = set(dict(self.env["fleetone.demo.journey"]._fields["classification"].selection))
        self.assertTrue({"adopt", "reconcile", "rebuild", "block", "missing"} <= classification_values)

    def test_journey_menu_is_under_demo_control_center(self):
        journey_menu = self.env.ref("fleetone_demo.menu_fleetone_demo_journeys")
        self.assertEqual(journey_menu.parent_id, self.env.ref("fleetone_demo.menu_fleetone_demo"))
        self.assertEqual(journey_menu.action, self.env.ref("fleetone_demo.action_demo_journeys"))


