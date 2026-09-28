# -*- coding: utf-8 -*-
"""Immutable recall audit/event evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _RECALL_INTERNAL_TOKEN, is_internal_recall_operation, require_recall_viewer


class FleetOneRecallEvent(models.Model):
    _name = "fleetone.recall.event"
    _description = "FleetOne Recall Event"
    _order = "event_at desc, id desc"
    _rec_name = "campaign_id"

    campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        required=True,
        ondelete="cascade",
        index=True,
    )
    unit_line_id = fields.Many2one(
        "fleetone.recall.unit.line",
        string="Recall Unit",
        ondelete="set null",
        index=True,
    )
    company_id = fields.Many2one(
        related="campaign_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    event_type = fields.Selection(
        [
            ("created", "Created"),
            ("updated", "Updated"),
            ("ready", "Ready"),
            ("reopened", "Reopened"),
            ("unit_added", "Unit Added"),
            ("action_created", "Action Created"),
            ("unit_status", "Unit Status"),
            ("unit_skipped", "Unit Skipped"),
            ("ready_to_close", "Ready to Close"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        index=True,
    )
    event_at = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
        readonly=True,
        index=True,
    )
    user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        readonly=True,
        ondelete="restrict",
    )
    message = fields.Text(required=True, readonly=True)
    source_model = fields.Char(readonly=True, index=True)
    source_res_id = fields.Integer(readonly=True, index=True)
    source_reference = fields.Char(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_recall_operation(self.env):
            raise AccessError(_("Recall audit events are created only by controlled Recall workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Recall audit events are immutable."))

    def unlink(self):
        raise AccessError(_("Recall audit events are immutable."))

    def action_open_campaign(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.recall.campaign",
            "res_id": self.campaign_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_source(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        if not self.source_model or not self.source_res_id or self.source_model not in self.env:
            return False
        source = self.env[self.source_model].browse(self.source_res_id).exists()
        if not source:
            return False
        source.check_access("read")
        return {
            "type": "ir.actions.act_window",
            "res_model": self.source_model,
            "res_id": source.id,
            "view_mode": "form",
            "target": "current",
        }

