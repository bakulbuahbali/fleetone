# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class FleetOneVehicleTrackerHistory(models.Model):
    _name = "fleetone.vehicle.tracker.history"
    _description = "FleetOne Vehicle Tracker Device History"
    _order = "event_date desc, id desc"
    _rec_name = "display_name"

    device_id = fields.Many2one(
        "fleetone.vehicle.tracker.device", required=True, ondelete="restrict",
        index=True,
    )
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="restrict", index=True)
    event_type = fields.Selection(
        [
            ("installed", "Installed"),
            ("removed", "Removed"),
            ("activated", "Activated"),
            ("deactivated", "Deactivated"),
            ("retired", "Retired"),
            ("telemetry", "Telemetry"),
            ("other", "Other"),
        ],
        required=True, default="other", index=True,
    )
    event_date = fields.Datetime(
        required=True, default=lambda self: fields.Datetime.now(), index=True,
    )
    responsible_id = fields.Many2one(
        "res.users", default=lambda self: self.env.user, readonly=True,
    )
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True,
    )
    description = fields.Char()
    notes = fields.Text()
    display_name = fields.Char(compute="_compute_display_name", store=True)

    @api.depends("device_id", "vehicle_id", "event_type", "event_date")
    def _compute_display_name(self):
        labels = dict(self._fields["event_type"].selection)
        for record in self:
            device = record.device_id.display_name or _("Tracker Device")
            event = labels.get(record.event_type, record.event_type)
            vehicle = record.vehicle_id.display_name if record.vehicle_id else _("No Vehicle")
            record.display_name = "%s - %s - %s" % (device, event, vehicle)

    @api.model_create_multi
    def create(self, vals_list):
        # Device events are append-only evidence. They may only be emitted by
        # controlled model workflows, not imported/manually created.
        if not (self.env.su and self.env.context.get("fleetone_tracker_device_event")):
            raise UserError(_("Tracker device history is created automatically by device workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise UserError(_("Tracker device history is immutable."))

    def unlink(self):
        raise UserError(_("Tracker device history is immutable and cannot be deleted."))

    def action_open_device(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Device"),
            "res_model": "fleetone.vehicle.tracker.device",
            "view_mode": "form",
            "res_id": self.device_id.id,
            "target": "current",
        }

