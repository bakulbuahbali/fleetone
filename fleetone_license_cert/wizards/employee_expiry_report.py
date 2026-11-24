# -*- coding: utf-8 -*-
"""Date-driven report over the three existing credential owners, without sudo."""
from datetime import timedelta
from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError

_REPORT_TOKEN = object()
_SOURCE_MODELS = (
    ("license", "fleetone.driver.license"),
    ("certification", "fleetone.driver.certification"),
    ("medical", "fleetone.driver.medical"),
)


class EmployeeExpiryReport(models.TransientModel):
    _name = "fleetone.employee.expiry.report"
    _description = "Employee License, Certification and Medical Expiration Report"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    as_of_date = fields.Date(required=True, default=fields.Date.context_today)
    warning_days = fields.Integer(default=30, required=True)
    expiry_scope = fields.Selection([
        ("both", "Expired and Expiring Soon"),
        ("expired", "Already Expired"),
        ("expiring", "Expiring Soon"),
    ], required=True, default="both")
    employee_id = fields.Many2one("hr.employee", string="Employee (optional)")
    include_archived = fields.Boolean(default=False)
    line_ids = fields.One2many("fleetone.employee.expiry.report.line", "wizard_id", readonly=True)
    result_count = fields.Integer(compute="_compute_result_count")

    @api.depends("line_ids")
    def _compute_result_count(self):
        for wizard in self:
            wizard.result_count = len(wizard.line_ids)

    def _expiry_domain(self):
        self.ensure_one()
        if not self.as_of_date or not 0 <= self.warning_days <= 3650:
            raise ValidationError(_("Select an As Of Date and a warning window between 0 and 3650 days."))
        if self.company_id not in self.env.companies:
            raise AccessError(_("Select one of your allowed companies."))
        domain = [("company_id", "=", self.company_id.id), ("expiry_date", "!=", False)]
        if self.expiry_scope == "expired":
            domain.append(("expiry_date", "<", self.as_of_date))
        else:
            domain.append(("expiry_date", "<=", self.as_of_date + timedelta(days=self.warning_days)))
            if self.expiry_scope == "expiring":
                domain.append(("expiry_date", ">=", self.as_of_date))
        if self.employee_id:
            domain.append(("employee_id", "=", self.employee_id.id))
        return domain

    def action_generate(self):
        self.ensure_one()
        self.check_access("write")
        domain = self._expiry_domain()
        values = []
        for kind, model_name in _SOURCE_MODELS:
            Model = self.env[model_name].with_context(active_test=not self.include_archived)
            # No stored expiry-status filter: evaluate dates even before daily cron.
            for record in Model.search(domain, order="expiry_date, id"):
                if kind != "medical" and record.state == "cancel":
                    continue
                expiry = record.expiry_date
                days = (expiry - self.as_of_date).days
                values.append({
                    "wizard_id": self.id,
                    "credential_kind": kind,
                    "source_model": model_name, "source_res_id": record.id,
                    "employee_name": record.employee_id.name,
                    "credential_name": record.display_name,
                    "reference": record.reference or False,
                    "expiry_date": expiry, "days_remaining": days,
                    "expiry_status": "expired" if days < 0 else "expiring",
                })
        Line = self.env["fleetone.employee.expiry.report.line"].with_context(_expiry_report_token=_REPORT_TOKEN)
        self.line_ids.with_context(_expiry_report_token=_REPORT_TOKEN).unlink()
        if values:
            Line.create(values)
        return {
            "type": "ir.actions.act_window", "name": _("Employee Expiration Report"),
            "res_model": self._name, "res_id": self.id, "view_mode": "form", "target": "new",
        }

    def write(self, vals):
        if "line_ids" in vals:
            raise AccessError(_("Report results are generated from source records."))
        result = super().write(vals)
        if {"company_id", "as_of_date", "warning_days", "expiry_scope", "employee_id", "include_archived"}.intersection(vals):
            self.line_ids.with_context(_expiry_report_token=_REPORT_TOKEN).unlink()
        return result

    def action_print(self):
        self.ensure_one()
        self.action_generate()
        return self.env.ref("fleetone_license_cert.action_employee_expiry_report").report_action(self)


class EmployeeExpiryReportLine(models.TransientModel):
    _name = "fleetone.employee.expiry.report.line"
    _description = "Employee Expiration Report Result"
    _order = "expiry_date, employee_name, credential_kind, id"

    wizard_id = fields.Many2one("fleetone.employee.expiry.report", required=True, ondelete="cascade")
    credential_kind = fields.Selection([
        ("license", "License"), ("certification", "Certification"), ("medical", "Medical / Screening")], readonly=True)
    source_model = fields.Char(readonly=True)
    source_res_id = fields.Integer(readonly=True)
    employee_name = fields.Char(readonly=True)
    credential_name = fields.Char(readonly=True)
    reference = fields.Char(readonly=True)
    expiry_date = fields.Date(readonly=True)
    days_remaining = fields.Integer(readonly=True)
    expiry_status = fields.Selection([("expired", "Expired"), ("expiring", "Expiring Soon")], readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_expiry_report_token") is not _REPORT_TOKEN:
            raise AccessError(_("Report results can only be generated from source records."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Report results are read-only. Regenerate the report."))

    def unlink(self):
        if not self.env.su and self.env.context.get("_expiry_report_token") is not _REPORT_TOKEN:
            raise AccessError(_("Report results can only be cleared by the report generator."))
        return super().unlink()

    def action_open_source(self):
        self.ensure_one()
        self.check_access("read")
        if self.source_model not in {name for _kind, name in _SOURCE_MODELS}:
            raise ValidationError(_("Unsupported credential source."))
        record = self.env[self.source_model].browse(self.source_res_id).exists()
        if not record:
            raise ValidationError(_("The source credential no longer exists."))
        record.check_access("read")
        return {"type": "ir.actions.act_window", "name": _("Source Credential"),
                "res_model": self.source_model, "res_id": record.id, "view_mode": "form", "target": "current"}
