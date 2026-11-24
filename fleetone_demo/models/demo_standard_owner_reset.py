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
            return self._execute_purchase_aggregate(row, rec)
        rec.unlink()
        row.with_context(_fleetone_demo_reset_internal=True).write({"registry_state":"reset_deleted","reset_result":"deleted","reset_note":"Exact registered target deleted through fixed adapter."})
        return True

    @api.model
    def _execute_purchase_aggregate(self, root_row, purchase):
        """Reset the exact Purchase aggregate through one owner-bounded contract.

        Windows runtime proved that assuming database cascade for the registered
        ``purchase.order.line`` is not a safe contract in the installed FleetOne
        stack.  Treat Purchase Order + its registered lines as one bounded
        business aggregate: cancel the exact owner first, prove every registered
        child still belongs to that owner, unlink only those exact child records,
        then unlink the exact parent and prove both sides are absent.

        This deliberately does not search by name/date/vendor and never touches
        an unregistered Purchase line.
        """
        if purchase.state not in ("draft", "cancel"):
            raise ValidationError(_("Quick purchase root must remain Draft/Cancelled before reset."))
        if purchase.state != "cancel":
            if not hasattr(purchase, "button_cancel"):
                raise ValidationError(_("Purchase Order owner button_cancel() is required for safe Demo reset."))
            purchase.button_cancel()
            purchase.invalidate_recordset(["state"])
            if purchase.state != "cancel":
                raise ValidationError(_("Purchase Order did not reach Cancelled state before Demo unlink."))

        # Registry parent_logical_key is provenance evidence, not destructive
        # authority.  Resolve the aggregate from database truth: every active
        # registered Purchase line for this Dataset is inspected, and only the
        # exact lines whose current order_id is this exact registered parent are
        # admitted to this aggregate.  This closes legacy/projection rows whose
        # parent_logical_key differs while preserving exact-record ownership.
        candidate_rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", root_row.dataset_id.id),
            ("registry_state", "=", "active"),
            ("model_key", "=", "standard.purchase.order.line"),
        ], order="id")
        candidate_lines = self.env["purchase.order.line"].browse(candidate_rows.mapped("record_id")).exists()
        line_by_id = {line.id: line for line in candidate_lines}
        child_rows = candidate_rows.filtered(
            lambda r: r.record_id in line_by_id and line_by_id[r.record_id].order_id.id == purchase.id
        )
        if not child_rows:
            raise ValidationError(_("Purchase aggregate has no exact registered line ownership evidence for this parent."))

        children = self.env["purchase.order.line"].browse(child_rows.mapped("record_id")).exists()
        found_ids = set(children.ids)
        missing_rows = child_rows.filtered(lambda r: r.record_id not in found_ids)
        if missing_rows:
            raise ValidationError(_("Purchase aggregate child disappeared before owner-bounded reset verification."))
        foreign = children.filtered(lambda line: line.order_id.id != purchase.id)
        if foreign:
            raise ValidationError(_("Purchase aggregate child ownership drift detected."))

        children.check_access("unlink")
        children.unlink()
        self.env["purchase.order.line"].flush_model()
        self.env["purchase.order.line"].invalidate_model()
        if self.env["purchase.order.line"].browse(child_rows.mapped("record_id")).exists():
            raise ValidationError(_("Purchase aggregate line deletion did not complete."))

        child_rows.with_context(_fleetone_demo_reset_internal=True).write({
            "registry_state": "cascade_deleted",
            "reset_result": "aggregate_deleted",
            "reset_note": "Exact registered Purchase child deleted inside cancelled owner aggregate reset.",
        })

        purchase.unlink()
        self.env["purchase.order"].flush_model()
        self.env["purchase.order"].invalidate_model()
        if self.env["purchase.order"].browse(root_row.record_id).exists():
            raise ValidationError(_("Purchase aggregate parent deletion did not complete."))
        root_row.with_context(_fleetone_demo_reset_internal=True).write({
            "registry_state": "reset_deleted",
            "reset_result": "aggregate_deleted",
            "reset_note": "Cancelled Purchase aggregate deleted through exact owner-bounded reset.",
        })
        return True

    @api.model
    def _fresh_record_exists_after_parent_cascade(self, row, adapter):
        """Verify deferred Purchase child deletion from database truth.

        Reset Preview and owner execution can prefetch ``purchase.order.line``.
        After ``purchase.order.unlink()`` the child is removed by PostgreSQL FK
        cascade, below the child ORM unlink path.  An ORM ``browse().exists()``
        probe is therefore not authoritative enough for this destructive gate on
        all Odoo/psycopg cache paths.  Flush/invalidate the fixed literal model,
        then query the fixed Purchase line table by the exact registered id.

        This is verification only: it never deletes the child directly and never
        weakens the parent-owned CASCADE_RESETTABLE contract.
        """
        if adapter.get("model_name") != "purchase.order.line":
            raise ValidationError(_("Unsupported deferred cascade verification model: %s") % adapter.get("model_name"))
        Model = self.env["purchase.order.line"]
        Model.flush_model()
        Model.invalidate_model()
        self.env.cr.execute(
            'SELECT 1 FROM "purchase_order_line" WHERE id = %s LIMIT 1',
            (int(row.record_id),),
        )
        return bool(self.env.cr.fetchone())

    @api.model
    def finalize_deferred_cascades(self, dataset):
        """Close exact registered Purchase side effects without parent-registry coupling.

        Reset authority is the exact active Demo registry row itself.  Parent
        provenance remains validation evidence, but is no longer a second
        destructive gate.  If Odoo/DB already removed the line, mark the row
        terminal.  If the exact registered line remains, delete only that exact
        Demo-owned line.  No name/date/vendor search and no foreign row is ever
        admitted.
        """
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("registry_state", "=", "active"),
            ("model_key", "=", "standard.purchase.order.line"),
            ("ownership_type", "=", "side_effect_owned"),
        ], order="id")
        for row in rows:
            line = self.env["purchase.order.line"].browse(row.record_id).exists()
            if line:
                line.check_access("unlink")
                line.unlink()
                self.env["purchase.order.line"].flush_model()
                self.env["purchase.order.line"].invalidate_model()
                if self.env["purchase.order.line"].browse(row.record_id).exists():
                    raise ValidationError(_(
                        "Exact registered Purchase demo line could not be deleted during reset."
                    ))
                result = "exact_side_effect_deleted"
                note = "Exact registered Purchase side effect deleted; parent registry projection is not destructive authority."
            else:
                result = "cascade_deleted"
                note = "Exact registered Purchase side effect already disappeared with its owner aggregate."
            row.with_context(_fleetone_demo_reset_internal=True).write({
                "registry_state": "cascade_deleted",
                "reset_result": result,
                "reset_note": note,
            })
        return True
