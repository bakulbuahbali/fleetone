# -*- coding: utf-8 -*-
"""Capture Tracker transfer snapshots into Meter evidence without reverse dependencies."""

from odoo import fields, models, _


class FleetOneTransferUnitWizard(models.TransientModel):
    _inherit = "fleetone.transfer.unit.wizard"

    meter_bridge_mode = fields.Selection(
        related="company_id.fleetone_meter_tracker_transfer_mode",
        string="Meter Bridge Mode",
        readonly=True,
    )

    def action_confirm_transfer(self):
        self.ensure_one()
        if self.result_history_id:
            return super().action_confirm_transfer()
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                            ("fleetone.tracker.unit.transfer", self.tracker_unit_id.id))
        self.invalidate_recordset()
        if self.result_history_id:
            return super().action_confirm_transfer()
        previous_history = self.env["fleetone.tracker.history"].search([
            ("tracker_unit_id", "=", self.tracker_unit_id.id),
            ("state", "=", "open"),
        ], order="start_datetime desc, id desc", limit=1)

        result = super().action_confirm_transfer()

        if (
            previous_history
            and self.meter_value > 0
            and self.meter_bridge_mode in ("draft", "post")
            and previous_history.state == "closed"
            and not previous_history.meter_reading_id
        ):
            meter = self.env["fleetone.vehicle.meter"].search([
                ("vehicle_id", "=", self.vehicle_id.id),
                ("is_primary", "=", True),
                ("active", "=", True),
                ("state", "=", "active"),
            ], limit=1)
            if meter:
                reading = self.env["fleetone.vehicle.meter.line"].create({
                    "meter_id": meter.id,
                    "date": self.transfer_datetime,
                    "value": self.meter_value,
                    "source": "tracker",
                    "reference": self.transfer_reference or previous_history.code,
                    "tracker_history_id": previous_history.id,
                    "note": _("Created from FleetOne Tracker Transfer Unit."),
                })
                if self.meter_bridge_mode == "post":
                    reading.action_post()
                previous_history.write({
                    "meter_reading_id": reading.id,
                    "meter_log_reference": reading.display_name,
                })
                previous_history.action_validate_meter_bridge()
            else:
                previous_history.write({
                    "meter_validation_state": "warning",
                    "meter_validation_note": _(
                        "Tracker transfer completed, but the Unit has no active primary Meter."
                    ),
                })
        return result

