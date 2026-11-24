# -*- coding: utf-8 -*-
"""FleetOne Unit Master meter navigation and summary integration."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_meter_ids = fields.One2many(
        "fleetone.vehicle.meter", "vehicle_id", string="Meter Masters", readonly=True,
    )
    fleetone_meter_count = fields.Integer(compute="_compute_fleetone_meter_summary")
    fleetone_meter_reading_count = fields.Integer(compute="_compute_fleetone_meter_summary")
    fleetone_meter_replacement_count = fields.Integer(compute="_compute_fleetone_meter_summary")
    fleetone_meter_anomaly_count = fields.Integer(compute="_compute_fleetone_meter_summary")
    fleetone_primary_meter_id = fields.Many2one(
        "fleetone.vehicle.meter", compute="_compute_fleetone_meter_summary", string="Primary Meter",
    )
    fleetone_primary_meter_type_live = fields.Selection(
        [
            ("odometer", "Odometer"),
            ("hours", "Hour Meter"),
            ("cycles", "Cycle Meter"),
            ("other", "Other Meter"),
        ],
        compute="_compute_fleetone_meter_summary",
        string='Current Primary Meter Type',
    )
    fleetone_primary_meter_value = fields.Float(
        compute="_compute_fleetone_meter_summary", string="Primary Physical Reading", digits=(16, 4),
    )
    fleetone_primary_lifetime_value = fields.Float(
        compute="_compute_fleetone_meter_summary", string="Primary Lifetime Reading", digits=(16, 4),
    )
    fleetone_primary_meter_date = fields.Datetime(
        compute="_compute_fleetone_meter_summary", string="Primary Reading Date",
    )

    def _compute_fleetone_meter_summary(self):
        meter_model = self.env["fleetone.vehicle.meter"]
        reading_model = self.env["fleetone.vehicle.meter.line"]
        replacement_model = self.env["fleetone.meter.replacement"]
        for vehicle in self:
            meters = meter_model.search([("vehicle_id", "=", vehicle.id)])
            primary = meters.filtered(
                lambda meter: meter.is_primary and meter.active and meter.state == "active"
            )[:1]
            vehicle.fleetone_meter_count = len(meters)
            vehicle.fleetone_meter_reading_count = reading_model.search_count([
                ("vehicle_id", "=", vehicle.id)
            ])
            vehicle.fleetone_meter_replacement_count = replacement_model.search_count([
                ("vehicle_id", "=", vehicle.id)
            ])
            vehicle.fleetone_meter_anomaly_count = reading_model.search_count([
                ("vehicle_id", "=", vehicle.id),
                ("validation_state", "in", ["warning", "error"]),
                ("state", "!=", "void"),
            ])
            vehicle.fleetone_primary_meter_id = primary
            vehicle.fleetone_primary_meter_type_live = primary.meter_type if primary else False
            vehicle.fleetone_primary_meter_value = primary.current_value if primary else 0.0
            vehicle.fleetone_primary_lifetime_value = primary.current_effective_value if primary else 0.0
            vehicle.fleetone_primary_meter_date = primary.current_date if primary else False

    @api.model_create_multi
    def create(self, vals_list):
        vehicles = super().create(vals_list)
        managed = vehicles.filtered(lambda vehicle: vehicle.fleetone_unit_id)
        for vehicle in managed:
            if vehicle.company_id.fleetone_meter_auto_create_primary:
                self.env["fleetone.vehicle.meter"].sudo()._provision_for_vehicle(vehicle)
        return vehicles

    def action_view_fleetone_meters(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Meters"),
            "res_model": "fleetone.vehicle.meter",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id},
        }

    def action_view_fleetone_meter_readings(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Meter Readings"),
            "res_model": "fleetone.vehicle.meter.line",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
        }

    def action_view_fleetone_meter_replacements(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Meter Replacements"),
            "res_model": "fleetone.meter.replacement",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
        }

    def action_record_primary_meter_reading(self):
        self.ensure_one()
        if not self.fleetone_primary_meter_id:
            raise UserError(_("This Unit has no active primary Meter."))
        return self.fleetone_primary_meter_id.action_record_reading()

    def action_replace_primary_meter(self):
        self.ensure_one()
        if not self.fleetone_primary_meter_id:
            raise UserError(_("This Unit has no active primary Meter."))
        return self.fleetone_primary_meter_id.action_replace_meter()

    def action_create_primary_meter(self):
        self.ensure_one()
        if self.fleetone_primary_meter_id:
            return self.fleetone_primary_meter_id.action_open_record()
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise UserError(_("FleetOne Meter Manager access is required to create a primary Meter."))
        meter = self.env["fleetone.vehicle.meter"]._provision_for_vehicle(self)
        return meter.action_open_record() if meter else True

