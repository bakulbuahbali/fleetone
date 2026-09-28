

# -*- coding: utf-8 -*-
"""Persistent Model-by-Model / Bounded-Journey execution evidence for FleetOne Demo."""
from odoo import fields, models, _
from odoo.exceptions import AccessError

from .demo_internal import is_internal, require_demo_viewer


JOURNEY_STATES = [
    ("waiting", "WAITING"),
    ("ready", "READY"),
    ("running", "RUNNING"),
    ("pass", "PASS"),
    ("partial", "PARTIAL"),
    ("blocked", "BLOCKED"),
    ("failed", "FAILED"),
]

JOURNEY_CLASSIFICATIONS = [
    ("not_checked", "Not Checked"),
    ("adopt", "ADOPT"),
    ("reconcile", "RECONCILE"),
    ("rebuild", "REBUILD"),
    ("block", "BLOCK"),
    ("missing", "MISSING"),
    ("created", "CREATED"),
]


class FleetOneDemoJourney(models.Model):
    _name = "fleetone.demo.journey"
    _description = "FleetOne Demo Model-by-Model Journey"
    _order = "sequence, id"

    dataset_id = fields.Many2one(
        "fleetone.demo.dataset", required=True, ondelete="cascade", index=True
    )
    active_catalog = fields.Boolean(default=True, required=True, readonly=True, index=True)
    catalog_version = fields.Char(required=True, readonly=True, index=True)
    sequence = fields.Integer(required=True, readonly=True, index=True)
    journey_key = fields.Char(required=True, readonly=True, index=True)
    journey_name = fields.Char(required=True, readonly=True)
    owner_addon = fields.Char(required=True, readonly=True, index=True)
    primary_model = fields.Char(readonly=True, index=True)
    dependent_models = fields.Text(readonly=True)
    prerequisite_keys = fields.Text(readonly=True)
    master_prompt_refs = fields.Text(readonly=True)
    requirement_summary = fields.Text(readonly=True)
    business_key_contract = fields.Text(readonly=True)
    company_scope_policy = fields.Char(readonly=True)
    generation_callable = fields.Char(readonly=True)
    validation_callable = fields.Char(readonly=True)
    reconciliation_callable = fields.Char(readonly=True)
    reset_ownership = fields.Char(readonly=True)
    workflow_policy = fields.Text(readonly=True)
    idempotency_policy = fields.Text(readonly=True)
    implementation_state = fields.Selection(
        [("implemented", "Implemented"), ("pending", "Pending Producer")],
        required=True, readonly=True, default="implemented", index=True,
    )

    state = fields.Selection(
        JOURNEY_STATES, default="waiting", required=True, readonly=True, index=True
    )
    classification = fields.Selection(
        JOURNEY_CLASSIFICATIONS,
        default="not_checked",
        required=True,
        readonly=True,
        index=True,
    )
    expected_count = fields.Integer(default=0, readonly=True)
    existing_count = fields.Integer(default=0, readonly=True)
    adopted_count = fields.Integer(default=0, readonly=True)
    created_count = fields.Integer(default=0, readonly=True)
    reconciled_count = fields.Integer(default=0, readonly=True)
    invalid_count = fields.Integer(default=0, readonly=True)
    missing_count = fields.Integer(default=0, readonly=True)
    duplicate_count = fields.Integer(default=0, readonly=True)

    last_execution_at = fields.Datetime(readonly=True)
    last_validation_at = fields.Datetime(readonly=True)
    last_message = fields.Text(readonly=True)
    last_error_model = fields.Char(readonly=True)
    last_error_business_key = fields.Char(readonly=True)
    last_error_operation = fields.Char(readonly=True)
    last_error_company = fields.Char(readonly=True)
    last_error_ou_branch = fields.Char(readonly=True)
    last_error_dependency = fields.Char(readonly=True)
    last_exception_class = fields.Char(readonly=True)
    last_exception_message = fields.Text(readonly=True)
    last_error_traceback = fields.Text(readonly=True)
    last_error_at = fields.Datetime(readonly=True)

    _uniq_dataset_journey = models.Constraint(
        "UNIQUE(dataset_id, journey_key)",
        "Each Journey Key may occur only once per Demo Dataset.",
    )

    def write(self, vals):
        protected = set(self._fields) - {"id", "display_name"}
        if protected.intersection(vals) and not is_internal(self.env):
            raise AccessError(_("Journey evidence is controlled by the FleetOne Demo execution engine."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Journey evidence is retained for auditability."))

    def action_execute(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        return self.env["fleetone.demo.journey.engine"].execute_selected(self)

    def action_reconcile(self):
        self.ensure_one()
        require_demo_viewer(self.env)
        return self.env["fleetone.demo.journey.engine"].reconcile(self.dataset_id)


