# -*- coding: utf-8 -*-
"""FleetWise-style Create New Meter workflow with atomic continuity."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError


class FleetOneCreateNewMeterWizard(models.TransientModel):
    _name = "fleetone.wiz.create.new.meter"
    _description = "FleetOne Create New Meter"

    # Exact predecessor handoff fields are preserved from fleetone_vehicle.
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, readonly=True)
    meter_id = fields.Many2one("fleetone.vehicle.meter", string="Current Meter", required=True, readonly=True)
    meter_type = fields.Selection(related="meter_id.meter_type", readonly=True)
    uom = fields.Selection(related="meter_id.uom", readonly=True)
    close_old_date = fields.Datetime(required=True, default=fields.Datetime.now)
    close_old_value = fields.Float(required=True, digits=(16, 4))
    new_meter_name = fields.Char(required=True)
    new_device_serial = fields.Char()
    start_new_date = fields.Datetime(required=True, default=fields.Datetime.now)
    start_new_value = fields.Float(required=True, digits=(16, 4), default=0.0)
    new_is_primary = fields.Boolean(default=True)
    new_sync_to_fleet_odometer = fields.Boolean(default=True)
    copy_recent_readings = fields.Boolean(
        default=False,
        help="Copy up to five old readings as VOID reference-only rows on the new Meter.",
    )
    carry_pm_schedules = fields.Boolean(
        default=True,
        help=(
            "Records the intention to preserve PM continuity. The actual PM schedule owner is "
            "the later fleetone_pm addon and is not executed here."
        ),
    )
    note = fields.Text(required=True)

    new_lifetime_offset = fields.Float(
        string="Calculated Continuity Offset", compute="_compute_new_lifetime_offset", digits=(16, 4),
    )

    @api.depends("meter_id", "close_old_value", "start_new_value")
    def _compute_new_lifetime_offset(self):
        for wizard in self:
            old_offset = wizard.meter_id.reading_offset if wizard.meter_id else 0.0
            wizard.new_lifetime_offset = (
                wizard.close_old_value + old_offset - wizard.start_new_value
            )

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        meter = self.env["fleetone.vehicle.meter"].browse(
            self.env.context.get("default_meter_id") or values.get("meter_id")
        ).exists()
        if meter:
            values.update({
                "vehicle_id": meter.vehicle_id.id,
                "meter_id": meter.id,
                "close_old_date": fields.Datetime.now(),
                "close_old_value": meter.current_value,
                "new_meter_name": _("%s Replacement") % meter.name,
                "start_new_date": fields.Datetime.now(),
                "new_is_primary": meter.is_primary,
                "new_sync_to_fleet_odometer": meter.sync_to_fleet_odometer,
            })
        return values

    def _validate_cutover(self):
        self.ensure_one()
        if not self.env.su and not self.env.user.has_group("fleetone_meter.group_fleetone_meter_manager"):
            raise AccessError(_("FleetOne Meter Manager access is required to replace a Meter."))
        if self.meter_id.vehicle_id != self.vehicle_id:
            raise ValidationError(_("Current Meter and Unit do not match."))
        if not self.meter_id.active or self.meter_id.state != "active":
            raise UserError(_("Only an active Meter can be replaced."))
        if self.meter_id.replacement_count:
            raise UserError(_("This Meter already has replacement evidence."))
        if self.close_old_value < 0 or self.start_new_value < 0:
            raise ValidationError(_("Meter readings cannot be negative."))
        if self.close_old_value < self.meter_id.current_value:
            raise ValidationError(_(
                "Closing reading cannot be lower than the current physical reading %.4f."
            ) % self.meter_id.current_value)
        if self.meter_id.current_date and self.close_old_date < self.meter_id.current_date:
            raise ValidationError(_("Closing date cannot precede the latest Posted reading."))
        if self.start_new_date < self.close_old_date:
            raise ValidationError(_("New Meter installation date cannot precede the old Meter closing date."))
        if not (self.new_meter_name or "").strip():
            raise ValidationError(_("New Meter Name is required."))
        return True

    def action_confirm(self):
        self.ensure_one()
        self.meter_id._lock_for_operation()
        self._validate_cutover()

        old_meter = self.meter_id
        reading_model = self.env["fleetone.vehicle.meter.line"]

        # FleetWise requires the old meter to be closed before Create New Meter.
        # Recording the final closing reading first makes the replacement atomic:
        # any later error rolls the entire transaction back.
        closing_reading = reading_model.create({
            "meter_id": old_meter.id,
            "date": self.close_old_date,
            "value": self.close_old_value,
            "source": "replacement",
            "reference": _("Meter replacement close: %s") % old_meter.display_name,
            "note": self.note,
        })
        closing_reading.action_post()
        old_lifetime = closing_reading.effective_value
        new_offset = old_lifetime - self.start_new_value

        was_primary = old_meter.is_primary
        old_meter._internal_write({
            "is_primary": False,
            "state": "replaced",
            "active": False,
            "device_remove_date": fields.Datetime.to_datetime(self.close_old_date).date(),
        })

        new_meter = self.env["fleetone.vehicle.meter"].create({
            "vehicle_id": self.vehicle_id.id,
            "name": self.new_meter_name.strip(),
            "meter_type": old_meter.meter_type,
            "uom": old_meter.uom,
            "is_primary": self.new_is_primary if was_primary else self.new_is_primary,
            "device_serial": (self.new_device_serial or "").strip().upper() or False,
            "device_install_date": fields.Datetime.to_datetime(self.start_new_date).date(),
            "reading_offset": new_offset,
            "sync_to_fleet_odometer": self.new_sync_to_fleet_odometer,
            "note": self.note,
        })

        opening_reading = reading_model.create({
            "meter_id": new_meter.id,
            "date": self.start_new_date,
            "value": self.start_new_value,
            "source": "replacement",
            "reference": _("Opening after replacing %s") % old_meter.display_name,
            "note": self.note,
        })
        opening_reading.action_post()

        replacement = self.env["fleetone.meter.replacement"].create({
            "old_meter_id": old_meter.id,
            "new_meter_id": new_meter.id,
            "replacement_date": self.start_new_date,
            "old_close_value": self.close_old_value,
            "old_lifetime_value": old_lifetime,
            "new_start_value": self.start_new_value,
            "new_reading_offset": new_offset,
            "carry_pm_schedules_requested": self.carry_pm_schedules,
            "copy_recent_readings": self.copy_recent_readings,
            "note": self.note,
        })

        if self.copy_recent_readings:
            source_rows = reading_model.search([
                ("meter_id", "=", old_meter.id),
                ("state", "=", "posted"),
                ("id", "!=", closing_reading.id),
            ], order="date desc, id desc", limit=5)
            for source in source_rows.sorted(lambda row: (row.date, row.id)):
                copy_row = reading_model.create({
                    "meter_id": new_meter.id,
                    "date": source.date,
                    "value": source.value,
                    "source": "replacement_copy",
                    "reference": source.reference or source.display_name,
                    "note": _("Reference-only copy from retired Meter %s.") % old_meter.display_name,
                    "copied_from_reading_id": source.id,
                })
                copy_row.action_void()

        new_meter.message_post(
            body=_("Created from Meter replacement %s; continuity offset %.4f.") % (
                replacement.code,
                new_offset,
            )
        )
        return new_meter.action_open_record()

