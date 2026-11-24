# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


_TRANSFER_RESULT_TOKEN = object()


class FleetOneTransferUnitWizard(models.TransientModel):
    _name = "fleetone.transfer.unit.wizard"
    _description = "FleetOne Transfer Unit"

    tracker_unit_id = fields.Many2one(
        "fleetone.tracker.unit", required=True, readonly=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", related="tracker_unit_id.vehicle_id", readonly=True,
    )
    company_id = fields.Many2one(
        "res.company", related="tracker_unit_id.company_id", readonly=True,
    )
    current_location_id = fields.Many2one(
        "fleetone.tracker.location",
        related="tracker_unit_id.current_location_id",
        readonly=True,
    )
    target_location_id = fields.Many2one(
        "fleetone.tracker.location",
        required=True,
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
    )
    transfer_datetime = fields.Datetime(
        required=True, default=lambda self: fields.Datetime.now(),
    )
    meter_value = fields.Float(
        string="Meter Snapshot",
        digits=(16, 4),
        help=(
            "Optional odometer/hour-meter snapshot captured for the transfer. "
            "This is evidence only; authoritative meter history belongs to fleetone_meter."
        ),
    )
    transfer_reference = fields.Char()
    note = fields.Text(required=True)
    close_reason = fields.Selection(
        [("transfer", "Transfer"), ("return", "Return"), ("repair", "Repair / Service"), ("other", "Other")],
        default="transfer", required=True,
    )

    result_history_id = fields.Many2one("fleetone.tracker.history", readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        if any("result_history_id" in vals for vals in vals_list):
            raise UserError(_("Transfer result identity is workflow-controlled."))
        return super().create(vals_list)

    def write(self, vals):
        if "result_history_id" in vals and self.env.context.get("_tracker_transfer_result_token") is not _TRANSFER_RESULT_TOKEN:
            raise UserError(_("Transfer result identity is workflow-controlled."))
        if self.filtered("result_history_id") and set(vals) - {"result_history_id"}:
            raise UserError(_("This Transfer wizard has already completed. Create a new transfer for a different movement."))
        return super().write(vals)

    @api.constrains("meter_value")
    def _check_meter_value(self):
        for wizard in self:
            if wizard.meter_value < 0:
                raise ValidationError(_("Meter Snapshot cannot be negative."))

    def _check_tracker_operation_access(self):
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_user")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("You do not have permission to transfer FleetOne tracker units."))

    def action_confirm_transfer(self):
        self.ensure_one()
        self._check_tracker_operation_access()
        self.check_access("write")
        self.tracker_unit_id.check_access("read")
        self.target_location_id.check_access("read")
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                            ("fleetone.tracker.unit.transfer", self.tracker_unit_id.id))
        self.invalidate_recordset()
        self.tracker_unit_id.invalidate_recordset()
        if self.result_history_id:
            return {"type": "ir.actions.act_window", "name": _("Tracker Unit"),
                    "res_model": "fleetone.tracker.unit", "view_mode": "form", "res_id": self.tracker_unit_id.id}
        if not self.env.su and self.company_id not in self.env.companies:
            raise UserError(_("Transfer company is outside your allowed companies."))

        unit = self.tracker_unit_id
        target = self.target_location_id
        company = unit.company_id

        if not unit.tracker_enabled or unit.status in ("hold", "retired"):
            raise UserError(_("This Tracker Unit is not available for transfer."))
        if not target.active:
            raise UserError(_("The target Tracker Location is inactive."))
        if target.company_id != company:
            raise ValidationError(_("Tracker Unit and target location must belong to the same company."))
        if (
            unit.current_location_id == target
            and not company.fleetone_tracker_allow_same_location_transfer
        ):
            raise UserError(_("The target location is already the current location."))
        if company.fleetone_tracker_require_meter_on_transfer and not self.meter_value:
            raise ValidationError(_("A meter snapshot is required by company Tracker settings."))

        history_model = self.env["fleetone.tracker.history"]
        open_history = history_model.search([
            ("tracker_unit_id", "=", unit.id),
            ("state", "=", "open"),
            ("active", "=", True),
        ], order="start_datetime desc, id desc", limit=1)

        if open_history:
            if self.transfer_datetime < open_history.start_datetime:
                raise ValidationError(
                    _("Transfer Datetime cannot precede the current location Start Datetime.")
                )
            open_history.action_close_history(
                end_datetime=self.transfer_datetime,
                close_reason=self.close_reason,
                end_meter_value=self.meter_value,
            )

        history_vals = {
            "tracker_unit_id": unit.id,
            "company_id": company.id,
            "source_location_id": unit.current_location_id.id or False,
            "location_id": target.id,
            "start_datetime": self.transfer_datetime,
            "start_meter_value": self.meter_value or 0.0,
            "transfer_reference": self.transfer_reference,
            "transfer_note": self.note,
            "state": "open",
        }
        new_history = history_model._create_from_transfer(history_vals)

        unit._apply_transfer_snapshot({
            "current_location_id": target.id,
            "current_location_type": target.location_type,
            "current_location_code": target.code,
            "current_location_name": target.name,
            "current_partner_id": target.partner_id.id or False,
            "current_start_datetime": self.transfer_datetime,
            "last_transfer_datetime": self.transfer_datetime,
            "last_transfer_note": self.note,
        })

        # Keep Tracker Master billing summary aligned with the destination's
        # defaults without creating an accounting transaction.
        unit._apply_transfer_billing_snapshot({
            "billing_enabled": target.default_billing_enabled,
            "billing_cycle": target.default_billing_cycle,
            "billing_rate": target.default_billing_rate,
            "billing_minimum_amount": target.default_minimum_amount,
        })

        if company.fleetone_tracker_auto_apply_rate:
            new_history.action_apply_tracker_rate()

        unit.message_post(
            body=_("Transferred to %s at %s.") % (
                target.display_name,
                fields.Datetime.to_string(self.transfer_datetime),
            )
        )
        if unit.vehicle_id:
            unit.vehicle_id.message_post(
                body=_("FleetOne Tracker transfer: %s.") % target.display_name
            )

        self.with_context(_tracker_transfer_result_token=_TRANSFER_RESULT_TOKEN).write({"result_history_id": new_history.id})
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Unit"),
            "res_model": "fleetone.tracker.unit",
            "view_mode": "form",
            "res_id": unit.id,
            "target": "current",
        }

