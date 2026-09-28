# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class FleetVehicleTrackerDeviceBridge(models.Model):
    _inherit = "fleet.vehicle"

    # Compatibility contracts reclaimed from fleetone_vehicle and now owned by
    # fleetone_tracker. The canonical Unit identity remains fleet.vehicle.
    fleetone_tracker_assignment_ids = fields.One2many(
        "fleetone.vehicle.tracker.assignment", "vehicle_id",
        string="Tracker Device Assignments",
    )
    fleetone_tracker_device_id = fields.Many2one(
        "fleetone.vehicle.tracker.device",
        string="Tracker Device",
        compute="_compute_fleetone_tracker_device",
        inverse="_inverse_fleetone_tracker_device",
        search="_search_fleetone_tracker_device",
    )
    fleetone_tracker_last_ping_datetime = fields.Datetime(
        string="Tracker Last Ping",
        compute="_compute_fleetone_tracker_snapshot",
    )
    fleetone_tracker_last_location_text = fields.Char(
        string="Tracker Last Location",
        compute="_compute_fleetone_tracker_snapshot",
    )
    fleetone_tracker_device_assignment_count = fields.Integer(
        compute="_compute_fleetone_tracker_device_assignment_count",
    )

    @api.depends(
        "fleetone_tracker_assignment_ids.active",
        "fleetone_tracker_assignment_ids.date_start",
        "fleetone_tracker_assignment_ids.date_end",
        "fleetone_tracker_assignment_ids.device_id",
    )
    def _compute_fleetone_tracker_device(self):
        for vehicle in self:
            current = vehicle.fleetone_tracker_assignment_ids.filtered(
                lambda line: line.active and not line.date_end
            ).sorted(key=lambda line: (line.date_start or fields.Date.today(), line.id), reverse=True)[:1]
            vehicle.fleetone_tracker_device_id = current.device_id.id if current else False

    def _inverse_fleetone_tracker_device(self):
        if not (
            self.env.su
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("Only a Tracker Manager may install or remove tracker devices."))

        assignment_model = self.env["fleetone.vehicle.tracker.assignment"]
        today = fields.Date.context_today(self)
        for vehicle in self:
            current = vehicle.fleetone_tracker_assignment_ids.filtered(
                lambda line: line.active and not line.date_end
            )[:1]
            target = vehicle.fleetone_tracker_device_id
            if current and target == current.device_id:
                continue
            if current:
                current.action_remove()
            if target:
                assignment_model.create({
                    "device_id": target.id,
                    "vehicle_id": vehicle.id,
                    "date_start": today,
                    "reason": "transfer" if current else "new_install",
                    "installed_by_id": self.env.user.id,
                })

    def _search_fleetone_tracker_device(self, operator, value):
        assignments = self.env["fleetone.vehicle.tracker.assignment"].search([
            ("device_id", operator, value),
            ("active", "=", True),
            ("date_end", "=", False),
        ])
        return [("id", "in", assignments.mapped("vehicle_id").ids)]

    @api.depends("fleetone_tracker_device_id")
    def _compute_fleetone_tracker_snapshot(self):
        for vehicle in self:
            device = vehicle.fleetone_tracker_device_id
            vehicle.fleetone_tracker_last_ping_datetime = device.last_ping_datetime if device else False
            vehicle.fleetone_tracker_last_location_text = device.last_location_text if device else False

    def _compute_fleetone_tracker_device_assignment_count(self):
        assignment_model = self.env["fleetone.vehicle.tracker.assignment"]
        for vehicle in self:
            vehicle.fleetone_tracker_device_assignment_count = assignment_model.search_count(
                [("vehicle_id", "=", vehicle.id)]
            )


    def action_open_tracker_transfer_wizard(self):
        self.ensure_one()
        tracker_unit = self.tracker_unit_id
        if not tracker_unit:
            self.action_create_tracker_unit()
            tracker_unit = self.tracker_unit_id
        if not tracker_unit:
            raise UserError(_("Tracker Unit could not be created for this vehicle."))
        return tracker_unit.action_open_transfer_wizard()

    def action_open_tracker_device_assignments(self):
        self.ensure_one()
        action = self.env.ref("fleetone_tracker.action_vehicle_tracker_assignment").read()[0]
        action["domain"] = [("vehicle_id", "=", self.id)]
        action["context"] = {"default_vehicle_id": self.id, "search_default_vehicle_id": self.id}
        return action

    def action_open_current_tracker_device(self):
        self.ensure_one()
        if not self.fleetone_tracker_device_id:
            return True
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Device"),
            "res_model": "fleetone.vehicle.tracker.device",
            "view_mode": "form",
            "res_id": self.fleetone_tracker_device_id.id,
            "target": "current",
        }

