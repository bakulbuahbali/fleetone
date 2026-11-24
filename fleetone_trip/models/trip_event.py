



# -*- coding: utf-8 -*-
"""Immutable Trip operational/audit evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal_trip_operation, require_trip_viewer


class FleetOneTripEvent(models.Model):
    _name = "fleetone.trip.event"
    _description = "FleetOne Trip Event"
    _order = "event_datetime desc, id desc"
    _rec_name = "message"

    trip_id = fields.Many2one("fleetone.trip", required=True, ondelete="cascade", index=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    event_type = fields.Selection(
        [
            ("created", "Created"), ("planned", "Planned"), ("started", "Started"),
            ("stop", "Stop"), ("manifest", "Manifest"), ("inspection", "Inspection"),
            ("expense", "Expense"), ("delay", "Delay"), ("completed", "Completed"),
            ("cancelled", "Cancelled"), ("updated", "Updated"),
        ],
        required=True,
        index=True,
        readonly=True,
    )
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, readonly=True, ondelete="restrict")
    message = fields.Text(required=True, readonly=True)
    reason = fields.Text(readonly=True)
    stop_id = fields.Many2one("fleetone.trip.stop", readonly=True, ondelete="set null")
    inspection_id = fields.Many2one("fleetone.trip.inspection", readonly=True, ondelete="set null")
    expense_id = fields.Many2one("fleetone.trip.expense", readonly=True, ondelete="set null")
    line_id = fields.Many2one("fleetone.trip.line", readonly=True, ondelete="set null")

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_trip_operation(self.env):
            raise AccessError(_("Trip Events are created only by controlled Trip workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Trip Events are immutable."))

    def unlink(self):
        raise AccessError(_("Trip Events are immutable."))

    def action_open_trip(self):
        self.ensure_one()
        require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




