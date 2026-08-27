# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged

TOOL_METHODS = {
'_after_assignment_closed','_after_assignment_opened','_check_amounts_non_negative','_check_lifecycle_dates','_check_serial_number','_check_state_condition_consistency','_check_state_vs_assignment','_compute_assignment_stats','_compute_can_be_assigned','_compute_current_assignment_snapshot','_compute_current_holder_name','_compute_display_name','_compute_due_flags','_compute_is_assigned','_compute_risk_flags','_generate_code','_get_open_assignments','_has_open_assignment','_next_tool_code','_onchange_manufacturer_brand_model','_onchange_name_set_code','_prepare_assignment_default_vals','_prepare_retirement_vals','_prepare_tool_snapshot_vals','_sync_current_assignment_from_history','action_mark_lost','action_open_assignment_history','action_open_current_assignment','action_refresh_assignment_snapshot','action_reset_to_draft','action_retire','action_set_available','action_set_maintenance','create','name_get','name_search','unlink','write'}
DEFERRED = {'current_assignment_id','assignment_history_ids','preferred_tool_kit_id'}

@tagged("post_install", "-at_install")
class TestPredecessorContracts(TransactionCase):
    def test_01_tool_model_exists(self): self.assertIn("fleetone.tool.inventory", self.env)
    def test_02_historical_methods_exist(self):
        Tool=self.env["fleetone.tool.inventory"]; self.assertFalse([m for m in TOOL_METHODS if not hasattr(Tool,m)])
    def test_03_future_relations_not_faked(self):
        Tool=self.env["fleetone.tool.inventory"]; self.assertFalse(DEFERRED.intersection(Tool._fields))
    def test_04_employee_fields_exist(self):
        Employee=self.env["hr.employee"]; self.assertTrue({'tracker_enabled','tool_inventory_count','tool_tracker_status'}.issubset(Employee._fields))
    def test_05_employee_historical_actions_exist(self):
        Employee=self.env["hr.employee"]; self.assertTrue(all(hasattr(Employee,m) for m in ('action_open_tool_inventory','action_open_tool_assignments','action_open_tool_kits')))
    def test_06_tracker_bridge_exists(self): self.assertTrue(hasattr(self.env["fleetone.tracker.unit"],"_prepare_tool_inventory_bridge_payload"))
    def test_07_tracker_assignment_relation_not_reclaimed(self): self.assertNotIn("tool_assignment_ids", self.env["fleetone.tracker.unit"]._fields)
    def test_08_vehicle_navigation_exists(self): self.assertTrue(hasattr(self.env["fleet.vehicle"],"action_open_fleetone_tool_inventory"))
