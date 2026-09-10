# -*- coding: utf-8 -*-
"""Fixed reset-adapter registry. No registry/user supplied model dispatch."""
from odoo import api, models, _
from odoo.exceptions import ValidationError

class FleetOneDemoResetAdapterRegistry(models.AbstractModel):
    _name = "fleetone.demo.reset.adapter.registry"
    _description = "FleetOne Demo Fixed Reset Adapter Registry"
    CONTRACT_VERSION = "2026.09.01.FULL-P24B"

    _FIXED = {
        "quick.stock.location": {"model_name":"stock.location","adapter_key":"standard_exact_unlink","binding_status":"UNUSED_INTERNAL_LOCATION","delete_priority":8050},
        "quick.product": {"model_name":"product.product","adapter_key":"standard_exact_unlink","binding_status":"DEMO_PRODUCT","delete_priority":8020},
        "quick.part": {"model_name":"fleetone.part","adapter_key":"standard_exact_unlink","binding_status":"DEMO_PART","delete_priority":8030},
        "quick.fuel.type": {"model_name":"fleetone.fuel.type","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8010},
        "quick.fluid.type": {"model_name":"fleetone.fluid.type","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8011},
        "quick.tire.manufacturer": {"model_name":"fleetone.tire.manufacturer","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8001},
        "quick.tire.definition": {"model_name":"fleetone.tire.definition","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8003},
        "quick.tire.location": {"model_name":"fleetone.tire.location","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8002},
        "quick.pm.repair.code": {"model_name":"fleetone.pm.repair.code","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8004},
        "quick.tickler.category": {"model_name":"fleetone.vehicle.tickler.category","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8005},
        "quick.tool.category": {"model_name":"fleetone.tool.category","adapter_key":"standard_exact_unlink","binding_status":"DEMO_CONFIG","delete_priority":8006},
        "quick.vendor": {"model_name":"res.partner","adapter_key":"standard_exact_unlink","binding_status":"DEMO_PARTNER","delete_priority":8000},
        "standard.purchase.order": {"model_name":"purchase.order","adapter_key":"standard_purchase_cancel_then_unlink","binding_status":"DRAFT_OR_CANCEL_OWNER_LIFECYCLE","delete_priority":9350},
        "standard.purchase.order.line": {"model_name":"purchase.order.line","adapter_key":"standard_parent_cascade_verify","binding_status":"PARENT_PURCHASE_ORDER","delete_priority":9355},
        "enterprise.company": {"model_name":"res.company","adapter_key":"reset_unsupported","binding_status":"PERSISTENT_DEMO_COMPANY","delete_priority":100},
        "enterprise.partner": {"model_name":"res.partner","adapter_key":"reset_unsupported","binding_status":"ENTERPRISE_MASTER","delete_priority":200},
        "enterprise.location": {"model_name":"fleetone.location","adapter_key":"reset_unsupported","binding_status":"ENTERPRISE_MASTER","delete_priority":300},
        "enterprise.vehicle.brand": {"model_name":"fleet.vehicle.model.brand","adapter_key":"reset_unsupported","binding_status":"ENTERPRISE_MASTER","delete_priority":400},
        "enterprise.vehicle.model": {"model_name":"fleet.vehicle.model","adapter_key":"reset_unsupported","binding_status":"ENTERPRISE_MASTER","delete_priority":410},
        "enterprise.employee": {"model_name":"hr.employee","adapter_key":"reset_unsupported","binding_status":"ENTERPRISE_MASTER","delete_priority":500},
        "enterprise.driver": {"model_name":"fleetone.driver","adapter_key":"reset_unsupported","binding_status":"ACTIVATED_DRIVER_RETAIN_OR_ARCHIVE","delete_priority":510},
        "enterprise.driver.activation": {"model_name":"fleetone.driver.status.history","adapter_key":"reset_unsupported","binding_status":"OWNER_HISTORY","delete_priority":515},
        "enterprise.vehicle": {"model_name":"fleet.vehicle","adapter_key":"reset_unsupported","binding_status":"MANAGED_UNIT_NON_DELETABLE","delete_priority":600},
    }

    @api.model
    def contract_version(self):
        return self.CONTRACT_VERSION

    @api.model
    def get_fixed_adapter(self, model_key):
        adapter = self._FIXED.get(model_key)
        return dict(adapter) if adapter else False

    @api.model
    def preview_exact(self, registry_row, adapter):
        return self.env["fleetone.demo.standard.owner.reset"].preview_exact(registry_row, adapter)

    @api.model
    def check_exact_unlink_access(self, registry_row):
        """Check the real current-user unlink ACL/rule for one fixed root.

        This is intentionally routed through the same literal reset owner used
        by execution; no registry-supplied model dispatch or sudo is allowed.
        """
        adapter = self.get_fixed_adapter(registry_row.model_key)
        if not adapter:
            raise ValidationError(_("No fixed reset adapter for Demo model key %s") % registry_row.model_key)
        return self.env["fleetone.demo.standard.owner.reset"].check_unlink_access(registry_row, adapter)

    @api.model
    def execute_exact(self, registry_row):
        adapter = self.get_fixed_adapter(registry_row.model_key)
        if not adapter:
            raise ValidationError(_("No fixed reset adapter for Demo model key %s") % registry_row.model_key)
        return self.env["fleetone.demo.standard.owner.reset"].execute_exact(registry_row, adapter)

    @api.model
    def finalize_deferred_cascade_rows(self, dataset):
        return self.env["fleetone.demo.standard.owner.reset"].finalize_deferred_cascades(dataset)

    @api.model
    def _fleetone_demo_phase25_rebind_probe(self, row):
        adapter = self.get_fixed_adapter(row.model_key)
        if not adapter:
            return True
        return self.env["fleetone.demo.standard.owner.reset"].record_exists(row, adapter)

    # Frozen token names from Phase24B acceptance contract.
    @api.model
    def standard_stock_picking_cancel_then_unlink(self, record):
        if record.state != "cancel" and hasattr(record, "action_cancel"):
            record.action_cancel()
        record.unlink()
        return True

    @api.model
    def meter_parent_cascade_verify(self, record):
        return not record.exists()







