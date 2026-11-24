# -*- coding: utf-8 -*-
"""Read the combined register once; delegated License/Permit rows are not doubled."""
from datetime import timedelta
from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


class UnitExpiryReport(models.TransientModel):
    _name = "fleetone.unit.expiry.report"
    _description = "Unit License and Permit Expiration Report"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit (optional)")
    document_type = fields.Selection([("all", "All Licenses and Permits"),
        ("license", "Licenses"), ("permit", "Permits")], default="all", required=True)
    as_of_date = fields.Date(required=True, default=fields.Date.context_today)
    warning_days = fields.Integer(default=30, required=True)
    expiry_scope = fields.Selection([("both", "Expired and Expiring Soon"),
        ("expired", "All Already Expired"), ("expiring", "Expiring Soon"),
        ("range", "Expiry Date within Date Range")], required=True, default="both")
    date_from = fields.Date()
    date_to = fields.Date()
    include_archived = fields.Boolean(default=False)
    document_ids = fields.Many2many("fleetone.unit.license", compute="_compute_documents", string="Matching Documents")
    result_count = fields.Integer(compute="_compute_documents")

    def _report_domain(self):
        self.ensure_one()
        if self.company_id not in self.env.companies:
            raise AccessError(_("Select one of your allowed companies."))
        if not self.as_of_date or not 0 <= self.warning_days <= 3650:
            raise ValidationError(_("Select an As Of Date and a warning window from 0 to 3650 days."))
        domain = [("company_id", "=", self.company_id.id), ("expiry_date", "!=", False), ("state", "!=", "cancel")]
        if self.vehicle_id:
            domain.append(("vehicle_id", "=", self.vehicle_id.id))
        if self.document_type != "all":
            domain.append(("document_type", "=", self.document_type))
        if self.expiry_scope == "range":
            if not self.date_from or not self.date_to or self.date_from > self.date_to:
                raise ValidationError(_("Select a valid Expiry Date range."))
            domain.extend([("expiry_date", ">=", self.date_from), ("expiry_date", "<=", self.date_to)])
        elif self.expiry_scope == "expired":
            # No lower bound: include credentials expired years ago.
            domain.append(("expiry_date", "<", self.as_of_date))
        else:
            domain.append(("expiry_date", "<=", self.as_of_date + timedelta(days=self.warning_days)))
            if self.expiry_scope == "expiring":
                domain.append(("expiry_date", ">=", self.as_of_date))
        return domain

    def _records_for_report(self):
        self.ensure_one()
        self.check_access("read")
        return self.env["fleetone.unit.license"].with_context(active_test=not self.include_archived).search(
            self._report_domain(), order="expiry_date, vehicle_id, id")

    @api.depends("company_id", "vehicle_id", "document_type", "as_of_date", "warning_days",
                 "expiry_scope", "date_from", "date_to", "include_archived")
    @api.depends_context("uid", "allowed_company_ids")
    def _compute_documents(self):
        for wizard in self:
            if wizard.expiry_scope == "range" and (not wizard.date_from or not wizard.date_to):
                documents = self.env["fleetone.unit.license"]
            else:
                documents = wizard._records_for_report()
            wizard.document_ids = documents
            wizard.result_count = len(documents)

    def action_preview(self):
        self.ensure_one()
        records = self._records_for_report()
        return {"type": "ir.actions.act_window", "name": _("Unit Expiration Report"),
                "res_model": "fleetone.unit.license", "view_mode": "list,form",
                "domain": [("id", "in", records.ids)], "context": {"create": False, "active_test": not self.include_archived}}

    def action_print(self):
        self.ensure_one()
        self._report_domain()
        return self.env.ref("fleetone_license.action_report_unit_expiry").report_action(self)

    def _days_remaining(self, record):
        return (record.expiry_date - self.as_of_date).days

    def _status_label(self, record):
        days = self._days_remaining(record)
        if days < 0:
            return _("Expired")
        return _("Expiring Soon") if days <= self.warning_days else _("Valid")
