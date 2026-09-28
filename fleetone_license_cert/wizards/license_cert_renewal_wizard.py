# -*- coding: utf-8 -*-
"""Controlled renewal capture for Driver Licenses and Certifications."""

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetOneLicenseCertRenewalWizard(models.TransientModel):
    _name = "fleetone.license.cert.renewal.wizard"
    _description = "FleetOne License / Certification Renewal"

    record_model = fields.Selection(
        [
            ("fleetone.driver.license", "Driver License"),
            ("fleetone.driver.certification", "Driver Certification"),
        ],
        required=True,
        readonly=True,
    )
    license_id = fields.Many2one("fleetone.driver.license", ondelete="cascade")
    certification_id = fields.Many2one("fleetone.driver.certification", ondelete="cascade")
    current_reference = fields.Char(readonly=True)
    new_reference = fields.Char(string="New Reference / Number")
    issue_date = fields.Date(required=True, default=fields.Date.context_today)
    effective_date = fields.Date(required=True, default=fields.Date.context_today)
    expiry_date = fields.Date(string="New Expiry Date")
    reason = fields.Text(required=True, string="Renewal Reason / Evidence")

    @api.constrains("issue_date", "effective_date", "expiry_date")
    def _check_dates(self):
        for wizard in self:
            if wizard.expiry_date and wizard.expiry_date < wizard.issue_date:
                raise ValidationError(_("New Expiry Date cannot be earlier than Issue Date."))
            if wizard.expiry_date and wizard.expiry_date < wizard.effective_date:
                raise ValidationError(_("New Expiry Date cannot be earlier than Effective Date."))

    def _get_target_record(self):
        self.ensure_one()
        if self.record_model == "fleetone.driver.license":
            return self.license_id
        return self.certification_id

    def action_confirm(self):
        self.ensure_one()
        record = self._get_target_record()
        if not record:
            raise ValidationError(_("The license/certification record to renew is missing."))
        if not (self.reason or "").strip():
            raise ValidationError(_("Renewal Reason / Evidence is required."))

        record._lc_require_officer()
        if self.new_reference:
            record.write({"reference": self.new_reference.strip()})
        record.action_renew_record(
            expiry_date=self.expiry_date,
            issue_date=self.issue_date,
            effective_date=self.effective_date,
            reason=self.reason.strip(),
        )
        return {"type": "ir.actions.act_window_close"}

