

# -*- coding: utf-8 -*-
"""Literal-model reset helpers for standard/E1 Quick roots."""
from odoo import api, models, _
from odoo.exceptions import ValidationError

class FleetOneDemoStandardOwnerReset(models.AbstractModel):
    _name = "fleetone.demo.standard.owner.reset"
    _description = "FleetOne Demo Standard Owner Exact Reset"

    @api.model
    def _browse_literal(self, model_name, rid):
        # Exact literal allow-list. Enterprise reset_unsupported rows are browseable
        # for deterministic existence/reconciliation proof, but remain mutation-
        # blocked by check/preview/execute below.
        if model_name == "res.company": return self.env["res.company"].browse(rid)
        if model_name == "stock.location": return self.env["stock.location"].browse(rid)
        if model_name == "product.product": return self.env["product.product"].browse(rid)
        if model_name == "fleetone.part": return self.env["fleetone.part"].browse(rid)
        if model_name == "fleetone.fuel.type": return self.env["fleetone.fuel.type"].browse(rid)
        if model_name == "fleetone.fluid.type": return self.env["fleetone.fluid.type"].browse(rid)
        if model_name == "fleetone.tire.manufacturer": return self.env["fleetone.tire.manufacturer"].browse(rid)
        if model_name == "fleetone.tire.definition": return self.env["fleetone.tire.definition"].browse(rid)
        if model_name == "fleetone.tire.location": return self.env["fleetone.tire.location"].browse(rid)
        if model_name == "fleetone.pm.repair.code": return self.env["fleetone.pm.repair.code"].browse(rid)
        if model_name == "fleetone.vehicle.tickler.category": return self.env["fleetone.vehicle.tickler.category"].browse(rid)
        if model_name == "fleetone.tool.category": return self.env["fleetone.tool.category"].browse(rid)
        if model_name == "res.partner": return self.env["res.partner"].browse(rid)
        if model_name == "fleetone.location": return self.env["fleetone.location"].browse(rid)
        if model_name == "fleet.vehicle.model.brand": return self.env["fleet.vehicle.model.brand"].browse(rid)
        if model_name == "fleet.vehicle.model": return self.env["fleet.vehicle.model"].browse(rid)
        if model_name == "hr.employee": return self.env["hr.employee"].browse(rid)
        if model_name == "fleetone.driver": return self.env["fleetone.driver"].browse(rid)
        if model_name == "fleetone.driver.status.history": return self.env["fleetone.driver.status.history"].browse(rid)
        if model_name == "fleet.vehicle": return self.env["fleet.vehicle"].browse(rid)
        if model_name == "purchase.order": return self.env["purchase.order"].browse(rid)
        if model_name == "purchase.order.line": return self.env["purchase.order.line"].browse(rid)
        raise ValidationError(_("Unsupported standard Demo reset model: %s") % model_name)

    @api.model
    def record_exists(self, row, adapter):
        return bool(self._browse_literal(adapter["model_name"], row.record_id).exists())

    @api.model
    def check_unlink_access(self, row, adapter):
        if adapter.get("adapter_key") == "reset_unsupported":
            raise ValidationError(
                _("Demo reset is intentionally unsupported for enterprise master model: %s")
                % adapter["model_name"]
            )
        record = self._browse_literal(adapter["model_name"], row.record_id).exists()
        if record:
            record.check_access("unlink")
            if adapter.get("adapter_key") == "standard_purchase_cancel_then_unlink" and record.state != "cancel":
                # Owner cancellation mutates the exact RFQ before unlink, so runtime
                # readiness must prove write authority as well as unlink authority.
                record.check_access("write")
        return True

    @api.model
    def preview_exact(self, row, adapter):
        exists = self.record_exists(row, adapter)
        if not exists:
            return {"planned_action":"already_reset","record_exists":False,"warning":False}
        key = adapter["adapter_key"]
        if key == "reset_unsupported":
            return {
                "planned_action": "blocked",
                "record_exists": True,
                "warning": False,
                "blocking": True,
                "note": _("Enterprise master is intentionally retained until an explicit owner-safe reset contract exists."),
            }
        self.check_unlink_access(row, adapter)
        if key == "standard_parent_cascade_verify":
            return {"planned_action":"cascade_verify","record_exists":True,"warning":False,"blocking":False}
        if key == "standard_purchase_cancel_then_unlink":
            rec = self._browse_literal(adapter["model_name"], row.record_id)
            if rec.state not in ("draft", "cancel"):
                raise ValidationError(_("Quick purchase root must remain Draft/Cancelled before reset."))
            if rec.state != "cancel":
                rec.check_access("write")
            if not hasattr(rec, "button_cancel"):
                raise ValidationError(_("Purchase Order owner button_cancel() is required for safe Demo reset."))
            return {"planned_action":"owner_cancel_then_unlink" if rec.state != "cancel" else "exact_unlink","record_exists":True,"warning":False,"blocking":False}
        return {"planned_action":"exact_unlink","record_exists":True,"warning":False,"blocking":False}

    @api.model
    def execute_exact(self, row, adapter):
        key = adapter["adapter_key"]
        if key == "reset_unsupported":
            raise ValidationError(
                _("Demo reset is intentionally unsupported for enterprise master model: %s")
                % adapter["model_name"]
            )
        rec = self._browse_literal(adapter["model_name"], row.record_id).exists()
        if not rec:
            row.with_context(_fleetone_demo_reset_internal=True).write({"registry_state":"reset_deleted","reset_result":"already_missing","reset_note":"Target already absent."})
            return True
        if key == "standard_parent_cascade_verify":
            return {"deferred": True}
        if key == "standard_purchase_cancel_then_unlink":
            if rec.state not in ("draft", "cancel"):
                raise ValidationError(_("Quick purchase root must remain Draft/Cancelled before reset."))
            if rec.state != "cancel":
                if not hasattr(rec, "button_cancel"):
                    raise ValidationError(_("Purchase Order owner button_cancel() is required for safe Demo reset."))
                rec.button_cancel()
                rec.invalidate_recordset(["state"])
                if rec.state != "cancel":
                    raise ValidationError(_("Purchase Order did not reach Cancelled state before Demo unlink."))
        rec.unlink()
        row.with_context(_fleetone_demo_reset_internal=True).write({"registry_state":"reset_deleted","reset_result":"deleted","reset_note":"Exact registered target deleted through fixed adapter."})
        return True

    @api.model
    def finalize_deferred_cascades(self, dataset):
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id","=",dataset.id),("registry_state","=","active"),
            ("model_key","=","standard.purchase.order.line")])
        for row in rows:
            adapter = self.env["fleetone.demo.reset.adapter.registry"].get_fixed_adapter(row.model_key)
            if self.record_exists(row, adapter):
                raise ValidationError(_("Purchase line expected cascade deletion but still exists."))
            row.with_context(_fleetone_demo_reset_internal=True).write({"registry_state":"cascade_deleted","reset_result":"cascade_deleted","reset_note":"Deleted by parent Purchase Order cascade."})
        return True


