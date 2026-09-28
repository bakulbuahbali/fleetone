# -*- coding: utf-8 -*-
"""Immutable rule-execution evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal_alert_operation, require_alert_viewer, source_action


class FleetOneAlertExecution(models.Model):
    _name = "fleetone.alert.execution"
    _description = "FleetOne Alert Rule Execution"
    _order = "started_at desc, id desc"

    name = fields.Char(required=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    rule_id = fields.Many2one("fleetone.alert.rule", required=True, ondelete="cascade", index=True, readonly=True)
    started_at = fields.Datetime(required=True, readonly=True, index=True)
    finished_at = fields.Datetime(readonly=True)
    state = fields.Selection([("running", "Running"), ("done", "Done"), ("error", "Error")], required=True, readonly=True, index=True)
    candidate_count = fields.Integer(readonly=True)
    created_count = fields.Integer(readonly=True)
    updated_count = fields.Integer(readonly=True)
    resolved_count = fields.Integer(readonly=True)
    notification_count = fields.Integer(readonly=True)
    error_message = fields.Text(readonly=True)

    @api.constrains("company_id", "rule_id")
    def _check_company_scope(self):
        for execution in self:
            if execution.rule_id and execution.rule_id.company_id != execution.company_id:
                raise ValidationError(
                    _("Alert Rule Execution must use a Rule from the same company.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_alert_operation(self.env):
            raise AccessError(_("Alert Execution evidence is created only by the rule engine."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_alert_operation(self.env):
            raise AccessError(_("Alert Execution evidence is controlled by the rule engine."))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Alert Execution evidence is retained for auditability."))

    def action_open_rule(self):
        self.ensure_one(); require_alert_viewer(self.env)
        return source_action("fleetone.alert.rule", self.rule_id.id, _("Alert Rule"))

