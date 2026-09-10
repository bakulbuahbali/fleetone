from odoo.tests.common import TransactionCase


class TestFleetOneDemoPhase25Contracts(TransactionCase):
    def test_reference_clock_mode(self):
        values = dict(self.env["fleetone.demo.dataset"]._fields["reference_clock_mode"].selection)
        self.assertIn("owner_clock_aligned", values)

    def test_foundation_anchor_type(self):
        self.assertIn("anchor_type", self.env["fleetone.demo.foundation.record"]._fields)

    def test_phase25_terminal_preview_value(self):
        values = dict(self.env["fleetone.demo.reset.preview.line"]._fields["planned_action"].selection)
        self.assertIn("already_reset", values)
        self.assertIn("owner_cancel_then_unlink", values)

    def test_exact_phase25_services(self):
        self.assertTrue(hasattr(self.env["fleetone.demo.foundation.service"], "bootstrap_for_quick"))
        self.assertTrue(hasattr(self.env["fleetone.demo.foundation.service"], "assert_dataset_binding"))
        self.assertTrue(hasattr(self.env["fleetone.demo.company.scope"], "activate_for_generation"))
        self.assertTrue(hasattr(self.env["fleetone.demo.reset.service"], "expected_confirmation"))
        self.assertTrue(hasattr(self.env["fleetone.demo.rebuild.service"], "rebuild_dataset"))
    def test_clock_value_can_rebind_environment(self):
        dataset = self.env["fleetone.demo.dataset"].create({
            "name": "Clock Rebind Contract Test",
            "profile": "quick",
            "reference_date": "2026-09-01",
            "deterministic_seed": 4101,
        })
        clock = self.env["fleetone.demo.clock"].for_dataset(dataset)
        rebound_env = dataset.with_context(_fleetone_demo_clock_rebind_test=True).env
        rebound = clock.with_env(rebound_env)
        self.assertEqual(rebound.reference_date, clock.reference_date)
        self.assertEqual(rebound.seed, clock.seed)
        self.assertTrue(rebound.dataset.env.context.get("_fleetone_demo_clock_rebind_test"))








