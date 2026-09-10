# -*- coding: utf-8 -*-
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestMaintenanceRecallContracts(TransactionCase):

    def test_01_owned_models_registered(self):
        self.assertIn("fleetone.maintenance.recall.checkpoint", self.env)
        self.assertIn("fleetone.maintenance.recall.review.wizard", self.env)

    def test_02_no_parallel_tutorial_owner(self):
        self.assertNotIn("fleetone_maintenance_recall.fleetone_maintenance_recall", self.env)

    def test_03_canonical_recall_owner_present(self):
        self.assertIn("fleetone.recall.campaign", self.env)
        self.assertIn("fleetone.recall.unit.line", self.env)

    def test_04_campaign_extension_fields(self):
        fields = self.env["fleetone.recall.campaign"]._fields
        for name in (
            "maintenance_priority",
            "maintenance_next_review_date",
            "maintenance_last_reviewed_at",
            "maintenance_attention_state",
            "maintenance_checkpoint_count",
            "maintenance_workshop_order_count",
            "maintenance_alert_count",
            "maintenance_ai_prediction_count",
            "maintenance_integration_event_count",
        ):
            self.assertIn(name, fields)

    def test_05_campaign_extension_methods(self):
        model = self.env["fleetone.recall.campaign"]
        for name in (
            "action_open_maintenance_review_wizard",
            "action_view_maintenance_checkpoints",
            "action_view_maintenance_workshop_orders",
            "action_view_maintenance_alerts",
            "action_view_maintenance_ai_predictions",
            "action_view_maintenance_integration_events",
        ):
            self.assertTrue(hasattr(model, name))

    def test_06_checkpoint_has_company_scope(self):
        self.assertIn("company_id", self.env["fleetone.maintenance.recall.checkpoint"]._fields)

    def test_07_workshop_contract_present(self):
        self.assertIn("repair_order_id", self.env["fleetone.workshop.order"]._fields)

    def test_08_alert_provenance_contract_present(self):
        fields = self.env["fleetone.alert.event"]._fields
        self.assertIn("source_model", fields)
        self.assertIn("source_res_id", fields)

    def test_09_ai_prediction_contract_present(self):
        fields = self.env["fleetone.ai.prediction"]._fields
        self.assertIn("vehicle_id", fields)
        self.assertIn("risk_band", fields)

    def test_10_historical_acl_xmlid_preserved(self):
        self.assertTrue(self.env.ref("fleetone_maintenance_recall.access_fleetone_maintenance_recall_fleetone_maintenance_recall"))
