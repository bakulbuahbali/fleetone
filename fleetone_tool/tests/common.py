# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class ToolCase(TransactionCase):
    """Small deterministic fixtures; no demo data assumptions."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.employee = cls.env["hr.employee"].create({"name": "Tool Custodian", "company_id": cls.company.id})

    def new_tool(self, suffix="A", **extra):
        vals = {
            "name": f"Enterprise Tool {suffix}",
            "serial_number": f"SER-{suffix}-{self.env['ir.sequence'].next_by_code('fleetone.tool.inventory') or suffix}",
            "company_id": self.company.id,
        }
        vals.update(extra)
        tool = self.env["fleetone.tool.inventory"].create(vals)
        tool.action_set_available()
        return tool

    def new_kit(self, suffix="A", tool=None, **extra):
        vals = {
            "name": f"Standard Tool Kit {suffix}",
            "company_id": self.company.id,
            "owner_type": "generic",
        }
        vals.update(extra)
        kit = self.env["fleetone.tool.kit"].create(vals)
        line_vals = {
            "tool_kit_id": kit.id,
            "item_code_snapshot": f"REQ-{suffix}",
            "item_name_snapshot": f"Required Tool {suffix}",
            "required_quantity": 1.0,
            "minimum_quantity": 1.0,
            "is_mandatory": True,
        }
        if tool:
            line_vals["tool_inventory_id"] = tool.id
            line_vals["item_code_snapshot"] = tool.code
            line_vals["item_name_snapshot"] = tool.name
        self.env["fleetone.tool.kit.line"].create(line_vals)
        return kit

    def new_assignment(self, tools=None, kit=None, **extra):
        vals = {
            "company_id": self.company.id,
            "employee_id": self.employee.id,
            "planned_issue_datetime": fields.Datetime.now(),
            "expected_return_datetime": fields.Datetime.now() + timedelta(days=3),
        }
        if kit:
            vals["tool_kit_id"] = kit.id
        vals.update(extra)
        assignment = self.env["fleetone.tool.assignment"].create(vals)
        for tool in tools or []:
            self.env["fleetone.tool.assignment.line"].create({
                "assignment_id": assignment.id,
                "tool_inventory_id": tool.id,
            })
        return assignment
