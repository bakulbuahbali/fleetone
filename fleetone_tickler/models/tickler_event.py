
# -*- coding: utf-8 -*-
"""Immutable Tickler event evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _TICKLER_INTERNAL_TOKEN, require_tickler_viewer


class FleetOneTicklerEvent(models.Model):
    _name = "fleetone.tickler.event"
    _description = "FleetOne Tickler Event"
    _order = "event_datetime desc, id desc"

    tickler_id = fields.Many2one("fleetone.vehicle.tickler", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", related="tickler_id.company_id", store=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", related="tickler_id.vehicle_id", store=True, index=True)
    event_type = fields.Selection(
        [
            ("created", "Created"),
            ("opened", "Opened"),
            ("updated", "Updated"),
            ("resolved", "Resolved"),
            ("cancelled", "Cancelled"),
            ("reopened", "Reopened"),
            ("repair_handoff", "Repair Handoff"),
            ("activity", "Reminder Activity"),
        ],
        required=True,
        index=True,
    )
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True)
    actor_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="restrict")
    note = fields.Text()
    source_model = fields.Char(index=True)
    source_res_id = fields.Integer(index=True)
    source_reference = fields.Char(compute="_compute_source_reference")

    @api.depends("source_model", "source_res_id")
    def _compute_source_reference(self):
        for record in self:
            record.source_reference = (
                f"{record.source_model},{record.source_res_id}"
                if record.source_model and record.source_res_id
                else False
            )

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("fleetone_tickler_internal_token") is not _TICKLER_INTERNAL_TOKEN:
            raise AccessError(_("Tickler events can only be created by controlled Tickler workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Tickler event history is immutable."))

    def unlink(self):
        if self.env.context.get("fleetone_tickler_internal_token") is not _TICKLER_INTERNAL_TOKEN:
            raise AccessError(_("Tickler event history is immutable."))
        return super().unlink()

    def action_open_tickler(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.vehicle.tickler",
            "res_id": self.tickler_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_source(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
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



