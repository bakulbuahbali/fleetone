# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import tagged

from .common import ToolCase


@tagged("post_install", "-at_install")
class TestToolKit(ToolCase):
    def test_01_create_generates_code(self):
        kit = self.new_kit("01")
        self.assertTrue(kit.code and kit.code != "New")

    def test_02_activate_requires_lines(self):
        kit = self.env["fleetone.tool.kit"].create({"name": "Empty", "company_id": self.company.id})
        with self.assertRaises(UserError):
            kit.action_activate_kit()

    def test_03_activate_workflow(self):
        kit = self.new_kit("03")
        kit.action_activate_kit()
        self.assertEqual(kit.state, "active")

    def test_04_direct_state_write_blocked(self):
        kit = self.new_kit("04")
        with self.assertRaises(UserError):
            kit.write({"state": "active"})

    def test_05_required_quantity_positive(self):
        kit = self.env["fleetone.tool.kit"].create({"name": "Qty", "company_id": self.company.id})
        with self.assertRaises(ValidationError):
            self.env["fleetone.tool.kit.line"].create({
                "tool_kit_id": kit.id, "item_code_snapshot": "X", "item_name_snapshot": "X",
                "required_quantity": 0, "minimum_quantity": 1,
            })

    def test_06_minimum_not_above_required(self):
        kit = self.env["fleetone.tool.kit"].create({"name": "Min", "company_id": self.company.id})
        with self.assertRaises(ValidationError):
            self.env["fleetone.tool.kit.line"].create({
                "tool_kit_id": kit.id, "item_code_snapshot": "X", "item_name_snapshot": "X",
                "required_quantity": 1, "minimum_quantity": 2,
            })

    def test_07_effective_date_order(self):
        today = fields.Date.context_today(self.env["fleetone.tool.kit"])
        with self.assertRaises(ValidationError):
            self.env["fleetone.tool.kit"].create({
                "name": "Dates", "company_id": self.company.id,
                "effective_date": today, "expiration_date": today - timedelta(days=1),
            })

    def test_08_generic_owner_rejects_employee(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.tool.kit"].create({
                "name": "Bad Owner", "company_id": self.company.id,
                "owner_type": "generic", "employee_id": self.employee.id,
            })

    def test_09_employee_owner_requires_employee(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.tool.kit"].create({
                "name": "Bad Employee Owner", "company_id": self.company.id, "owner_type": "employee",
            })

    def test_10_payload_has_stable_keys(self):
        kit = self.new_kit("10")
        payload = kit._prepare_tool_kit_payload()
        for key in ("tool_kit_id", "code", "name", "company_id", "owner_type", "state", "required_quantity"):
            self.assertIn(key, payload)

    def test_11_line_payload_has_quantities(self):
        kit = self.new_kit("11")
        payload = kit.line_ids[0]._prepare_tool_kit_line_payload()
        self.assertEqual(payload["required_quantity"], 1.0)
        self.assertEqual(payload["minimum_quantity"], 1.0)

    def test_12_retire_blocks_active_assignment(self):
        tool = self.new_tool("K12")
        kit = self.new_kit("12", tool=tool)
        kit.action_activate_kit()
        assignment = self.new_assignment([tool], kit=kit)
        assignment.action_issue()
        with self.assertRaises(UserError):
            kit.action_retire_kit()
    def test_13_active_kit_cannot_be_archived_directly(self):
        kit = self.new_kit("13"); kit.action_activate_kit()
        with self.assertRaises(UserError):
            kit.write({"active": False})

    def test_14_active_kit_lines_are_locked(self):
        kit = self.new_kit("14"); kit.action_activate_kit()
        with self.assertRaises(UserError):
            kit.line_ids.write({"required_quantity": 2.0})

