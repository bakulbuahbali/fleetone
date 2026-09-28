

# -*- coding: utf-8 -*-
"""Deterministic Quick business identities.

This service is deliberately explicit.  Quick Demo semantic identities must never
become a hidden dependency on mutable production sequence counters.  The owner
models remain free to keep their normal production sequences; Quick simply supplies
stable, source-valid business identifiers before owner ``create()``.
"""
from odoo import api, models, _
from odoo.exceptions import ValidationError


QUICK_IDENTITY_CONTRACT = {
    "fuel_ticket_vals": {
        "model": "fleetone.fuel.ticket",
        "field": "name",
        "values": ("NLD-Q-FUEL-01", "NLD-Q-FUEL-02"),
    },
    "fluid_ticket_vals": {
        "model": "fleetone.fluid.ticket",
        "field": "name",
        "values": ("NLD-Q-FLUID-01",),
    },
    "transfer_vals": {
        "model": "fleetone.inventory.transfer",
        "field": "name",
        "values": ("NLD-Q-TRF-01",),
    },
    "supplies_vals": {
        "model": "fleetone.supplies.tx",
        "field": "name",
        "values": ("NLD-Q-SUP-01",),
    },
    "purchase_order_vals": {
        "model": "purchase.order",
        "field": "name",
        "values": ("NLD-Q-RFQ-01",),
    },
    "tire_vals": {
        "model": "fleetone.tire",
        "field": "tire_id",
        "values": (
            "NLDQTIRE000001",
            "NLDQTIRE000002",
            "NLDQTIRE000003",
            "NLDQTIRE000004",
        ),
    },
    "tickler_vals": {
        "model": "fleetone.vehicle.tickler",
        "field": "code",
        "values": ("NLD-Q-TICK-01",),
    },
    "tool_inventory_vals": {
        "model": "fleetone.tool.inventory",
        "field": "code",
        "values": ("NLD-Q-TOOL-01", "NLD-Q-TOOL-02"),
    },
    "tool_assignment_vals": {
        "model": "fleetone.tool.assignment",
        "field": "name",
        "values": ("NLD-Q-TA-01",),
    },
    "assignment_vals": {
        "model": "fleetone.assignment",
        "field": "name",
        "values": ("NLD-Q-ASG-01",),
    },
    "trip_vals": {
        "model": "fleetone.trip",
        "field": "name",
        "values": ("NLD-Q-TRIP-01",),
    },
}

# Transfer and Supplies do not declare their own ``create`` fallback.  Their
# document number fallback is inherited from fleetone.inventory.document.mixin,
# driven by this model attribute.  Compatibility checks the exact hook so this
# dependency is explicit instead of being discovered by a future traceback.
INHERITED_INVENTORY_SEQUENCE_HOOKS = {
    "fleetone.inventory.transfer": "fleetone.inventory.transfer",
    "fleetone.supplies.tx": "fleetone.supplies.tx",
}

FORBIDDEN_SEQUENCE_MARKERS = (False, None, "", "New", "/")


class FleetOneDemoDeterministicIdentity(models.AbstractModel):
    _name = "fleetone.demo.deterministic.identity"
    _description = "FleetOne Demo Deterministic Quick Identity Contract"

    QUICK_IDENTITY_CONTRACT = QUICK_IDENTITY_CONTRACT
    INHERITED_INVENTORY_SEQUENCE_HOOKS = INHERITED_INVENTORY_SEQUENCE_HOOKS
    FORBIDDEN_SEQUENCE_MARKERS = FORBIDDEN_SEQUENCE_MARKERS

    @api.model
    def identity_fields(self):
        return {
            bucket: spec["field"]
            for bucket, spec in self.QUICK_IDENTITY_CONTRACT.items()
        }

    @api.model
    def contract_snapshot(self):
        """Return a plain immutable-by-convention snapshot for tests/preflight."""
        return {
            bucket: {
                "model": spec["model"],
                "field": spec["field"],
                "values": tuple(spec["values"]),
            }
            for bucket, spec in self.QUICK_IDENTITY_CONTRACT.items()
        }

    @api.model
    def source_contract_issues(self):
        issues = []
        for bucket, spec in self.QUICK_IDENTITY_CONTRACT.items():
            model_name = spec["model"]
            if model_name not in self.env:
                issues.append(f"quick_identity_model:{model_name}")
                continue
            if spec["field"] not in self.env[model_name]._fields:
                issues.append(f"quick_identity_field:{model_name}.{spec['field']}")

        for model_name, sequence_code in self.INHERITED_INVENTORY_SEQUENCE_HOOKS.items():
            if model_name not in self.env:
                continue
            actual = getattr(self.env[model_name], "_inventory_sequence_code", None)
            if actual != sequence_code:
                issues.append(
                    f"quick_inherited_sequence_hook:{model_name}:{sequence_code}"
                )
        return issues

    @api.model
    def assert_prerequisites(self, prerequisites):
        """Validate all 11 sequence-sensitive buckets as one exact contract.

        This runs before any E4 owner ``create()``.  Exact values are checked, not
        merely non-emptiness, so a stale/random/production-generated identifier is
        rejected before business mutation.
        """
        for bucket, spec in self.QUICK_IDENTITY_CONTRACT.items():
            rows = prerequisites.get(bucket)
            expected = tuple(spec["values"])
            if not isinstance(rows, (list, tuple)) or len(rows) != len(expected):
                raise ValidationError(
                    _("Quick deterministic identity cardinality mismatch: %s") % bucket
                )
            actual = tuple(row.get(spec["field"]) for row in rows)
            if any(value in self.FORBIDDEN_SEQUENCE_MARKERS for value in actual):
                raise ValidationError(
                    _(
                        "Quick %(bucket)s must provide explicit deterministic %(field)s values; "
                        "blank/New/'/' sequence markers are forbidden.",
                        bucket=bucket,
                        field=spec["field"],
                    )
                )
            if actual != expected:
                raise ValidationError(
                    _(
                        "Quick %(bucket)s deterministic %(field)s values drifted. "
                        "Expected %(expected)s; received %(actual)s.",
                        bucket=bucket,
                        field=spec["field"],
                        expected=", ".join(str(x) for x in expected),
                        actual=", ".join(str(x) for x in actual),
                    )
                )
        return True


