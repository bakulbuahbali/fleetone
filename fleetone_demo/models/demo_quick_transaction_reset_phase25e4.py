# -*- coding: utf-8 -*-
"""Phase25E4 exact Quick reset semantics with non-mutating semantic preflight.

All model dispatch is literal and code-owned.  Preview and Reset share the same
owner-semantic assertions, so Reset Preview cannot report a clean path while a
known lifecycle/child-evidence constraint would fail later during unlink.
"""
from odoo import api, models, _
from odoo.exceptions import ValidationError


class FleetOneDemoQuickTransactionReset(models.AbstractModel):
    _name = "fleetone.demo.quick.transaction.reset"
    _description = "FleetOne Demo Quick Exact Reset"

    _CASCADE_KEYS = (
        "quick.assignment.history.created",
        "quick.trip.event.created",
        "quick.tool.event.created",
        "quick.tool.assignment.event.created",
        "quick.tickler.event.created",
    )

    @api.model
    def _browse(self, model_name, record_id):
        if model_name == "fleetone.inventory.master":
            return self.env["fleetone.inventory.master"].browse(record_id)
        if model_name == "fleetone.fuel.ticket":
            return self.env["fleetone.fuel.ticket"].browse(record_id)
        if model_name == "fleetone.fluid.ticket":
            return self.env["fleetone.fluid.ticket"].browse(record_id)
        if model_name == "fleetone.inventory.transfer":
            return self.env["fleetone.inventory.transfer"].browse(record_id)
        if model_name == "fleetone.supplies.tx":
            return self.env["fleetone.supplies.tx"].browse(record_id)
        if model_name == "fleetone.tire":
            return self.env["fleetone.tire"].browse(record_id)
        if model_name == "fleetone.vehicle.pm.schedule":
            return self.env["fleetone.vehicle.pm.schedule"].browse(record_id)
        if model_name == "fleetone.workshop.site":
            return self.env["fleetone.workshop.site"].browse(record_id)
        if model_name == "fleetone.vehicle.tickler":
            return self.env["fleetone.vehicle.tickler"].browse(record_id)
        if model_name == "fleetone.tool.inventory":
            return self.env["fleetone.tool.inventory"].browse(record_id)
        if model_name == "fleetone.tool.assignment":
            return self.env["fleetone.tool.assignment"].browse(record_id)
        if model_name == "fleetone.assignment":
            return self.env["fleetone.assignment"].browse(record_id)
        if model_name == "fleetone.trip":
            return self.env["fleetone.trip"].browse(record_id)
        if model_name == "fleetone.assignment.history":
            return self.env["fleetone.assignment.history"].browse(record_id)
        if model_name == "fleetone.trip.event":
            return self.env["fleetone.trip.event"].browse(record_id)
        if model_name == "fleetone.tool.event":
            return self.env["fleetone.tool.event"].browse(record_id)
        if model_name == "fleetone.tool.assignment.event":
            return self.env["fleetone.tool.assignment.event"].browse(record_id)
        if model_name == "fleetone.tickler.event":
            return self.env["fleetone.tickler.event"].browse(record_id)
        raise ValidationError(_("Unsupported Phase25E4 constant reset model."))

    @api.model
    def record_exists(self, row, adapter):
        return bool(self._browse(adapter["model_name"], row.record_id).exists())

    @api.model
    def check_unlink_access(self, row, adapter):
        record = self._browse(adapter["model_name"], row.record_id).exists()
        if record:
            record.check_access("unlink")
        return True

    @api.model
    def _assert_draft(self, record, label):
        if "state" in record._fields and record.state != "draft":
            raise ValidationError(_("%s advanced beyond the frozen Quick Draft contract.") % label)

    @api.model
    def _assert_header_only(self, record, relation_names, label):
        for field_name in relation_names:
            if field_name in record._fields and record[field_name]:
                raise ValidationError(_("%s is no longer header-only: %s") % (label, field_name))

    @api.model
    def _assert_baseline_child_only(self, model_name, domain, expected_model_key, dataset, parent_record):
        """Every current protected child must be the exact registered baseline row."""
        if model_name == "fleetone.assignment.history":
            children = self.env["fleetone.assignment.history"].search(domain)
        elif model_name == "fleetone.trip.event":
            children = self.env["fleetone.trip.event"].search(domain)
        elif model_name == "fleetone.tool.event":
            children = self.env["fleetone.tool.event"].search(domain)
        elif model_name == "fleetone.tool.assignment.event":
            children = self.env["fleetone.tool.assignment.event"].search(domain)
        elif model_name == "fleetone.tickler.event":
            children = self.env["fleetone.tickler.event"].search(domain)
        else:
            raise ValidationError(_("Unsupported protected child verification model."))

        baseline = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("model_key", "=", expected_model_key),
            ("registry_state", "=", "active"),
            ("provenance_record_id", "=", parent_record.id),
        ])
        if len(children) != 1 or len(baseline) != 1 or baseline.record_id != children.id:
            raise ValidationError(_(
                "Quick protected child evidence drifted beyond the exact baseline-created row: %s"
            ) % expected_model_key)
        return True

    @api.model
    def _assert_resettable_contract(self, row, record, adapter):
        """Pure read-only assertions shared by Preview and Reset execution."""
        key = adapter["adapter_key"]
        if key == "quick_baseline_cascade_verify":
            return True

        if row.model_key == "quick.inventory.master":
            if record.quantity_on_hand or record.transaction_count:
                raise ValidationError(_("Quick Inventory Master acquired stock or transaction history."))

        elif row.model_key == "quick.fuel.ticket":
            if record.state not in ("draft", "validated"):
                raise ValidationError(_("Quick Fuel may reset only from Draft or Validated."))

        elif row.model_key == "quick.fluid.ticket":
            if record.state not in ("draft", "validated"):
                raise ValidationError(_("Quick Fluid may reset only from Draft or Validated."))

        elif row.model_key == "quick.inventory.transfer":
            self._assert_draft(record, "Quick Inventory Transfer")
            self._assert_header_only(record, ("line_ids", "picking_ids"), "Quick Inventory Transfer")

        elif row.model_key == "quick.supplies.tx":
            self._assert_draft(record, "Quick Supplies Transaction")
            self._assert_header_only(record, ("line_ids", "picking_ids", "stock_move_ids"), "Quick Supplies Transaction")

        elif row.model_key == "quick.pm.schedule":
            if self.env["fleetone.pm.completion"].search_count([("schedule_id", "=", record.id)]):
                raise ValidationError(_("Quick PM has Completion evidence and is not resettable."))
            for field_name in ("history_confirmed", "completion_count", "baseline_count"):
                if field_name in record._fields and record[field_name]:
                    raise ValidationError(_("Quick PM acquired protected completion/baseline evidence."))
            if "state" in record._fields and record.state not in ("draft", "cancelled", "cancel") and not hasattr(record, "action_cancel"):
                raise ValidationError(_("Quick PM has no public cancel route from its current state."))

        elif row.model_key == "quick.tire":
            if "vehicle_id" in record._fields and record.vehicle_id:
                raise ValidationError(_("Quick Tire was mounted and is no longer never-used inventory."))
            immutable_checks = (
                ("fleetone.tire.move", [("tire_id", "=", record.id)], "Tire Move"),
                ("fleetone.tire.flat", [("tire_id", "=", record.id)], "Flat"),
                ("fleetone.tire.retread", [("tire_id", "=", record.id)], "Retread"),
                ("fleetone.tire.inspection", [("tire_id", "=", record.id)], "Inspection"),
            )
            for model_name, domain, label in immutable_checks:
                if self.env[model_name].search_count(domain):
                    raise ValidationError(_("Quick Tire has immutable %s evidence.") % label)

        elif row.model_key == "quick.workshop.site":
            if self.env["fleetone.workshop.order"].search_count([("site_id", "=", record.id)]):
                raise ValidationError(_("Quick Workshop Site is referenced by Workshop Orders."))

        elif row.model_key == "quick.tickler":
            self._assert_draft(record, "Quick Tickler")
            self._assert_baseline_child_only(
                "fleetone.tickler.event", [("tickler_id", "=", record.id)],
                "quick.tickler.event.created", row.dataset_id, record,
            )
            # Tickler is the one Quick protected-child family whose owner
            # explicitly ORM-unlinks its Event before parent deletion.  Odoo
            # therefore checks the Event unlink ACL even though the relation is
            # ondelete=cascade.  Re-run this at Preview *and* immediately before
            # mutation; do not bypass the owner's private capability token.
            self.env["fleetone.tickler.event"].search([
                ("tickler_id", "=", record.id)
            ]).check_access("unlink")

        elif row.model_key == "quick.tool.inventory":
            if "state" in record._fields and record.state not in ("draft", "available"):
                raise ValidationError(_("Quick Tool Inventory advanced beyond baseline inventory state."))
            self._assert_baseline_child_only(
                "fleetone.tool.event", [("tool_id", "=", record.id)],
                "quick.tool.event.created", row.dataset_id, record,
            )

        elif row.model_key == "quick.tool.assignment":
            self._assert_draft(record, "Quick Tool Assignment")
            self._assert_header_only(record, ("line_ids",), "Quick Tool Assignment")
            self._assert_baseline_child_only(
                "fleetone.tool.assignment.event", [("assignment_id", "=", record.id)],
                "quick.tool.assignment.event.created", row.dataset_id, record,
            )

        elif row.model_key == "quick.assignment":
            self._assert_draft(record, "Quick Assignment")
            self._assert_header_only(record, ("line_ids",), "Quick Assignment")
            self._assert_baseline_child_only(
                "fleetone.assignment.history", [("assignment_id", "=", record.id)],
                "quick.assignment.history.created", row.dataset_id, record,
            )

        elif row.model_key == "quick.trip":
            self._assert_draft(record, "Quick Trip")
            self._assert_header_only(
                record,
                ("line_ids", "stop_ids", "expense_ids", "inspection_ids"),
                "Quick Trip",
            )
            self._assert_baseline_child_only(
                "fleetone.trip.event", [("trip_id", "=", record.id)],
                "quick.trip.event.created", row.dataset_id, record,
            )
        return True

    @api.model
    def preview_exact(self, row, adapter):
        record = self._browse(adapter["model_name"], row.record_id).exists()
        if not record:
            return {"planned_action": "already_reset", "record_exists": False, "warning": False}
        # Every direct-created Quick root must be deletable by the current
        # operator in the exact Dataset company scope. Protected cascade
        # children are not ACL-checked because PostgreSQL parent cascade does
        # not invoke child ORM ACLs, except Tickler Event (owner ORM-unlinks it).
        if adapter["adapter_key"] != "quick_baseline_cascade_verify" or row.model_key == "quick.tickler.event.created":
            self.check_unlink_access(row, adapter)
        self._assert_resettable_contract(row, record, adapter)
        if adapter["adapter_key"] == "quick_baseline_cascade_verify":
            return {
                "planned_action": "cascade_verify",
                "record_exists": True,
                "warning": False,
                "blocking": False,
                "note": "Protected baseline child is verified only after parent cascade.",
            }
        return {
            "planned_action": (
                "owner_reset_unlink"
                if adapter["adapter_key"] in {
                    "quick_fuel_draft_validated_reset_unlink",
                    "quick_fluid_draft_validated_reset_unlink",
                    "quick_pm_cancel_then_exact_unlink",
                }
                else "exact_unlink"
            ),
            "record_exists": True,
            "warning": False,
            "blocking": False,
            "note": "Quick owner-semantic reset preflight PASS.",
        }

    @api.model
    def execute_exact(self, row, adapter):
        record = self._browse(adapter["model_name"], row.record_id).exists()
        if not record:
            row.with_context(_fleetone_demo_reset_internal=True).write({
                "registry_state": "reset_deleted",
                "reset_result": "already_missing",
                "reset_note": "Exact target already absent at reset execution.",
            })
            return True

        key = adapter["adapter_key"]
        if key == "quick_baseline_cascade_verify":
            return {"deferred": True}

        # Re-run the same preflight immediately before mutation to close TOCTOU
        # drift between Reset Preview and confirmed execution.
        self._assert_resettable_contract(row, record, adapter)

        if row.model_key == "quick.fuel.ticket":
            if record.state == "validated":
                record.action_reset_to_draft()
            if record.state != "draft":
                raise ValidationError(_("Fuel owner reset did not return the ticket to Draft."))

        elif row.model_key == "quick.fluid.ticket":
            if record.state == "validated":
                record.action_reset_to_draft()
            if record.state != "draft":
                raise ValidationError(_("Fluid owner reset did not return the ticket to Draft."))

        elif row.model_key == "quick.pm.schedule":
            if "state" in record._fields and record.state not in ("cancelled", "cancel"):
                if not hasattr(record, "action_cancel"):
                    raise ValidationError(_("Quick PM has no public cancel route from its current state."))
                record.action_cancel()

        record.unlink()
        row.with_context(_fleetone_demo_reset_internal=True).write({
            "registry_state": "reset_deleted",
            "reset_result": "deleted",
            "reset_note": "Exact Phase25E4 root reset completed through frozen owner semantics.",
        })
        return True

    @api.model
    def _fresh_record_exists_after_parent_cascade(self, row, adapter):
        """Verify DB-cascade disappearance without reusing prefetched child cache."""
        Model = self.env[adapter["model_name"]]
        Model.invalidate_model()
        return bool(self._browse(adapter["model_name"], row.record_id).exists())

    @api.model
    def finalize_deferred_cascades(self, dataset):
        """Close protected Demo side effects by exact registry identity.

        Parent cascade is the fast path, not an acceptance dependency.  A
        surviving exact registered side-effect row is removed directly and
        verified.  This avoids repeated cascade-specific runtime failures while
        retaining exact Dataset ownership and current-user ACL enforcement.
        """
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("registry_state", "=", "active"),
            ("model_key", "in", list(self._CASCADE_KEYS)),
            ("ownership_type", "=", "side_effect_owned"),
        ], order="id")
        for row in rows:
            adapter = self.env["fleetone.demo.reset.adapter.registry"].get_fixed_adapter(row.model_key)
            child = self._browse(adapter["model_name"], row.record_id).exists()
            if child:
                child.check_access("unlink")
                child.unlink()
                self.env[adapter["model_name"]].flush_model()
                self.env[adapter["model_name"]].invalidate_model()
                if self._browse(adapter["model_name"], row.record_id).exists():
                    raise ValidationError(_(
                        "Exact registered Demo side effect could not be deleted: %s"
                    ) % row.logical_demo_key)
                result = "exact_side_effect_deleted"
                note = "Exact registered Demo side effect deleted after parent cascade fast-path did not remove it."
            else:
                result = "cascade_deleted"
                note = "Exact registered Demo side effect disappeared with its owner parent."
            row.with_context(_fleetone_demo_reset_internal=True).write({
                "registry_state": "cascade_deleted",
                "reset_result": result,
                "reset_note": note,
            })
        return True
