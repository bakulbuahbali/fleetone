# -*- coding: utf-8 -*-
"""Immutable transport-attempt evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import is_internal_operation, require_viewer, source_action


class FleetOneIntegrationAttempt(models.Model):
    _name = "fleetone.integration.attempt"
    _description = "FleetOne Integration Attempt"
    _order = "started_at desc, id desc"

    event_id = fields.Many2one("fleetone.integration.event", required=True, ondelete="cascade", index=True, readonly=True)
    company_id = fields.Many2one(related="event_id.company_id", store=True, index=True, readonly=True)
    attempt_no = fields.Integer(required=True, readonly=True)
    started_at = fields.Datetime(required=True, readonly=True, index=True)
    finished_at = fields.Datetime(readonly=True)
    state = fields.Selection([("done","Done"),("retry","Retry"),("failed","Failed")], required=True, readonly=True, index=True)
    http_status = fields.Integer(readonly=True)
    latency_ms = fields.Integer(readonly=True)
    response_excerpt = fields.Text(readonly=True)
    error_message = fields.Text(readonly=True)

    _attempt_unique = models.Constraint("UNIQUE(event_id, attempt_no)", "Integration attempt number must be unique per Event.")

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_operation(self.env):
            raise AccessError(_("Integration Attempt evidence is created only by the controlled engine."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Integration Attempt evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Integration Attempt evidence is immutable."))

    @api.constrains("attempt_no", "latency_ms")
    def _check_nonnegative(self):
        for rec in self:
            if rec.attempt_no < 1 or rec.latency_ms < 0:
                raise ValidationError(_("Attempt number must be positive and latency cannot be negative."))

    def action_open_event(self):
        self.ensure_one(); require_viewer(self.env)
        return source_action("fleetone.integration.event", self.event_id.id, _("Integration Event"))
