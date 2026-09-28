# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import tagged

from .common import FleetOnePMCase


@tagged("post_install", "-at_install", "fleetone_pm")
class TestFleetOnePMCore(FleetOnePMCase):
    def test_01_required_models_are_registered(self):
        for model_name in [
            "fleetone.pm.group", "fleetone.pm.repair.code", "fleetone.pm.group.line",
            "fleetone.vehicle.pm.schedule", "fleetone.pm.completion",
            "fleetone.pm.schedule.sync.wizard", "fleetone.pm.complete.wizard",
        ]:
            self.assertIn(model_name, self.env)

    def test_02_template_sync_creates_unit_schedule(self):
        self.assertTrue(self.schedule)
        self.assertEqual(self.schedule.group_line_id, self.template_line)
        self.assertEqual(self.schedule.repair_code, self.repair_code.code)

    def test_03_pm_group_supports_unlimited_template_items(self):
        repair = self._new_repair_code("AIR", "Air Filter")
        self.env["fleetone.pm.group.line"].with_user(self.pm_manager).create({
            "pm_group_id": self.pm_group.id,
            "repair_code_id": repair.id,
            "interval_days": 60,
            "service_level": 3,
        })
        self.pm_group._sync_vehicle_schedule(self.vehicle)
        self.assertEqual(
            self.env["fleetone.vehicle.pm.schedule"].search_count([("vehicle_id", "=", self.vehicle.id)]),
            2,
        )

    def test_04_duplicate_repair_code_in_group_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.pm.group.line"].with_user(self.pm_manager).create({
                "pm_group_id": self.pm_group.id,
                "repair_code_id": self.repair_code.id,
                "interval_days": 10,
            })

    def test_05_template_requires_positive_interval(self):
        repair = self._new_repair_code("ZERO", "Zero Interval")
        with self.assertRaises(ValidationError):
            self.env["fleetone.pm.group.line"].with_user(self.pm_manager).create({
                "pm_group_id": self.pm_group.id,
                "repair_code_id": repair.id,
                "interval_days": 0,
            })

    def test_06_fuel_interval_requires_uom(self):
        repair = self._new_repair_code("FUEL", "Fuel Based PM")
        with self.assertRaises(ValidationError):
            self.env["fleetone.pm.group.line"].with_user(self.pm_manager).create({
                "pm_group_id": self.pm_group.id,
                "repair_code_id": repair.id,
                "interval_fuel": 1000,
            })

    def test_07_unit_repair_code_schedule_is_unique(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.vehicle.pm.schedule"].with_user(self.pm_user).create({
                "vehicle_id": self.vehicle.id,
                "pm_group_id": self.pm_group.id,
                "repair_code_id": self.repair_code.id,
                "repair_code": self.repair_code.code,
                "interval_days": 30,
            })

    def test_08_unit_and_repair_identity_are_locked(self):
        other = self._new_vehicle("B", pm_group=self.pm_group)
        with self.assertRaises(UserError):
            self.schedule.with_user(self.pm_user).write({"vehicle_id": other.id})
        with self.assertRaises(UserError):
            self.schedule.with_user(self.pm_user).write({"repair_code": "CHANGED"})

    def test_09_direct_state_write_is_blocked(self):
        with self.assertRaises(AccessError):
            self.schedule.with_user(self.pm_user).write({"state": "suspended"})

    def test_10_manager_suspend_and_resume_are_controlled(self):
        self.schedule.with_user(self.pm_manager).action_suspend()
        self.assertEqual(self.schedule.state, "suspended")
        self.schedule.with_user(self.pm_manager).action_resume()
        self.assertEqual(self.schedule.state, "active")

    def test_11_each_completion_creates_immutable_history_and_stays_active(self):
        completion = self.schedule.with_user(self.pm_user).mark_pm_done(note="Completed in test")
        self.assertTrue(completion)
        self.assertEqual(self.schedule.state, "active")
        self.assertTrue(self.schedule.history_confirmed)
        with self.assertRaises(UserError):
            completion.write({"note": "Changed"})
        with self.assertRaises(UserError):
            completion.unlink()

    def test_12_at_frequency_completes_once(self):
        schedule = self._new_manual_schedule("AT", frequency="at", interval_days=1)
        schedule.with_user(self.pm_user).mark_pm_done()
        self.assertEqual(schedule.state, "completed")
        with self.assertRaises(UserError):
            schedule.with_user(self.pm_user).mark_pm_done()

    def test_13_floating_reschedules_from_actual_completion(self):
        schedule = self._new_manual_schedule("FLT", interval_days=10, schedule_type="floating")
        today = fields.Date.today()
        schedule.with_user(self.pm_user).write({"schedule_start_date": today - timedelta(days=20)})
        schedule.with_user(self.pm_user).mark_pm_done(service_date=today)
        self.assertEqual(schedule.next_due_date, today + timedelta(days=10))

    def test_14_regular_reschedules_from_scheduled_threshold(self):
        schedule = self._new_manual_schedule("REG", interval_days=10, schedule_type="regular")
        today = fields.Date.today()
        start = today - timedelta(days=20)
        schedule.with_user(self.pm_user).write({"schedule_start_date": start})
        self.assertEqual(schedule.next_due_date, start + timedelta(days=10))
        schedule.with_user(self.pm_user).mark_pm_done(service_date=today)
        self.assertEqual(schedule.next_due_date, today)

    def test_15_service_level_package_includes_higher_number_tasks(self):
        trigger = self._new_manual_schedule("LV1", service_level=1, interval_days=10)
        companion = self._new_manual_schedule("LV3", service_level=3, interval_days=20)
        package = trigger._service_level_companion_schedules()
        self.assertIn(trigger, package)
        self.assertIn(companion, package)

    def test_16_service_package_payload_is_future_owner_safe(self):
        schedule = self._new_manual_schedule("PAY", service_level=1)
        payload = schedule.with_user(self.pm_user).get_service_package_payload()
        self.assertEqual(payload["vehicle_id"], self.vehicle.id)
        self.assertTrue(payload["tasks"])
        self.assertNotIn("repair_order_id", payload)

    def test_17_unconfirmed_history_is_visible_as_data_quality_attention(self):
        schedule = self._new_manual_schedule("DQ")
        self.assertEqual(schedule.data_quality_state, "attention")
        self.assertIn("Last actual PM service", schedule.data_quality_note)

    def test_18_date_due_status_progresses_to_overdue(self):
        schedule = self._new_manual_schedule("DUE", interval_days=10)
        today = fields.Date.today()
        self.env["ir.config_parameter"].sudo().set_param("fleetone_base.pm_buffer_days", 5)
        schedule.with_user(self.pm_user).write({"schedule_start_date": today - timedelta(days=7)})
        self.assertEqual(schedule.due_status, "due_soon")
        schedule.with_user(self.pm_user).write({"schedule_start_date": today - timedelta(days=10)})
        self.assertEqual(schedule.due_status, "due")
        schedule.with_user(self.pm_user).write({"schedule_start_date": today - timedelta(days=11)})
        self.assertEqual(schedule.due_status, "overdue")

    def test_19_schedule_start_baseline_cannot_reset_after_completion(self):
        schedule = self._new_manual_schedule("RST")
        schedule.with_user(self.pm_user).mark_pm_done()
        with self.assertRaises(UserError):
            schedule.with_user(self.pm_manager).action_reset_schedule_start()

    def test_20_repair_code_cannot_be_deleted_while_referenced(self):
        with self.assertRaises(UserError):
            self.repair_code.with_user(self.pm_manager).unlink()

    def test_21_template_sync_updates_schedule_rule_without_identity_change(self):
        self.template_line.with_user(self.pm_manager).write({"interval_days": 45})
        self.pm_group._sync_vehicle_schedule(self.vehicle)
        self.assertEqual(self.schedule.interval_days, 45)
        self.assertEqual(self.schedule.repair_code, self.repair_code.code)

    def test_22_pm_group_change_suspends_obsolete_generated_schedule(self):
        group2 = self.env["fleetone.pm.group"].with_user(self.pm_manager).create({
            "code": "PM-TST2", "name": "PM Group Two", "pm_group_type": "vehicle", "meter_basis": "days",
        })
        repair2 = self._new_repair_code("NEW", "New Group Task")
        self.env["fleetone.pm.group.line"].with_user(self.pm_manager).create({
            "pm_group_id": group2.id, "repair_code_id": repair2.id, "interval_days": 15,
        })
        self.env["ir.config_parameter"].sudo().set_param("fleetone_pm.auto_sync_group_change", "True")
        self.vehicle.with_user(self.pm_manager).write({"fleetone_pm_group_id": group2.id})
        self.assertEqual(self.schedule.state, "suspended")
        new_schedule = self.env["fleetone.vehicle.pm.schedule"].search([
            ("vehicle_id", "=", self.vehicle.id), ("repair_code", "=", repair2.code)
        ], limit=1)
        self.assertEqual(new_schedule.state, "active")

    def test_23_due_search_operator_returns_real_records(self):
        schedule = self._new_manual_schedule("SRCH", interval_days=1)
        schedule.with_user(self.pm_user).write({"schedule_start_date": fields.Date.today() - timedelta(days=2)})
        found = self.env["fleetone.vehicle.pm.schedule"].search([("due_status", "=", "overdue")])
        self.assertIn(schedule, found)

    def test_24_original_tracker_bridge_method_is_preserved(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_pm_bridge_payload"))

    def test_25_meter_replacement_pm_continuity_bridge_exists(self):
        replacement_model = self.env["fleetone.meter.replacement"]
        self.assertTrue(hasattr(replacement_model, "action_sync_pm_schedules"))
        self.assertIn("pm_schedule_count", replacement_model._fields)

    def test_26_historical_baseline_can_predate_schedule_start(self):
        schedule = self._new_manual_schedule("HIST", interval_days=10, schedule_type="floating")
        historical_date = fields.Date.today() - timedelta(days=20)
        evidence = schedule.with_user(self.pm_user)._initialize_history_with_values({
            "completion_date": historical_date,
            "actual_miles": 100.0,
            "actual_hours": 10.0,
            "actual_fuel": 0.0,
            "actual_other": 0.0,
            "note": "Imported last service baseline",
        })
        self.assertEqual(evidence.evidence_type, "baseline")
        self.assertTrue(schedule.history_confirmed)
        self.assertEqual(schedule.last_service_date, historical_date)
        self.assertEqual(schedule.next_due_date, historical_date + timedelta(days=10))

    def test_27_historical_baseline_is_one_time_and_immutable(self):
        schedule = self._new_manual_schedule("HIST2", interval_days=10)
        evidence = schedule.with_user(self.pm_user)._initialize_history_with_values({
            "completion_date": fields.Date.today(),
            "actual_miles": 0.0,
            "actual_hours": 0.0,
            "actual_fuel": 0.0,
            "actual_other": 0.0,
        })
        with self.assertRaises(UserError):
            schedule.with_user(self.pm_user)._initialize_history_with_values({
                "completion_date": fields.Date.today(),
            })
        with self.assertRaises(UserError):
            evidence.unlink()

    def test_28_repair_code_identity_is_locked_once_referenced(self):
        with self.assertRaises(UserError):
            self.repair_code.with_user(self.pm_manager).write({"code": "PM-RENAMED"})

    def test_29_template_identity_is_locked_once_unit_schedule_exists(self):
        other_repair = self._new_repair_code("OTHER", "Other Task")
        with self.assertRaises(UserError):
            self.template_line.with_user(self.pm_manager).write({"repair_code_id": other_repair.id})

    def test_30_unit_auto_generation_does_not_require_pm_role(self):
        creator = self._new_user("vehicleonly", ["fleetone_base.group_fleetone_manager"])
        self.assertFalse(creator.has_group("fleetone_pm.group_fleetone_pm_viewer"))
        vehicle = self.env["fleet.vehicle"].with_user(creator).with_context(
            fleetone_vehicle_master_action=True
        ).create({
            "model_id": self.vehicle_model.id,
            "fleetone_unit_id": "PM-NOPM",
            "fleetone_pm_group_id": self.pm_group.id,
        })
        generated = self.env["fleetone.vehicle.pm.schedule"].search([
            ("vehicle_id", "=", vehicle.id),
            ("repair_code", "=", self.repair_code.code),
        ])
        self.assertTrue(generated)
        self.assertFalse(generated.responsible_user_id)

