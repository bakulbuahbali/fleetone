# -*- coding: utf-8 -*-
from odoo import api, models
class FleetOneDemoResetAdapterRegistry(models.AbstractModel):
    _inherit="fleetone.demo.reset.adapter.registry"
    PHASE25E4_CONTRACT_VERSION="2026.08.31.25E4"
    _PHASE25E4_FIXED={
      "quick.inventory.master":{"model_name":"fleetone.inventory.master","adapter_key":"quick_inventory_master_exact_unlink","binding_status":"DRAFTLESS_MASTER_EXACT","delete_priority":9101},
      "quick.fuel.ticket":{"model_name":"fleetone.fuel.ticket","adapter_key":"quick_fuel_draft_validated_reset_unlink","binding_status":"PUBLIC_RESET_TO_DRAFT","delete_priority":9202},
      "quick.fluid.ticket":{"model_name":"fleetone.fluid.ticket","adapter_key":"quick_fluid_draft_validated_reset_unlink","binding_status":"PUBLIC_RESET_TO_DRAFT","delete_priority":9210},
      "quick.inventory.transfer":{"model_name":"fleetone.inventory.transfer","adapter_key":"quick_transfer_draft_exact_unlink","binding_status":"DRAFT_ONLY","delete_priority":9300},
      "quick.supplies.tx":{"model_name":"fleetone.supplies.tx","adapter_key":"quick_supplies_draft_exact_unlink","binding_status":"DRAFT_ONLY","delete_priority":9310},
      "quick.tire":{"model_name":"fleetone.tire","adapter_key":"quick_tire_never_used_inventory_exact_unlink","binding_status":"NO_MOVE_FLAT_RETREAD_INSPECTION","delete_priority":9404},
      "quick.pm.schedule":{"model_name":"fleetone.vehicle.pm.schedule","adapter_key":"quick_pm_cancel_then_exact_unlink","binding_status":"ZERO_COMPLETION_BASELINE","delete_priority":9500},
      "quick.workshop.site":{"model_name":"fleetone.workshop.site","adapter_key":"quick_workshop_site_exact_unlink","binding_status":"CONFIG_CHILDREN_NONE","delete_priority":9000},
      "quick.tickler":{"model_name":"fleetone.vehicle.tickler","adapter_key":"quick_tickler_draft_exact_unlink","binding_status":"CREATED_EVENT_CASCADE_ONLY","delete_priority":9600},
      "quick.tool.inventory":{"model_name":"fleetone.tool.inventory","adapter_key":"quick_tool_inventory_draft_exact_unlink","binding_status":"CREATED_EVENT_CASCADE_ONLY","delete_priority":9702},
      "quick.tool.assignment":{"model_name":"fleetone.tool.assignment","adapter_key":"quick_tool_assignment_draft_exact_unlink","binding_status":"HEADER_ONLY_CREATED_EVENT_CASCADE","delete_priority":9800},
      "quick.assignment":{"model_name":"fleetone.assignment","adapter_key":"quick_assignment_draft_exact_unlink","binding_status":"HEADER_ONLY_CREATED_HISTORY_CASCADE","delete_priority":9900},
      "quick.trip":{"model_name":"fleetone.trip","adapter_key":"quick_trip_independent_draft_exact_unlink","binding_status":"CREATED_EVENT_CASCADE_ONLY","delete_priority":9910},
      "quick.assignment.history.created":{"model_name":"fleetone.assignment.history","adapter_key":"quick_baseline_cascade_verify","binding_status":"PARENT_ASSIGNMENT_EXACT","delete_priority":9905},
      "quick.trip.event.created":{"model_name":"fleetone.trip.event","adapter_key":"quick_baseline_cascade_verify","binding_status":"PARENT_TRIP_EXACT","delete_priority":9915},
      "quick.tool.event.created":{"model_name":"fleetone.tool.event","adapter_key":"quick_baseline_cascade_verify","binding_status":"PARENT_TOOL_EXACT","delete_priority":9705},
      "quick.tool.assignment.event.created":{"model_name":"fleetone.tool.assignment.event","adapter_key":"quick_baseline_cascade_verify","binding_status":"PARENT_TOOL_ASSIGNMENT_EXACT","delete_priority":9805},
      "quick.tickler.event.created":{"model_name":"fleetone.tickler.event","adapter_key":"quick_baseline_cascade_verify","binding_status":"PARENT_TICKLER_EXACT","delete_priority":9605},}
    @api.model
    def contract_version(self): return "%s+%s"%(super().contract_version(),self.PHASE25E4_CONTRACT_VERSION)
    @api.model
    def get_fixed_adapter(self,model_key): return dict(self._PHASE25E4_FIXED[model_key]) if model_key in self._PHASE25E4_FIXED else super().get_fixed_adapter(model_key)
    @api.model
    def preview_exact(self,row,adapter): return self.env["fleetone.demo.quick.transaction.reset"].preview_exact(row,adapter) if row.model_key in self._PHASE25E4_FIXED else super().preview_exact(row,adapter)
    @api.model
    def check_exact_unlink_access(self,row):
        if row.model_key in self._PHASE25E4_FIXED:
            return self.env["fleetone.demo.quick.transaction.reset"].check_unlink_access(row,self.get_fixed_adapter(row.model_key))
        return super().check_exact_unlink_access(row)
    @api.model
    def execute_exact(self,row): return self.env["fleetone.demo.quick.transaction.reset"].execute_exact(row,self.get_fixed_adapter(row.model_key)) if row.model_key in self._PHASE25E4_FIXED else super().execute_exact(row)
    @api.model
    def finalize_deferred_cascade_rows(self,dataset):
        super().finalize_deferred_cascade_rows(dataset);self.env["fleetone.demo.quick.transaction.reset"].finalize_deferred_cascades(dataset);return True
    @api.model
    def _fleetone_demo_phase25_rebind_probe(self,row):
        if row.model_key in self._PHASE25E4_FIXED: return self.env["fleetone.demo.quick.transaction.reset"].record_exists(row,self.get_fixed_adapter(row.model_key))
        return super()._fleetone_demo_phase25_rebind_probe(row)







