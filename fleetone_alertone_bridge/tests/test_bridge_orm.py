"""Registry/database tests prepared for the user's Odoo 19 test database."""

from datetime import timedelta
from odoo import fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase, tagged
from ..models.common import internal_context
from ..services.policy import Decision


@tagged("post_install", "-at_install", "fleetone_alertone_bridge")
class TestFleetOneAlertOneBridge(TransactionCase):
    def setUp(self):
        super().setUp()
        self.env = self.env(su=True)
        self.Catalogue = self.env["fleetone.alertone.catalogue"]
        self.catalogue = self.Catalogue.search([("code", "=", "FO-RMD-118")], limit=1)
        self.user = self.env.user
        self.user.write(
            {"group_ids": [(4, self.env.ref("alertone.group_alertone_manager").id)]}
        )
        self.binding = self.env["fleetone.alertone.binding"].create(
            {
                "name": "Critical Inspection Findings",
                "catalogue_id": self.catalogue.id,
                "company_id": self.env.company.id,
                "assigned_user_id": self.user.id,
                "evaluator_id": self.user.id,
                "external_reminder_reviewed": True,
                "overlap_note": "Test database: legacy reminder scope reviewed.",
                "channel_ids": [(6, 0, self.env.ref("alertone.channel_in_app").ids)],
            }
        )
        self.unit = (
            self.env["fleet.vehicle"]
            .with_context(fleetone_vehicle_master_action=True)
            .create({"fleetone_unit_id": "AB-TEST", "company_id": self.env.company.id})
        )
        self.code = self.env["fleetone.pm.repair.code"].create(
            {
                "name": "Bridge Brake",
                "code": "AB-BRAKE",
                "company_id": self.env.company.id,
            }
        )
        self.source = self.env["fleetone.vehicle.tickler"].create(
            {
                "name": "Brake finding",
                "vehicle_id": self.unit.id,
                "company_id": self.env.company.id,
                "repair_code_id": self.code.id,
                "responsible_id": False,
            }
        )

    def activate(self):
        self.binding.action_validate()
        self.assertEqual(self.binding.state, "validated")
        self.binding.action_activate()

    def test_01_catalogue_has_approved_116_plus_9(self):
        self.assertEqual(self.Catalogue.search_count([]), 125)
        self.assertEqual(self.Catalogue.search_count([("source_gap", "=", True)]), 4)

    def test_02_catalogue_is_not_rpc_editable(self):
        with self.assertRaises(AccessError):
            self.catalogue.write({"spec_json": "{}"})

    def test_03_state_cannot_be_set_directly(self):
        with self.assertRaises(AccessError):
            self.binding.write({"state": "active"})

    def test_04_prepare_is_idempotent(self):
        wizard = self.env["fleetone.alertone.setup"].create(
            {"catalogue_ids": [(6, 0, self.catalogue.ids)]}
        )
        wizard.action_prepare()
        wizard.action_prepare()
        self.assertEqual(
            self.env["fleetone.alertone.binding"].search_count(
                [
                    ("catalogue_id", "=", self.catalogue.id),
                    ("company_id", "=", self.env.company.id),
                ]
            ),
            1,
        )

    def test_05_validate_before_activate(self):
        with self.assertRaises(ValidationError):
            self.binding.action_activate()

    def test_06_rule_is_bridge_condition_not_native_date(self):
        self.activate()
        self.assertEqual(self.binding.alert_rule_id.trigger_type, "condition")
        self.assertEqual(self.binding.alert_rule_id.company_id, self.env.company)

    def test_07_pause_edit_revalidate(self):
        self.activate()
        with self.assertRaises(AccessError):
            self.binding.write({"lead_days": 10})
        self.binding.action_pause()
        self.binding.lead_days = 10
        self.binding.action_validate()
        self.assertEqual(self.binding.state, "validated")

    def test_08_dedup_same_source_stage_cycle(self):
        self.activate()
        now = fields.Datetime.now()
        decision = Decision(4, "cycle-a", None, "Critical")
        first = self.binding._apply_decision(self.source, decision, now)[1]
        second = self.binding._apply_decision(self.source, decision, now)[1]
        self.assertEqual(first, second)
        self.assertEqual(
            self.env["alertone.alert"].search_count(
                [("fleetone_bridge_binding_id", "=", self.binding.id)]
            ),
            1,
        )

    def test_09_source_clear_resolves_alert(self):
        self.activate()
        now = fields.Datetime.now()
        alert = self.binding._apply_decision(self.source, Decision(4, "cycle-a"), now)[
            1
        ]
        self.binding._apply_decision(self.source, Decision(), now)
        self.assertEqual(alert.state, "resolved")
        self.assertEqual(self.binding.episode_ids.state, "clear")

    def test_10_new_cycle_creates_new_alert(self):
        self.activate()
        now = fields.Datetime.now()
        first = self.binding._apply_decision(self.source, Decision(3, "a"), now)[1]
        second = self.binding._apply_decision(self.source, Decision(3, "b"), now)[1]
        self.assertNotEqual(first, second)
        self.assertEqual(first.state, "resolved")

    def test_11_stage_oscillation_does_not_reuse_closed_alert(self):
        self.activate()
        now = fields.Datetime.now()
        first = self.binding._apply_decision(self.source, Decision(2, "a"), now)[1]
        self.binding._apply_decision(self.source, Decision(3, "a"), now)
        third = self.binding._apply_decision(self.source, Decision(2, "a"), now)[1]
        self.assertNotEqual(first, third)
        self.assertEqual(third.state, "active")

    def test_12_manual_resolution_respected_by_default(self):
        self.activate()
        now = fields.Datetime.now()
        decision = Decision(4, "a")
        alert = self.binding._apply_decision(self.source, decision, now)[1]
        alert._resolve(note="Manager decision")
        self.binding._apply_decision(self.source, decision, now + timedelta(hours=1))
        self.assertEqual(alert.state, "resolved")
        self.assertEqual(self.binding.episode_ids.state, "open")

    def test_13_auto_reopen_is_configurable(self):
        self.binding.reopen_after_hours = 1
        self.activate()
        now = fields.Datetime.now()
        alert = self.binding._apply_decision(self.source, Decision(4, "a"), now)[1]
        alert._resolve(note="Review")
        self.binding._apply_decision(
            self.source, Decision(4, "a"), now + timedelta(hours=2)
        )
        self.assertEqual(alert.state, "active")

    def test_14_preview_never_creates_alerts_or_episodes(self):
        self.activate()
        now = fields.Datetime.now()
        self.binding._apply_decision(self.source, Decision(4, "a"), now, preview=True)
        self.assertFalse(self.binding.episode_ids)

    def test_15_audit_cannot_be_deleted(self):
        self.activate()
        self.binding._apply_decision(
            self.source, Decision(4, "a"), fields.Datetime.now()
        )
        with self.assertRaises(AccessError):
            self.binding.episode_ids.unlink()

    def test_16_managed_native_rule_cannot_change_source(self):
        self.activate()
        with self.assertRaises(AccessError):
            self.binding.alert_rule_id.write({"trigger_type": "date"})

    def test_17_manual_bridge_provenance_cannot_be_forged(self):
        self.activate()
        with self.assertRaises(AccessError):
            self.env["alertone.alert"].create(
                {
                    "name": "Forged",
                    "rule_id": self.binding.alert_rule_id.id,
                    "fleetone_bridge_binding_id": self.binding.id,
                }
            )

    def test_18_gap_cannot_activate(self):
        self.binding.action_pause()
        gap = self.env["fleetone.alertone.binding"].create(
            {
                "name": "Loan",
                "catalogue_id": self.Catalogue.search([("code", "=", "FO-RMD-110")]).id,
                "company_id": self.env.company.id,
                "external_reminder_reviewed": True,
                "overlap_note": "Reviewed",
            }
        )
        gap.action_validate()
        self.assertEqual(gap.state, "draft")
        self.assertTrue(gap.validation_message)

    def test_19_required_selector_cannot_be_empty(self):
        self.binding.action_pause()
        oil = self.env["fleetone.alertone.binding"].create(
            {
                "name": "Oil",
                "catalogue_id": self.Catalogue.search([("code", "=", "FO-RMD-013")]).id,
                "company_id": self.env.company.id,
                "external_reminder_reviewed": True,
                "overlap_note": "Reviewed",
            }
        )
        oil.action_validate()
        self.assertEqual(oil.state, "draft")

    def test_20_bad_domain_is_data_validation(self):
        self.binding.selector_domain = "__import__('os').system('no')"
        with self.assertRaises(ValidationError):
            self.binding._safe_selector()

    def test_21_bridge_does_not_write_business_source(self):
        self.activate()
        before = self.source.write_date
        self.binding._apply_decision(
            self.source, Decision(4, "source-invariant"), fields.Datetime.now()
        )
        self.binding._apply_decision(self.source, Decision(), fields.Datetime.now())
        self.source.invalidate_recordset()
        self.assertEqual(self.source.write_date, before)

    def test_22_viewer_cannot_activate(self):
        viewer = (
            self.env["res.users"]
            .with_context(no_reset_password=True)
            .create(
                {
                    "name": "Bridge Viewer Test",
                    "login": "bridge-viewer-orm",
                    "company_id": self.env.company.id,
                    "company_ids": [(6, 0, self.env.company.ids)],
                    "group_ids": [
                        (
                            6,
                            0,
                            [
                                self.env.ref("base.group_user").id,
                                self.env.ref(
                                    "fleetone_alertone_bridge.group_bridge_viewer"
                                ).id,
                            ],
                        )
                    ],
                }
            )
        )
        with self.assertRaises(AccessError):
            self.binding.with_user(viewer).action_activate()
