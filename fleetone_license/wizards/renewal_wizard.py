# -*- coding: utf-8 -*-
"""Controlled renewal transaction for Unit License / Permit."""

from odoo import _, fields, models
from odoo.exceptions import ValidationError


class FleetoneVehicleDocumentRenewalWizard(models.TransientModel):
    _name = "fleetone.vehicle.document.renewal.wizard"
    _description = "Renew FleetOne Vehicle License / Permit"

    unit_license_id = fields.Many2one(
        "fleetone.unit.license",
        string="Unit Document",
        required=True,
        readonly=True,
    )
    issue_date = fields.Date(
        string="Renewal / Issue Date",
        required=True,
        default=fields.Date.context_today,
    )
    effective_date = fields.Date(
        string="Effective Date",
        required=True,
        default=fields.Date.context_today,
    )
    expiry_date = fields.Date(string="New Expiry Date")
    new_number = fields.Char(string="New License / Permit Number")
    amount = fields.Monetary(string="Renewal Amount", currency_field="currency_id")
    currency_id = fields.Many2one(
        "res.currency",
        related="unit_license_id.currency_id",
        readonly=True,
    )
    document_received = fields.Boolean(string="Original Document Received")
    reason = fields.Char(
        string="Renewal Reason / Note",
        required=True,
        help="Business reason retained in the lifecycle audit trail.",
    )

    def action_apply(self):
        self.ensure_one()
        record = self.unit_license_id
        record._vl_require_officer()

        if self.expiry_date and self.expiry_date < self.effective_date:
            raise ValidationError(_("New Expiry Date cannot be earlier than Effective Date."))

        values = {
            "renewal_date": self.issue_date,
            "amount": self.amount,
        }
        if self.new_number:
            values["license_number"] = self.new_number.strip()

        record.write(values)
        record.action_renew_record(
            expiry_date=self.expiry_date,
            issue_date=self.issue_date,
            effective_date=self.effective_date,
            reason=self.reason,
        )

        specialized = (
            self.env["fleetone.vehicle.license"].search(
                [("unit_license_id", "=", record.id)], limit=1
            )
            or self.env["fleetone.permit"].search(
                [("unit_license_id", "=", record.id)], limit=1
            )
        )
        if specialized and self.document_received and "document_received" in specialized._fields:
            specialized.write({
                "document_received": True,
                "document_received_date": fields.Date.context_today(self),
            })

        return {"type": "ir.actions.act_window_close"}

