# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests.common import tagged

from .common import ToolCase


@tagged("post_install", "-at_install")
class TestToolAssignment(ToolCase):
    def test_01_assignment_requires_holder(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.tool.assignment"].create({"company_id": self.company.id})

    def test_02_assignment_number_generated(self):
        a = self.new_assignment([])
        self.assertTrue(a.name and a.name != "New")

    def test_03_issue_requires_tool_line(self):
        a = self.new_assignment([])
        with self.assertRaises(ValidationError):
            a.action_issue()

    def test_04_issue_changes_tool_to_assigned(self):
        tool = self.new_tool("A04")
        a = self.new_assignment([tool])
        a.action_issue()
        self.assertEqual(a.state, "issued")
        self.assertEqual(a.line_ids.state, "issued")
        self.assertEqual(tool.state, "assigned")

    def test_05_direct_header_state_write_blocked(self):
        a = self.new_assignment([])
        with self.assertRaises(AccessError):
            a.write({"state": "issued"})

    def test_06_direct_line_state_write_blocked(self):
        tool = self.new_tool("A06")
        a = self.new_assignment([tool])
        with self.assertRaises(AccessError):
            a.line_ids.write({"state": "issued"})

    def test_07_same_tool_duplicate_same_assignment_rejected(self):
        tool = self.new_tool("A07")
        a = self.new_assignment([tool])
        with self.assertRaises(Exception):
            self.env["fleetone.tool.assignment.line"].create({"assignment_id": a.id, "tool_inventory_id": tool.id})

    def test_08_same_tool_cannot_be_issued_twice(self):
        tool = self.new_tool("A08")
        a1 = self.new_assignment([tool])
        a1.action_issue()
        a2 = self.new_assignment([tool])
        with self.assertRaises(ValidationError):
            a2.action_issue()

    def test_09_partial_return_keeps_header_issued(self):
        t1, t2 = self.new_tool("A09-1"), self.new_tool("A09-2")
        a = self.new_assignment([t1, t2])
        a.action_issue()
        w = self.env["fleetone.tool.return.wizard"].create({
            "assignment_id": a.id, "line_ids": [(6, 0, [a.line_ids[0].id])], "return_condition": "good",
        })
        w.action_confirm()
        self.assertEqual(a.state, "issued")
        self.assertEqual(t1.state, "available")
        self.assertEqual(t2.state, "assigned")

    def test_10_final_return_closes_header(self):
        tool = self.new_tool("A10")
        a = self.new_assignment([tool]); a.action_issue()
        w = self.env["fleetone.tool.return.wizard"].create({
            "assignment_id": a.id, "line_ids": [(6, 0, a.line_ids.ids)], "return_condition": "good",
        })
        w.action_confirm()
        self.assertEqual(a.state, "returned")
        self.assertEqual(tool.state, "available")

    def test_11_damaged_return_routes_to_maintenance(self):
        tool = self.new_tool("A11")
        a = self.new_assignment([tool]); a.action_issue()
        self.env["fleetone.tool.return.wizard"].create({
            "assignment_id": a.id, "line_ids": [(6, 0, a.line_ids.ids)], "return_condition": "damaged",
        }).action_confirm()
        self.assertEqual(tool.state, "maintenance")
        self.assertEqual(tool.condition_state, "damaged")

    def test_12_missing_routes_to_lost(self):
        tool = self.new_tool("A12")
        a = self.new_assignment([tool]); a.action_issue()
        self.env["fleetone.tool.missing.wizard"].create({
            "assignment_id": a.id, "line_ids": [(6, 0, a.line_ids.ids)], "reason": "Not found at handover",
        }).action_confirm()
        self.assertEqual(tool.state, "lost")
        self.assertEqual(a.line_ids.state, "missing")
        self.assertEqual(a.state, "returned")

    def test_13_cancel_only_draft(self):
        tool = self.new_tool("A13")
        a = self.new_assignment([tool]); a.action_issue()
        with self.assertRaises(UserError):
            a.action_cancel()

    def test_14_expected_return_after_issue_plan(self):
        now = fields.Datetime.now()
        with self.assertRaises(ValidationError):
            self.new_assignment([], planned_issue_datetime=now, expected_return_datetime=now - timedelta(hours=1))

    def test_15_event_ledger_created(self):
        tool = self.new_tool("A15")
        a = self.new_assignment([tool]); a.action_issue()
        self.assertGreaterEqual(a.event_count, 3)

    def test_16_event_is_immutable(self):
        a = self.new_assignment([])
        event = a.event_ids[:1]
        self.assertTrue(event)
        with self.assertRaises(AccessError):
            event.write({"message": "forged"})

    def test_17_tool_inventory_current_assignment(self):
        tool = self.new_tool("A17")
        a = self.new_assignment([tool]); a.action_issue()
        self.assertEqual(tool.current_assignment_id, a)
        self.assertIn(a, tool.assignment_history_ids)

    def test_18_tool_inventory_current_clears_after_return(self):
        tool = self.new_tool("A18")
        a = self.new_assignment([tool]); a.action_issue()
        self.env["fleetone.tool.return.wizard"].create({
            "assignment_id": a.id, "line_ids": [(6, 0, a.line_ids.ids)], "return_condition": "good",
        }).action_confirm()
        self.assertFalse(tool.current_assignment_id)
        self.assertIn(a, tool.assignment_history_ids)

    def test_19_load_exact_tool_from_kit(self):
        tool = self.new_tool("A19")
        kit = self.new_kit("19", tool=tool); kit.action_activate_kit()
        a = self.new_assignment([], kit=kit)
        a.action_load_tool_kit()
        self.assertEqual(a.line_ids.tool_inventory_id, tool)

    def test_20_overdue_search_contract(self):
        tool = self.new_tool("A20")
        a = self.new_assignment([tool], expected_return_datetime=fields.Datetime.now() + timedelta(hours=1))
        a.action_issue()
        self.assertIn(a, self.env["fleetone.tool.assignment"].search([("is_overdue", "=", False)]))
    def test_21_issued_assignment_cannot_be_archived(self):
        tool = self.new_tool("A21")
        a = self.new_assignment([tool]); a.action_issue()
        with self.assertRaises(AccessError):
            a.write({"active": False})

    def test_22_employee_specific_kit_scope_enforced(self):
        other = self.env["hr.employee"].create({"name": "Other Custodian", "company_id": self.company.id})
        kit = self.new_kit("22", owner_type="employee", employee_id=self.employee.id)
        with self.assertRaises(ValidationError):
            self.new_assignment([], kit=kit, employee_id=other.id)

