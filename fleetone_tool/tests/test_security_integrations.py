# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from .common import ToolCase


@tagged("post_install", "-at_install")
class TestSecurityIntegrations(ToolCase):
    def _new_user(self, suffix, group_xmlids):
        groups = [self.env.ref(x).id for x in group_xmlids]
        return self.env["res.users"].with_context(no_reset_password=True).create({
            "name": f"Tool User {suffix}", "login": f"tool-{suffix}@example.invalid",
            "company_id": self.company.id, "company_ids": [(6, 0, [self.company.id])],
            "groups_id": [(6, 0, groups)],
        })

    def test_01_role_chain_exists(self):
        for xmlid in (
            "fleetone_tool.group_fleetone_tool_viewer", "fleetone_tool.group_fleetone_tool_user",
            "fleetone_tool.group_fleetone_tool_auditor", "fleetone_tool.group_fleetone_tool_manager",
            "fleetone_tool.group_fleetone_tool_admin",
        ):
            self.assertTrue(self.env.ref(xmlid))

    def test_02_viewer_cannot_create_assignment(self):
        viewer = self._new_user("viewer", ["fleetone_tool.group_fleetone_tool_viewer"])
        with self.assertRaises(AccessError):
            self.env["fleetone.tool.assignment"].with_user(viewer).create({
                "company_id": self.company.id, "employee_id": self.employee.id,
            })

    def test_03_user_cannot_create_tool_kit(self):
        user = self._new_user("user", ["fleetone_tool.group_fleetone_tool_user"])
        with self.assertRaises(AccessError):
            self.env["fleetone.tool.kit"].with_user(user).create({
                "name": "Unauthorized Kit", "company_id": self.company.id,
            })

    def test_04_event_direct_create_rejected(self):
        a = self.new_assignment([])
        with self.assertRaises(AccessError):
            self.env["fleetone.tool.assignment.event"].create({
                "assignment_id": a.id, "company_id": self.company.id,
                "event_type": "review", "message": "forged",
            })

    def test_05_tracker_bridge_method_exists(self):
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "_prepare_tool_bridge_payload"))
        self.assertTrue(hasattr(self.env["fleetone.tracker.unit"], "action_open_tool_assignments"))

    def test_06_tool_inventory_deferred_fields_completed(self):
        Tool = self.env["fleetone.tool.inventory"]
        for field_name in ("current_assignment_id", "assignment_history_ids", "preferred_tool_kit_id"):
            self.assertIn(field_name, Tool._fields)

    def test_07_employee_bridge_has_tool_assignment(self):
        self.assertIn("tool_assignment_count", self.env["hr.employee"]._fields)
        self.assertTrue(hasattr(self.env["hr.employee"], "action_open_tool_assignments"))

    def test_08_vehicle_extension_exists(self):
        Vehicle = self.env["fleet.vehicle"]
        self.assertIn("fleetone_tool_assignment_count", Vehicle._fields)
        self.assertTrue(hasattr(Vehicle, "action_open_fleetone_tool_assignments"))

    def test_09_driver_extension_exists(self):
        Driver = self.env["fleetone.driver"]
        self.assertIn("tool_assignment_count", Driver._fields)
        self.assertTrue(hasattr(Driver, "action_open_fleetone_tool_assignments"))

    def test_10_assignment_trip_workshop_extensions_exist(self):
        for model in ("fleetone.assignment", "fleetone.trip", "fleetone.workshop.order"):
            self.assertIn("tool_assignment_count", self.env[model]._fields)
            self.assertTrue(hasattr(self.env[model], "action_open_fleetone_tool_assignments"))

    def test_11_tool_kit_contract_fields_present(self):
        fields_expected = {
            "active", "active_line_count", "active_tool_assignment_count", "allow_partial_assignment",
            "auto_prepare_assignment", "code", "company_id", "currency_id", "effective_date", "employee_id",
            "expiration_date", "is_default", "kit_readiness_state", "line_ids", "mandatory_assignment",
            "mandatory_line_count", "name", "note", "owner_type", "prepared_for_assignment_flow",
            "prepared_for_employee_bridge", "prepared_for_reporting", "prepared_for_vehicle_bridge", "sequence",
            "state", "tool_assignment_count", "total_line_count", "total_required_quantity", "vehicle_id",
        }
        self.assertTrue(fields_expected.issubset(self.env["fleetone.tool.kit"]._fields))

    def test_12_tool_kit_line_contract_fields_present(self):
        fields_expected = {
            "active", "company_id", "is_mandatory", "item_code_snapshot", "item_name_snapshot",
            "minimum_quantity", "note", "prepared_for_assignment_line", "prepared_for_inventory_check",
            "required_quantity", "sequence", "tool_inventory_id", "tool_kit_id",
        }
        self.assertTrue(fields_expected.issubset(self.env["fleetone.tool.kit.line"]._fields))
