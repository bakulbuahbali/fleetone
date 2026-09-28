# -*- coding: utf-8 -*-
from odoo import fields
from odoo.exceptions import ValidationError

from .common import InsuranceCase


class TestInsuranceIntegration(InsuranceCase):
    def test_01_tracker_bridge_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_insurance_bridge_payload"))

    def test_02_vehicle_policy_navigation_exists(self):
        self.assertTrue(hasattr(self.vehicle, "action_open_fleetone_insurance_policies"))

    def test_03_document_has_insurance_links(self):
        model = self.env["fleetone.document"]
        self.assertIn("insurance_policy_id", model._fields)
        self.assertIn("insurance_claim_id", model._fields)

    def test_04_purchase_has_insurance_links(self):
        model = self.env["purchase.order"]
        self.assertIn("fleetone_insurance_policy_id", model._fields)
        self.assertIn("fleetone_insurance_claim_id", model._fields)

    def test_05_repair_has_claim_navigation(self):
        self.assertIn("insurance_claim_count", self.env["fleetone.repair.order"]._fields)

    def test_06_contract_has_insurance_counts(self):
        self.assertIn("insurance_policy_count", self.env["fleetone.contract"]._fields)
        self.assertIn("insurance_claim_count", self.env["fleetone.contract"]._fields)

    def test_07_partner_role_fields_exist(self):
        for name in ("fleetone_is_insurer", "fleetone_is_insurance_broker", "fleetone_insurance_rating", "fleetone_claim_sla_days"):
            self.assertIn(name, self.env["res.partner"]._fields)

    def test_08_policy_vehicle_primary_action(self):
        row = self.policy.vehicle_ids[:1]
        row.write({"is_primary": False}); row.action_make_primary(); self.assertTrue(row.is_primary)

    def test_09_coverage_dates_inside_policy(self):
        today = fields.Date.context_today(self.policy)
        with self.assertRaises(ValidationError):
            self.env["fleetone.insurance.policy.coverage"].create({"policy_id": self.policy.id, "coverage_id": self.coverage.id, "effective_date": today, "expiry_date": today.replace(year=today.year-1)})

    def test_10_search_views_expected_models_exist(self):
        expected = {
            "fleetone.insurance.policy", "fleetone.insurance.coverage", "fleetone.insurance.policy.coverage",
            "fleetone.insurance.policy.vehicle", "fleetone.insurance.premium", "fleetone.insurance.endorsement",
            "fleetone.insurance.claim", "fleetone.insurance.claim.cost", "fleetone.insurance.claim.event",
        }
        for model in expected:
            self.assertIn(model, self.env)

