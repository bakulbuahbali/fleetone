
# -*- coding: utf-8 -*-
# Preserved from the active FleetOne Transfer baseline.
# This is a compatibility bridge only. Inventory Transfer never changes Unit
# Tracker location automatically; fleetone_tracker remains owner of Transfer Unit.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetoneTrackerHistory(models.Model):
    _inherit = "fleetone.tracker.history"

    transfer_bridge_enabled = fields.Boolean(
        string="Transfer Bridge Enabled",
        default=True,
        help="Enable safe preparation for linking tracker history to a formal transfer document when explicitly required.",
    )
    transfer_bridge_state = fields.Selection(
        selection=[
            ("pending", "Pending"),
            ("prepared", "Prepared"),
            ("linked", "Linked"),
            ("closed_out", "Closed Out"),
            ("error", "Error"),
        ],
        string="Transfer Bridge State",
        default="pending",
        copy=False,
        tracking=True,
    )
    transfer_document_reference = fields.Char(
        string="Transfer Document Reference",
        copy=False,
        help="Owning-addon reference. Inventory transfers do not imply a Unit Tracker movement.",
    )
    transfer_document_model = fields.Char(
        string="Transfer Document Model",
        copy=False,
        help="Owning-addon document model name.",
    )
    transfer_closeout_note = fields.Text(string="Transfer Closeout Note", copy=False)

    def _prepare_transfer_bridge_payload(self):
        self.ensure_one()
        return {
            "history_id": self.id,
            "history_code": self.code,
            "company_id": self.company_id.id,
            "tracker_unit_id": self.tracker_unit_id.id,
            "source_location_id": self.source_location_id.id or False,
            "source_location_code": self.source_location_code,
            "source_location_name": self.source_location_name,
            "location_id": self.location_id.id,
            "location_code": self.location_code,
            "location_name": self.location_name,
            "start_datetime": self.start_datetime.isoformat() if self.start_datetime else False,
            "end_datetime": self.end_datetime.isoformat() if self.end_datetime else False,
            "close_reason": self.close_reason,
            "transfer_reference": self.transfer_reference,
            "state": self.state,
        }

    def action_prepare_transfer_bridge(self):
        for record in self:
            if not record.transfer_bridge_enabled:
                record.transfer_bridge_state = "pending"
                record.transfer_closeout_note = _("Transfer bridge is disabled.")
                continue
            if not record.location_id:
                record.transfer_bridge_state = "error"
                record.transfer_closeout_note = _("Target location is required before preparing transfer bridge.")
                continue
            if record.state == "open":
                record.transfer_bridge_state = "prepared"
                record.transfer_closeout_note = _("History is open. Transfer bridge is prepared and waiting for closeout.")
                continue
            if record.state == "closed" and record.close_reason == "transfer":
                record.transfer_bridge_state = "closed_out"
                record.transfer_closeout_note = _("Transfer history has been closed and is ready for formal document linkage.")
                continue
            record.transfer_bridge_state = "prepared"
            record.transfer_closeout_note = _("Transfer bridge prepared, but close reason is not marked as transfer.")
        return True

    def action_mark_transfer_linked(self, reference=False, model_name=False):
        for record in self:
            vals = {
                "transfer_bridge_state": "linked",
                "transfer_closeout_note": _("Transfer bridge linked to owning transfer document."),
            }
            if reference:
                vals["transfer_document_reference"] = reference
            if model_name:
                vals["transfer_document_model"] = model_name
            record.write(vals)
        return True

    @api.constrains("transfer_bridge_enabled", "transfer_document_model")
    def _check_transfer_bridge_model(self):
        for record in self:
            if record.transfer_document_model and "." not in record.transfer_document_model:
                raise ValidationError(
                    _("Transfer Document Model should use technical model format, for example 'fleetone.inventory.transfer'.")
                )

