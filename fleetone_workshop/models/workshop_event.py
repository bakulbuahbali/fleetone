# -*- coding: utf-8 -*-
"""Immutable workshop audit events."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import _WORKSHOP_INTERNAL_TOKEN


class FleetOneWorkshopEvent(models.Model):
    _name = "fleetone.workshop.event"
    _description = "FleetOne Workshop Event"
    _order = "event_at desc, id desc"
    _rec_name = "workshop_order_id"

    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, readonly=True, ondelete="restrict", index=True)
    assignment_id = fields.Many2one("fleetone.workshop.assignment", readonly=True, ondelete="restrict", index=True)
    company_id = fields.Many2one(related="workshop_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="workshop_order_id.vehicle_id", store=True, readonly=True, index=True)
    event_type = fields.Selection([
        ("created", "Created"), ("planned", "Planned"), ("ready", "Ready"),
        ("started", "Started"), ("completed", "Completed"), ("cancelled", "Cancelled"),
        ("reset", "Reset"), ("assignment_created", "Assignment Created"),
        ("assignment_started", "Assignment Started"), ("assignment_paused", "Assignment Paused"),
        ("assignment_completed", "Assignment Completed"), ("assignment_cancelled", "Assignment Cancelled"),
        ("time_approved", "Time Approved"), ("time_voided", "Time Voided"),
        ("part_request", "Part Request"), ("estimate", "Estimate"), ("qa", "Quality"),
        ("system", "System"),
    ], required=True, readonly=True, index=True)
    message = fields.Text(required=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True, ondelete="restrict")
    event_at = fields.Datetime(required=True, readonly=True, default=fields.Datetime.now, index=True)

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_workshop_internal_token") is not _WORKSHOP_INTERNAL_TOKEN:
            raise AccessError(_("Workshop Events are immutable system evidence."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Workshop Events are immutable."))

    def unlink(self):
        raise AccessError(_("Workshop Events cannot be deleted."))

    @api.model
    def _create_event(self, workshop_order, event_type, message, assignment=None):
        return self.sudo().with_context(_fleetone_workshop_internal_token=_WORKSHOP_INTERNAL_TOKEN).create({
            "workshop_order_id": workshop_order.id,
            "assignment_id": assignment.id if assignment else False,
            "event_type": event_type,
            "message": message,
            "user_id": self.env.user.id,
            "event_at": fields.Datetime.now(),
        })

    def action_open_workshop_order(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_id.id, "view_mode": "form", "target": "current"}

