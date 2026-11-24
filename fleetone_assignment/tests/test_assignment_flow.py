
# -*- coding: utf-8 -*-
"""Prepared runtime tests for FleetOne Assignment.

These tests deliberately cover the published Driver #7 handoff as well as the
new controlled Assignment workflow.  They are not a substitute for the user's
Windows Odoo install/upgrade test; they are executable acceptance coverage for
that later runtime gate.
"""

from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneAssignmentFlow(TransactionCase):
    """Enterprise acceptance coverage for the canonical Unit–Driver workflow."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.assignment_type = cls.env.ref("fleetone_assignment.assignment_type_operational")
        cls.policy = cls.env["fleetone.assignment.policy"].create(
            {
                "name": "Assignment Test Policy",
                "code": "TEST-POLICY",
                "company_id": cls.company.id,
                "require_vehicle_in_service": False,
                "require_operational_driver": True,
                "require_license_compliance": False,
                "prevent_vehicle_overlap": True,
                "prevent_driver_overlap": True,
                "require_department": False,
                "require_location": False,
                "allow_future_start": True,
                "allow_unplanned_end": False,
            }
        )
        cls.department = cls.env["fleetone.department"].search(
            ["|", ("company_id", "=", False), ("company_id", "=", cls.company.id)],
            limit=1,
        )
        cls.location = cls.env["fleetone.location"].search(
            ["|", ("company_id", "=", False), ("company_id", "=", cls.company.id)],
            limit=1,
        )

        brand = cls.env["fleet.vehicle.model.brand"].create({"name": "Assignment Test Brand"})
        model = cls.env["fleet.vehicle.model"].create(
            {
                "name": "Assignment Test Model",
                "brand_id": brand.id,
            }
        )
        cls.vehicle = cls.env["fleet.vehicle"].create(
            {
                "model_id": model.id,
                "company_id": cls.company.id,
                "fleetone_unit_id": "ASTEST001",
            }
        )

        cls.partner = cls.env["res.partner"].create({"name": "Assignment Test Driver Contact"})
        cls.driver = cls.env["fleetone.driver"].create(
            {
                "name": "Assignment Test Driver",
                "company_id": cls.company.id,
                "partner_id": cls.partner.id,
                "is_driver": True,
            }
        )
        if cls.driver.state == "draft":
            cls.driver.action_activate()

    # ------------------------------------------------------------------
    # Test-data helpers
    # ------------------------------------------------------------------
    def _new_assignment(self, title="Assignment Test", **extra):
        start = fields.Datetime.now()
        values = {
            "title": title,
            "company_id": self.company.id,
            "assignment_type_id": self.assignment_type.id,
            "policy_id": self.policy.id,
            "department_id": self.department.id if self.department else False,
            "location_id": self.location.id if self.location else False,
            "planned_start": start,
            "planned_end": start + timedelta(hours=4),
        }
        values.update(extra)
        return self.env["fleetone.assignment"].create(values)

    def _new_vehicle(self):
        number = self.env["fleet.vehicle"].search_count([]) + 1
        return self.env["fleet.vehicle"].create(
            {
                "model_id": self.vehicle.model_id.id,
                "company_id": self.company.id,
                "fleetone_unit_id": f"ASTV{number:06d}",
            }
        )

    def _new_driver(self):
        number = self.env["fleetone.driver"].search_count([]) + 1
        partner = self.env["res.partner"].create({"name": f"Assignment Driver Contact {number}"})
        driver = self.env["fleetone.driver"].create(
            {
                "name": f"Assignment Driver {number}",
                "company_id": self.company.id,
                "partner_id": partner.id,
                "is_driver": True,
            }
        )
        if driver.state == "draft":
            driver.action_activate()
        return driver

    def _new_line(self, assignment, vehicle=None, driver=None, **extra):
        values = {
            "assignment_id": assignment.id,
            "vehicle_id": (vehicle or self.vehicle).id,
            "driver_id": (driver or self.driver).id,
        }
        values.update(extra)
        return self.env["fleetone.assignment.line"].create(values)

    def _start_assignment(self, title="Active Assignment"):
        assignment = self._new_assignment(title)
        line = self._new_line(assignment)
        assignment.action_approve()
        assignment.action_start()
        return assignment, line

    # ------------------------------------------------------------------
    # Identity, handoff and predecessor preservation
    # ------------------------------------------------------------------
    def test_01_sequence_and_initial_history(self):
        assignment = self._new_assignment()
        self.assertNotEqual(assignment.name, "New")
        self.assertEqual(assignment.state, "draft")
        self.assertTrue(assignment.history_ids.filtered(lambda event: event.event_type == "created"))

    def test_02_full_driver_handoff_fields_are_preserved(self):
        expected = {
            "active",
            "company_id",
            "driver_id",
            "employee_id",
            "is_current",
            "name",
            "notes",
            "start_datetime",
            "start_hour_meter",
            "start_odometer",
            "state",
            "stop_datetime",
            "stop_hour_meter",
            "stop_odometer",
            "vehicle_id",
        }
        self.assertTrue(expected.issubset(self.env["fleetone.driver.assignment"]._fields))

    def test_03_full_driver_handoff_methods_are_preserved(self):
        Period = self.env["fleetone.driver.assignment"]
        for method_name in (
            "_auto_close_previous_open_assignments",
            "_check_dates",
            "_check_overlaps",
            "_compute_is_current",
            "_compute_state",
            "action_close",
            "action_reopen",
            "create",
            "write",
        ):
            self.assertTrue(hasattr(Period, method_name), method_name)

    def test_04_tracker_payload_compatibility_method_preserved(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_assignment_bridge_payload"))

    def test_05_period_state_contract_is_active_closed(self):
        period = self.env["fleetone.driver.assignment"].create(
            {"driver_id": self.driver.id, "vehicle_id": self.vehicle.id, "company_id": self.company.id}
        )
        self.assertTrue(period.is_current)
        self.assertEqual(period.state, "active")
        period.action_close()
        self.assertFalse(period.is_current)
        self.assertEqual(period.state, "closed")

    # ------------------------------------------------------------------
    # Driver #7 current-Driver bridge completion
    # ------------------------------------------------------------------
    def test_06_current_driver_selection_creates_bridge_period(self):
        self.vehicle.write({"fleetone_driver_id": self.driver.id})
        period = self.env["fleetone.driver.assignment"].search(
            [("vehicle_id", "=", self.vehicle.id), ("driver_id", "=", self.driver.id), ("stop_datetime", "=", False)],
            limit=1,
        )
        self.assertTrue(period)
        self.assertEqual(period.source, "driver_bridge")
        self.assertNotEqual(period.name, "/")

    def test_07_current_driver_switch_closes_old_bridge_period(self):
        second_driver = self._new_driver()
        self.vehicle.write({"fleetone_driver_id": self.driver.id})
        old_period = self.env["fleetone.driver.assignment"].search(
            [("vehicle_id", "=", self.vehicle.id), ("driver_id", "=", self.driver.id), ("stop_datetime", "=", False)],
            limit=1,
        )
        self.vehicle.write({"fleetone_driver_id": second_driver.id})
        old_period.invalidate_recordset()
        new_period = self.env["fleetone.driver.assignment"].search(
            [("vehicle_id", "=", self.vehicle.id), ("driver_id", "=", second_driver.id), ("stop_datetime", "=", False)],
            limit=1,
        )
        self.assertTrue(old_period.stop_datetime)
        self.assertTrue(new_period)
        self.assertEqual(self.vehicle.fleetone_driver_id, second_driver)

    def test_08_current_driver_clear_closes_open_bridge_period(self):
        self.vehicle.write({"fleetone_driver_id": self.driver.id})
        period = self.env["fleetone.driver.assignment"].search(
            [("vehicle_id", "=", self.vehicle.id), ("stop_datetime", "=", False)],
            limit=1,
        )
        self.vehicle.write({"fleetone_driver_id": False})
        period.invalidate_recordset()
        self.assertTrue(period.stop_datetime)
        self.assertFalse(period.is_current)

    def test_09_manual_bridge_close_keeps_unit_current_driver_consistent(self):
        self.vehicle.write({"fleetone_driver_id": self.driver.id})
        period = self.env["fleetone.driver.assignment"].search(
            [("vehicle_id", "=", self.vehicle.id), ("stop_datetime", "=", False)],
            limit=1,
        )
        period.action_close()
        self.vehicle.invalidate_recordset(["fleetone_driver_id"])
        self.assertFalse(self.vehicle.fleetone_driver_id)

    def test_10_bridge_reopen_restores_unit_current_driver_without_duplicate(self):
        self.vehicle.write({"fleetone_driver_id": self.driver.id})
        period = self.env["fleetone.driver.assignment"].search(
            [("vehicle_id", "=", self.vehicle.id), ("stop_datetime", "=", False)],
            limit=1,
        )
        period.action_close()
        period.action_reopen()
        self.vehicle.invalidate_recordset(["fleetone_driver_id"])
        self.assertEqual(self.vehicle.fleetone_driver_id, self.driver)
        self.assertEqual(
            self.env["fleetone.driver.assignment"].search_count(
                [("vehicle_id", "=", self.vehicle.id), ("driver_id", "=", self.driver.id), ("stop_datetime", "=", False)]
            ),
            1,
        )

    # ------------------------------------------------------------------
    # Controlled workflow and anti-bypass security
    # ------------------------------------------------------------------
    def test_11_line_requires_company_consistency(self):
        assignment = self._new_assignment()
        other_company = self.env["res.company"].create({"name": "Assignment Other Company"})
        other_vehicle = self.env["fleet.vehicle"].with_company(other_company).create(
            {
                "model_id": self.vehicle.model_id.id,
                "company_id": other_company.id,
                "fleetone_unit_id": "ASTEST002",
            }
        )
        with self.assertRaises(ValidationError):
            self._new_line(assignment, vehicle=other_vehicle)

    def test_12_workflow_creates_period_and_closes_evidence(self):
        assignment, line = self._start_assignment("Workflow")
        self.assertEqual(assignment.state, "active")
        self.assertEqual(line.state, "active")
        self.assertTrue(line.driver_assignment_id)
        self.assertEqual(line.driver_assignment_id.source, "assignment")
        self.assertFalse(line.driver_assignment_id.stop_datetime)

        end = fields.Datetime.now() + timedelta(minutes=5)
        assignment._close_assignment(end, "Test handover", clear_current_driver=True)
        self.assertEqual(assignment.state, "done")
        self.assertEqual(line.state, "done")
        self.assertTrue(line.driver_assignment_id.stop_datetime)
        self.assertTrue(assignment.history_ids.filtered(lambda event: event.event_type == "closed"))

    def test_13_active_controlled_assignment_blocks_direct_driver_clear(self):
        _assignment, _line = self._start_assignment("Protected Driver Clear")
        with self.assertRaises(ValidationError):
            self.vehicle.write({"fleetone_driver_id": False})

    def test_14_active_controlled_period_blocks_direct_close(self):
        _assignment, line = self._start_assignment("Protected Period Close")
        with self.assertRaises(UserError):
            line.driver_assignment_id.action_close()

    def test_15_active_controlled_period_blocks_archive(self):
        _assignment, line = self._start_assignment("Protected Period Archive")
        with self.assertRaises(UserError):
            line.driver_assignment_id.write({"active": False})

    def test_16_controlled_period_blocks_independent_reopen(self):
        assignment, line = self._start_assignment("Protected Reopen")
        assignment._close_assignment(fields.Datetime.now() + timedelta(minutes=5), "Complete")
        with self.assertRaises(UserError):
            line.driver_assignment_id.action_reopen()

    def test_17_period_identity_direct_write_is_denied(self):
        period = self.env["fleetone.driver.assignment"].create(
            {"driver_id": self.driver.id, "vehicle_id": self.vehicle.id, "company_id": self.company.id}
        )
        with self.assertRaises(AccessError):
            period.write({"start_datetime": fields.Datetime.now() - timedelta(days=1)})

    def test_18_period_unlink_is_denied(self):
        period = self.env["fleetone.driver.assignment"].create(
            {"driver_id": self.driver.id, "vehicle_id": self.vehicle.id, "company_id": self.company.id}
        )
        with self.assertRaises(AccessError):
            period.unlink()

    # ------------------------------------------------------------------
    # Immutable history and context-spoof protection
    # ------------------------------------------------------------------
    def test_19_direct_history_mutation_is_denied(self):
        assignment = self._new_assignment("Immutable Evidence")
        event = assignment.history_ids[:1]
        with self.assertRaises(AccessError):
            event.write({"message": "tamper"})
        with self.assertRaises(AccessError):
            event.unlink()

    def test_20_serializable_context_cannot_forge_internal_evidence(self):
        assignment = self._new_assignment("Token Guard")
        with self.assertRaises(AccessError):
            self.env["fleetone.assignment.history"].with_context(
                _fleetone_assignment_internal_token=True
            ).create(
                {
                    "assignment_id": assignment.id,
                    "event_type": "updated",
                    "company_id": self.company.id,
                    "message": "forged",
                }
            )

    # ------------------------------------------------------------------
    # Master, schedule and numeric integrity
    # ------------------------------------------------------------------
    def test_21_assignment_rejects_invalid_planned_range(self):
        start = fields.Datetime.now()
        with self.assertRaises(ValidationError):
            self._new_assignment("Bad Planned Range", planned_start=start, planned_end=start)

    def test_22_assignment_rejects_negative_sla(self):
        with self.assertRaises(ValidationError):
            self._new_assignment("Bad SLA", sla_hours=-1.0)

    def test_23_assignment_rejects_negative_operational_rate(self):
        with self.assertRaises(ValidationError):
            self._new_assignment("Bad Billing", billing_rate=-1.0)

    def test_24_line_rejects_invalid_planned_range(self):
        assignment = self._new_assignment("Line Dates")
        start = fields.Datetime.now()
        with self.assertRaises(ValidationError):
            self._new_line(assignment, planned_start=start, planned_end=start)

    def test_25_line_rejects_negative_operational_rate(self):
        assignment = self._new_assignment("Line Rate")
        with self.assertRaises(ValidationError):
            self._new_line(assignment, operational_rate=-1.0)

    def test_26_policy_rejects_negative_maximum_hours(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.assignment.policy"].create(
                {"name": "Invalid Hours", "code": "INVALID-HOURS", "max_assignment_hours": -1.0}
            )

    def test_27_selection_rule_rejects_invalid_candidate_limit(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.assignment.rule"].create(
                {"name": "Invalid Rule", "code": "INVALID-RULE", "max_candidates": 0}
            )

    def test_28_assignment_type_rejects_negative_default_sla(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.assignment.type"].create(
                {"name": "Invalid Type", "code": "INVALID-TYPE", "default_sla_hours": -1.0}
            )

    # ------------------------------------------------------------------
    # Enterprise UI/action contracts and terminal locking
    # ------------------------------------------------------------------
    def test_29_action_contracts_open_expected_models(self):
        assignment = self._new_assignment("Navigation")
        line = self._new_line(assignment)
        self.assertEqual(assignment.action_view_lines()["res_model"], "fleetone.assignment.line")
        self.assertEqual(assignment.action_view_driver_periods()["res_model"], "fleetone.driver.assignment")
        self.assertEqual(line.action_open_vehicle()["res_model"], "fleet.vehicle")
        self.assertEqual(line.action_open_driver()["res_model"], "fleetone.driver")
        self.assertEqual(assignment.action_open_quick_assign_wizard()["res_model"], "fleetone.assignment.quick.assign.wizard")

    def test_30_report_actions_are_bound(self):
        self.assertEqual(
            self.env.ref("fleetone_assignment.action_report_assignment_order").model,
            "fleetone.assignment",
        )
        self.assertEqual(
            self.env.ref("fleetone_assignment.action_report_assignment_handover").model,
            "fleetone.assignment",
        )

    def test_31_terminal_assignment_is_operationally_locked(self):
        assignment, _line = self._start_assignment("Terminal Lock")
        assignment._close_assignment(fields.Datetime.now() + timedelta(minutes=5), "Complete")
        with self.assertRaises(AccessError):
            assignment.write({"title": "Tampered"})
        assignment.write({"notes": "Administrative note remains allowed."})
        self.assertTrue(assignment.notes)

    def test_32_reassign_wizard_rejects_same_resource(self):
        assignment, line = self._start_assignment("Reassign Guard")
        wizard = self.env["fleetone.assignment.reassign.wizard"].create(
            {
                "assignment_id": assignment.id,
                "line_id": line.id,
                "new_vehicle_id": line.vehicle_id.id,
                "new_driver_id": line.driver_id.id,
                "effective_datetime": fields.Datetime.now() + timedelta(minutes=1),
                "reason": "No-op reassignment must fail",
            }
        )
        with self.assertRaises(ValidationError):
            wizard.action_confirm()

