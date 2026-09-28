# -*- coding: utf-8 -*-
"""Meter-owned extension of Tracker Unit."""

from odoo import fields, models, _


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    meter_count = fields.Integer(compute="_compute_meter_summary")
    primary_meter_id = fields.Many2one(
        "fleetone.vehicle.meter", compute="_compute_meter_summary", string="Primary Meter",
    )
    primary_meter_type = fields.Selection(
        [
            ("odometer", "Odometer"),
            ("hours", "Hour Meter"),
            ("cycles", "Cycle Meter"),
            ("other", "Other Meter"),
        ],
        compute="_compute_meter_summary",
        string="Primary Meter Type",
    )
    primary_meter_value = fields.Float(
        compute="_compute_meter_summary", string="Primary Meter Reading", digits=(16, 4),
    )
    primary_meter_lifetime_value = fields.Float(
        compute="_compute_meter_summary", string="Primary Lifetime Reading", digits=(16, 4),
    )
    primary_meter_date = fields.Datetime(
        compute="_compute_meter_summary", string="Primary Meter Date",
    )

    def _compute_meter_summary(self):
        meter_model = self.env["fleetone.vehicle.meter"]
        for unit in self:
            meters = meter_model.search([("vehicle_id", "=", unit.vehicle_id.id)]) if unit.vehicle_id else meter_model
            primary = meters.filtered(
                lambda meter: meter.is_primary and meter.active and meter.state == "active"
            )[:1]
            unit.meter_count = len(meters)
            unit.primary_meter_id = primary
            unit.primary_meter_type = primary.meter_type if primary else False
            unit.primary_meter_value = primary.current_value if primary else 0.0
            unit.primary_meter_lifetime_value = primary.current_effective_value if primary else 0.0
            unit.primary_meter_date = primary.current_date if primary else False

    def _prepare_meter_bridge_payload(self):
        """Preserved active original contract, now backed by the authoritative meter owner."""
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tracker_enabled": self.tracker_enabled,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "current_start_datetime": self.current_start_datetime,
            "current_duration_hours": self.current_duration_hours,
            "current_duration_days": self.current_duration_days,
            "history_count": self.history_count,
            "primary_meter_id": self.primary_meter_id.id if self.primary_meter_id else False,
            "primary_meter_type": self.primary_meter_type,
            "primary_meter_value": self.primary_meter_value,
            "primary_meter_lifetime_value": self.primary_meter_lifetime_value,
            "primary_meter_date": self.primary_meter_date,
        }

    def action_open_meters(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Meters"),
            "res_model": "fleetone.vehicle.meter",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.vehicle_id.id)],
            "context": {"default_vehicle_id": self.vehicle_id.id},
        }

    def action_record_meter_reading(self):
        self.ensure_one()
        if not self.primary_meter_id:
            return self.vehicle_id.action_create_primary_meter()
        return self.primary_meter_id.action_record_reading()

