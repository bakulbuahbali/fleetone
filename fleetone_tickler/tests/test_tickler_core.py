
# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import tagged

from ..models.common import _TICKLER_OWNER_TOKEN
from .common import FleetOneTicklerCase


@tagged("post_install", "-at_install", "fleetone_tickler")
class TestFleetOneTicklerCore(FleetOneTicklerCase):
    def test_01_required_models_registered(self):
        for model in [
            "fleetone.vehicle.tickler",
            "fleetone.vehicle.tickler.category",
            "fleetone.vehicle.tickler.template",
            "fleetone.tickler.event",
            "fleetone.tickler.close.wizard",
            "fleetone.tickler.pretrip.wizard",
            "fleetone.tickler.repair.package.wizard",
        ]:
            self.assertIn(model, self.env)

    def test_02_create_assigns_sequence_and_event(self):
        tickler = self._new_tickler()
        self.assertNotEqual(tickler.code, "New")
        self.assertEqual(tickler.event_count, 1)
        self.assertEqual(tickler.event_ids.event_type, "created")

    def test_03_template_copies_business_defaults(self):
        tickler = self._new_tickler(template_id=self.template.id, category_id=False, repair_code_id=self.repair_code.id)
        self.assertEqual(tickler.category_id, self.category)
        self.assertEqual(tickler.severity, "medium")
        self.assertEqual(tickler.lead_days, 3)

    def test_04_unit_and_repair_code_identity_locked(self):
        tickler = self._new_tickler()
        with self.assertRaises(AccessError):
            tickler.with_user(self.user).write({"vehicle_id": self.vehicle_b.id})
        with self.assertRaises(AccessError):
            tickler.with_user(self.user).write({"repair_code_id": self.repair_code.id})

    def test_05_direct_lifecycle_write_blocked(self):
        tickler = self._new_tickler()
        with self.assertRaises(AccessError):
            tickler.with_user(self.user).write({"state": "done"})

    def test_06_open_resolve_and_history(self):
        tickler = self._new_tickler()
        tickler.with_user(self.user).action_open()
        self.assertEqual(tickler.state, "open")
        tickler.with_user(self.user)._action_resolve(note="Repaired")
        self.assertEqual(tickler.state, "done")
        self.assertTrue(tickler.done)
        self.assertTrue(tickler.done_date)
        self.assertGreaterEqual(tickler.event_count, 3)

    def test_07_manager_reopen_is_controlled(self):
        tickler = self._new_tickler()
        tickler.with_user(self.user).action_open()
        tickler.with_user(self.user)._action_resolve(note="Done")
        tickler.with_user(self.manager).action_set_to_draft()
        self.assertEqual(tickler.state, "draft")
        self.assertFalse(tickler.done)

    def test_08_cancel_is_controlled(self):
        tickler = self._new_tickler()
        tickler.with_user(self.user).action_cancel()
        self.assertEqual(tickler.state, "cancelled")
        self.assertEqual(tickler.event_ids[-1].event_type, "cancelled")

    def test_09_due_status_progression(self):
        today = fields.Date.today()
        warning = self._new_tickler(due_date=today + timedelta(days=2), lead_days=3, escalation_days=2)
        warning.action_open()
        self.assertEqual(warning.status, "warning")
        due = self._new_tickler(name="Due", due_date=today)
        due.action_open()
        self.assertEqual(due.status, "due")
        overdue = self._new_tickler(name="Overdue", due_date=today - timedelta(days=1), escalation_days=3)
        overdue.action_open()
        self.assertEqual(overdue.status, "overdue")
        escalated = self._new_tickler(name="Escalated", due_date=today - timedelta(days=4), escalation_days=2)
        escalated.action_open()
        self.assertEqual(escalated.status, "escalated")

    def test_10_status_search_matches_computed_status(self):
        tickler = self._new_tickler()
        tickler.action_open()
        found = self.env["fleetone.vehicle.tickler"].search([("status", "=", "due")])
        self.assertIn(tickler, found)

    def test_11_negative_day_values_rejected(self):
        with self.assertRaises(ValidationError):
            self._new_tickler(lead_days=-1)

    def test_12_reference_pair_must_be_complete(self):
        with self.assertRaises(ValidationError):
            self._new_tickler(ref_model="fleet.vehicle", ref_res_id=False)

    def test_13_reference_model_must_exist(self):
        with self.assertRaises(ValidationError):
            self._new_tickler(ref_model="not.a.real.model", ref_res_id=1)

    def test_14_event_direct_create_is_denied(self):
        tickler = self._new_tickler()
        with self.assertRaises(AccessError):
            self.env["fleetone.tickler.event"].with_user(self.user).create(
                {"tickler_id": tickler.id, "event_type": "updated"}
            )

    def test_15_event_is_immutable(self):
        tickler = self._new_tickler()
        event = tickler.event_ids[:1]
        with self.assertRaises(AccessError):
            event.write({"note": "Changed"})
        with self.assertRaises(AccessError):
            event.unlink()

    def test_16_repair_payload_is_one_way_and_complete(self):
        tickler = self._new_tickler()
        payload = tickler._prepare_repair_bridge_payload()
        self.assertEqual(payload["vehicle_id"], self.vehicle.id)
        self.assertEqual(payload["repair_code_id"], self.repair_code.id)
        self.assertNotIn("repair_order_id", payload)

    def test_17_owner_capability_rejects_forgery(self):
        tickler = self._new_tickler()
        with self.assertRaises(AccessError):
            tickler.resolve_from_owner({"note": "No"}, object())

    def test_18_owner_capability_can_resolve(self):
        tickler = self._new_tickler()
        tickler.action_open()
        tickler.resolve_from_owner(
            {"note": "Transferred work completed", "source_model": "fleet.vehicle", "source_res_id": self.vehicle.id},
            _TICKLER_OWNER_TOKEN,
        )
        self.assertEqual(tickler.state, "done")
        self.assertIn("repair_handoff", tickler.event_ids.mapped("event_type"))

    def test_19_category_cannot_delete_when_referenced(self):
        self._new_tickler()
        with self.assertRaises(ValidationError):
            self.category.with_user(self.manager).unlink()

    def test_20_template_cannot_delete_when_referenced(self):
        self._new_tickler(template_id=self.template.id)
        with self.assertRaises(ValidationError):
            self.template.with_user(self.manager).unlink()

    def test_21_pretrip_wizard_creates_real_tickler(self):
        wizard = self.env["fleetone.tickler.pretrip.wizard"].with_user(self.user).create(
            {
                "company_id": self.env.company.id,
                "vehicle_id": self.vehicle.id,
                "repair_code_id": self.repair_code.id,
                "category_id": self.category.id,
                "name": "Mirror crack",
                "responsible_id": self.user.id,
            }
        )
        action = wizard.action_create_tickler()
        tickler = self.env["fleetone.vehicle.tickler"].browse(action["res_id"])
        self.assertEqual(tickler.tickler_type, "pretrip")
        self.assertEqual(tickler.state, "open")

    def test_22_repair_package_requires_open_records(self):
        tickler = self._new_tickler()
        with self.assertRaises(UserError):
            tickler.action_prepare_repair_package()
        tickler.action_open()
        action = tickler.action_prepare_repair_package()
        self.assertEqual(action["res_model"], "fleetone.tickler.repair.package.wizard")

    def test_23_vehicle_smart_action_is_scoped(self):
        tickler = self._new_tickler()
        action = self.vehicle.with_user(self.viewer).action_open_ticklers()
        self.assertEqual(action["domain"], [("vehicle_id", "=", self.vehicle.id)])
        self.assertEqual(tickler.vehicle_id, self.vehicle)

    def test_24_repair_code_reverse_action_is_scoped(self):
        self._new_tickler()
        action = self.repair_code.with_user(self.viewer).action_open_ticklers()
        self.assertEqual(action["domain"], [("repair_code_id", "=", self.repair_code.id)])

    def test_25_repair_code_identity_locks_when_tickler_references_it(self):
        self._new_tickler()
        with self.assertRaises(UserError):
            self.repair_code.with_user(self.manager).write({"code": "TK-CHANGED"})

    def test_26_repair_code_cannot_delete_when_tickler_references_it(self):
        self._new_tickler()
        with self.assertRaises(UserError):
            self.repair_code.with_user(self.manager).unlink()

    def test_99_manager_implied_viewer_is_valid_responsible(self):
        self.assertTrue(self.manager.has_group("fleetone_tickler.group_fleetone_tickler_viewer"))
        tickler = self._new_tickler(responsible_id=self.manager.id)
        self.assertEqual(tickler.responsible_id, self.manager)


