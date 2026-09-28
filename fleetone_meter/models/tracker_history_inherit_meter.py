# -*- coding: utf-8 -*-
"""Complete the active Tracker-to-Meter bridge in the named owner addon."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetoneTrackerHistory(models.Model):
    _inherit = "fleetone.tracker.history"

    # These five fields are preserved from the active original fleetone_meter source.
    meter_bridge_enabled = fields.Boolean(
        string="Meter Bridge Enabled",
        default=True,
        help="Enable the authoritative bridge between tracker history and FleetOne Meter.",
    )
    meter_validation_state = fields.Selection(
        selection=[
            ("pending", "Pending"),
            ("validated", "Validated"),
            ("warning", "Warning"),
            ("error", "Error"),
        ],
        string="Meter Validation State",
        default="pending",
        copy=False,
        tracking=True,
        index=True,
    )
    meter_validation_note = fields.Text(string="Meter Validation Note", copy=False)
    meter_log_reference = fields.Char(string="Meter Log Reference", copy=False, index=True)
    meter_delta_variance = fields.Float(string="Meter Delta Variance", digits=(16, 4), copy=False)

    meter_reading_id = fields.Many2one(
        "fleetone.vehicle.meter.line",
        string="Authoritative Meter Reading",
        copy=False,
        readonly=True,
        ondelete="set null",
        index=True,
    )

    def _require_meter_user(self):
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_user"):
            raise AccessError(_("FleetOne Meter User access is required."))
        return True

    def _prepare_meter_bridge_payload(self):
        self.ensure_one()
        return {
            "history_id": self.id,
            "history_code": self.code,
            "company_id": self.company_id.id,
            "tracker_unit_id": self.tracker_unit_id.id,
            "location_id": self.location_id.id,
            "start_datetime": self.start_datetime.isoformat() if self.start_datetime else False,
            "end_datetime": self.end_datetime.isoformat() if self.end_datetime else False,
            "start_meter_value": self.start_meter_value,
            "end_meter_value": self.end_meter_value,
            "meter_difference": self.meter_difference,
            "state": self.state,
            "meter_reading_id": self.meter_reading_id.id if self.meter_reading_id else False,
        }

    @api.constrains("meter_validation_state", "meter_delta_variance")
    def _check_meter_bridge_values(self):
        for record in self:
            if record.meter_delta_variance != record.meter_delta_variance:
                raise ValidationError(_("Meter Delta Variance must be a finite number."))

    def action_validate_meter_bridge(self):
        self._require_meter_user()
        for record in self:
            state = "pending"
            note = _("Tracker History is waiting for a closed interval or meter evidence.")
            variance = 0.0

            if not record.meter_bridge_enabled:
                note = _("Meter bridge is disabled for this Tracker History.")
            elif record.start_meter_value < 0 or record.end_meter_value < 0:
                state = "error"
                note = _("Tracker meter snapshots cannot be negative.")
            elif record.state == "open" or not record.end_datetime:
                state = "pending"
                note = _("Close the Tracker History before validating its complete meter interval.")
            elif record.end_meter_value < record.start_meter_value:
                state = "error"
                note = _("Tracker end meter is lower than the start meter.")
            else:
                meter = record.tracker_unit_id.primary_meter_id
                if not meter:
                    state = "warning"
                    note = _("The Unit has no active primary FleetOne Meter.")
                elif record.meter_reading_id:
                    expected_delta = record.meter_difference or 0.0
                    reading_delta = record.meter_reading_id.delta or 0.0
                    variance = reading_delta - expected_delta
                    threshold = record.company_id.fleetone_meter_tracker_variance_warning or 0.0
                    if threshold and abs(variance) > threshold:
                        state = "warning"
                        note = _(
                            "Tracker interval delta and authoritative Meter delta differ by %.4f."
                        ) % variance
                    else:
                        state = "validated"
                        note = _("Tracker history is linked to authoritative Meter evidence.")
                else:
                    previous = self.env["fleetone.vehicle.meter.line"].search([
                        ("meter_id", "=", meter.id),
                        ("state", "=", "posted"),
                        ("date", "<=", record.end_datetime),
                    ], order="date desc, id desc", limit=1)
                    if previous and record.end_meter_value < previous.value:
                        state = "error"
                        note = _("Tracker end snapshot is below the latest authoritative Meter Reading.")
                    else:
                        state = "warning"
                        note = _("Tracker interval is valid but has not yet been linked to a Meter Reading.")

            record.write({
                "meter_validation_state": state,
                "meter_validation_note": note,
                "meter_delta_variance": variance,
            })
        return True

    def action_create_meter_reading_from_tracker(self):
        self.ensure_one()
        self._require_meter_user()
        if self.state != "closed" or not self.end_datetime:
            raise UserError(_("Only a closed Tracker History can create a closing Meter Reading."))
        if self.meter_reading_id:
            return self.meter_reading_id.action_open_record()

        meter = self.tracker_unit_id.primary_meter_id
        if not meter:
            raise UserError(_("The Tracker Unit has no active primary Meter."))

        reading = self.env["fleetone.vehicle.meter.line"].create({
            "meter_id": meter.id,
            "date": self.end_datetime,
            "value": self.end_meter_value,
            "source": "tracker",
            "reference": self.transfer_reference or self.code,
            "tracker_history_id": self.id,
            "note": _("Closing snapshot imported from Tracker History %s.") % self.display_name,
        })
        self.write({
            "meter_reading_id": reading.id,
            "meter_log_reference": reading.display_name,
        })
        return reading.action_open_record()

    def action_open_meter_reading(self):
        self.ensure_one()
        return self.meter_reading_id.action_open_record() if self.meter_reading_id else True

