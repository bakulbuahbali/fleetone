
# -*- coding: utf-8 -*-
"""Immutable Assignment workflow evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal_assignment_operation, require_assignment_viewer


class FleetOneAssignmentHistory(models.Model):
    _name = "fleetone.assignment.history"
    _description = "FleetOne Assignment History"
    _order = "event_datetime desc, id desc"
    _rec_name = "message"

    assignment_id = fields.Many2one(
        "fleetone.assignment",
        required=True,
        ondelete="cascade",
        index=True,
        readonly=True,
    )
    line_id = fields.Many2one(
        "fleetone.assignment.line",
        ondelete="set null",
        index=True,
        readonly=True,
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        index=True,
        readonly=True,
    )
    event_type = fields.Selection(
        [
            ("created", "Created"),
            ("updated", "Updated"),
            ("approved", "Approved"),
            ("reopened", "Returned to Draft"),
            ("started", "Started"),
            ("held", "On Hold"),
            ("resumed", "Resumed"),
            ("line_added", "Line Added"),
            ("line_started", "Line Started"),
            ("line_completed", "Line Completed"),
            ("line_cancelled", "Line Cancelled"),
            ("reassigned", "Reassigned"),
            ("closed", "Completed / Handover"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        index=True,
        readonly=True,
    )
    event_datetime = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
        index=True,
        readonly=True,
    )
    user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        readonly=True,
    )
    message = fields.Text(required=True, readonly=True)
    reason = fields.Text(readonly=True)

    from_vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null")
    to_vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null")
    from_driver_id = fields.Many2one("fleetone.driver", readonly=True, ondelete="set null")
    to_driver_id = fields.Many2one("fleetone.driver", readonly=True, ondelete="set null")

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_assignment_operation(self.env):
            raise AccessError(_("Assignment History is created only by controlled Assignment workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Assignment History is immutable."))

    def unlink(self):
        raise AccessError(_("Assignment History is immutable."))

    def action_open_assignment(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment"),
            "res_model": "fleetone.assignment",
            "res_id": self.assignment_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_line(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        if not self.line_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment Line"),
            "res_model": "fleetone.assignment.line",
            "res_id": self.line_id.id,
            "view_mode": "form",
            "target": "current",
        }

