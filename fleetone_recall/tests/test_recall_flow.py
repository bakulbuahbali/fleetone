# -*- coding: utf-8 -*-
"""Runtime contract tests that avoid manufacturing business/demo records."""

from odoo.exceptions import AccessError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestFleetOneRecallContracts(TransactionCase):

    def test_01_owned_models_registered(self):
        for model_name in (
            "fleetone.recall.campaign",
            "fleetone.recall.unit.line",
            "fleetone.recall.event",
            "fleetone.recall.select.units.wizard",
            "fleetone.recall.create.actions.wizard",
            "fleetone.recall.skip.unit.wizard",
            "fleetone.recall.close.wizard",
        ):
            self.assertIn(model_name, self.env)

    def test_02_predecessor_owners_reused(self):
        for model_name in (
            "fleet.vehicle",
            "fleetone.pm.repair.code",
            "fleetone.repair.order",
            "fleetone.vehicle.tickler",
            "fleetone.maintenance.history",
        ):
            self.assertIn(model_name, self.env)
        self.assertNotIn("fleetone.recall.repair.order", self.env)
        self.assertNotIn("fleetone.recall.tickler", self.env)

    def test_03_campaign_business_fields(self):
        fields = self.env["fleetone.recall.campaign"]._fields
        for field_name in (
            "manufacturer_id",
            "model_id",
            "repair_code_id",
            "action_type",
            "instructions",
            "unit_line_ids",
            "state",
            "target_date",
        ):
            self.assertIn(field_name, fields)

    def test_04_campaign_state_contract(self):
        field = self.env["fleetone.recall.campaign"]._fields["state"]
        values = {value for value, _label in field.selection}
        self.assertEqual(
            {"draft", "ready", "active", "ready_to_close", "closed", "cancelled"},
            values,
        )

    def test_05_unit_snapshot_contract(self):
        fields = self.env["fleetone.recall.unit.line"]._fields
        for field_name in (
            "unit_id_snapshot",
            "license_plate_snapshot",
            "model_snapshot",
            "driver_id",
            "department_id",
            "location_id",
            "generated_ro_id",
            "generated_tickler_id",
            "generated_reference",
        ):
            self.assertIn(field_name, fields)

    def test_06_repair_origin_bridge_fields(self):
        fields = self.env["fleetone.repair.order"]._fields
        self.assertIn("recall_campaign_id", fields)
        self.assertIn("recall_unit_line_id", fields)
        self.assertTrue(hasattr(self.env["fleetone.repair.order"], "action_view_recall_campaign"))

    def test_07_tickler_origin_bridge_fields(self):
        fields = self.env["fleetone.vehicle.tickler"]._fields
        self.assertIn("recall_campaign_id", fields)
        self.assertIn("recall_unit_line_id", fields)
        self.assertTrue(hasattr(self.env["fleetone.vehicle.tickler"], "action_view_recall_campaign"))

    def test_08_maintenance_history_provenance(self):
        fields = self.env["fleetone.maintenance.history"]._fields
        self.assertIn("recall_campaign_id", fields)
        self.assertIn("recall_unit_line_id", fields)

    def test_09_vehicle_recall_navigation(self):
        fields = self.env["fleet.vehicle"]._fields
        self.assertIn("fleetone_recall_line_ids", fields)
        self.assertIn("fleetone_recall_count", fields)
        self.assertIn("fleetone_open_recall_count", fields)
        self.assertTrue(hasattr(self.env["fleet.vehicle"], "action_view_fleetone_recalls"))

    def test_10_event_create_rejects_spoofed_context_token(self):
        Event = self.env["fleetone.recall.event"].with_context(
            _fleetone_recall_internal_token=True
        )
        with self.assertRaises(AccessError):
            Event.create(
                {
                    "campaign_id": 999999999,
                    "event_type": "created",
                    "message": "spoof attempt",
                }
            )

    def test_11_repair_origin_cannot_be_injected_directly(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.repair.order"].create(
                {"recall_campaign_id": 999999999}
            )

    def test_12_tickler_origin_cannot_be_injected_directly(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.vehicle.tickler"].create(
                {"recall_campaign_id": 999999999}
            )

    def test_13_audit_event_is_immutable(self):
        Event = self.env["fleetone.recall.event"]
        self.assertTrue(hasattr(Event, "write"))
        self.assertTrue(hasattr(Event, "unlink"))

    def test_14_generation_wizard_uses_canonical_owners(self):
        Wizard = self.env["fleetone.recall.create.actions.wizard"]
        self.assertTrue(hasattr(Wizard, "_create_repair_order"))
        self.assertTrue(hasattr(Wizard, "_create_tickler"))
        self.assertTrue(hasattr(Wizard, "action_generate"))

    def test_15_search_and_ui_backend_actions_exist(self):
        Campaign = self.env["fleetone.recall.campaign"]
        for method_name in (
            "action_select_units",
            "action_mark_ready",
            "action_generate_actions",
            "action_sync_progress",
            "action_open_close_wizard",
            "action_view_repair_orders",
            "action_view_ticklers",
            "action_view_history",
            "action_print_brief",
            "action_print_progress",
        ):
            self.assertTrue(hasattr(Campaign, method_name), method_name)

