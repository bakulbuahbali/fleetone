# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneDriverCertification(models.Model):
    _name = "fleetone.driver.certification"
    _description = "Fleet Driver Certification"
    _inherit = ["fleetone.license.cert.mixin"]
    _order = "expiry_date asc, id desc"

    _fleetone_driver_certification_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "Driver certification code must be unique per company.",
    )

    code = fields.Char(
        string="Certification Code",
        required=True,
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
        default=lambda self: _("New"),
        help="Unique technical code generated automatically for the driver certification record.",
    )

    employee_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Employee / Driver",
        required=True,
        tracking=True,
        index=True,
        help="Driver or employee who owns this certification.",
    )

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Related Contact",
        tracking=True,
        help="Optional related contact associated with this certification record.",
    )

    badge_id = fields.Char(
        string="Badge / Employee ID",
        tracking=True,
        index=True,
        help="Internal employee or badge number for operational reference.",
    )

    certification_type_id = fields.Many2one(
        comodel_name="fleetone.certification.type",
        string="Certification Type",
        tracking=True,
        help="Certification type such as medical fit-to-drive, defensive driving, hazmat, drug test, or safety training.",
    )

    certification_category = fields.Selection(
        selection=[
            ("medical", "Medical"),
            ("training", "Training"),
            ("safety", "Safety"),
            ("compliance", "Compliance"),
            ("operational", "Operational"),
            ("other", "Other"),
        ],
        string="Certification Category",
        default="operational",
        tracking=True,
        help="High-level category used for reporting and compliance grouping.",
    )

    certificate_number = fields.Char(
        string="Certificate Number",
        tracking=True,
        index=True,
        help="Official certificate number or exam result number.",
    )

    provider_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Provider / Training Body",
        tracking=True,
        help="Organization, clinic, trainer, school, or institution issuing the certification.",
    )

    trainer_name = fields.Char(
        string="Trainer / Examiner",
        tracking=True,
        help="Trainer, assessor, examiner, or doctor name related to this certification.",
    )

    score = fields.Float(
        string="Score",
        tracking=True,
        help="Result score if the certification is based on an examination or graded training.",
    )

    result_status = fields.Selection(
        selection=[
            ("pass", "Pass"),
            ("fail", "Fail"),
            ("conditional", "Conditional"),
            ("pending", "Pending"),
        ],
        string="Result Status",
        default="pass",
        tracking=True,
        help="Outcome of the certification or assessment.",
    )

    level = fields.Char(
        string="Level",
        tracking=True,
        help="Level or grade of the certification, if applicable.",
    )

    medical_status = fields.Selection(
        selection=[
            ("fit", "Fit"),
            ("fit_with_restriction", "Fit with Restriction"),
            ("temporary_unfit", "Temporary Unfit"),
            ("unfit", "Unfit"),
            ("na", "N/A"),
        ],
        string="Medical Status",
        default="na",
        tracking=True,
        help="Medical assessment result if the certification is medical-related.",
    )

    restriction_notes = fields.Char(
        string="Restrictions",
        tracking=True,
        help="Restrictions, limitations, or special notes attached to this certification.",
    )

    validity_scope = fields.Selection(
        selection=[
            ("person", "Person"),
            ("vehicle_type", "Vehicle Type"),
            ("cargo_type", "Cargo Type"),
            ("site", "Site / Location"),
            ("route", "Route"),
            ("other", "Other"),
        ],
        string="Validity Scope",
        default="person",
        tracking=True,
        help="Operational scope for which this certification is valid.",
    )

    vehicle_type_notes = fields.Char(
        string="Vehicle Type Scope",
        tracking=True,
        help="Vehicle type(s) covered by this certification, if applicable.",
    )

    site_location = fields.Char(
        string="Site / Location",
        tracking=True,
        help="Specific site, location, terminal, mine, or plant covered by this certification.",
    )

    mandatory = fields.Boolean(
        string="Mandatory",
        default=True,
        tracking=True,
        help="Indicates whether this certification is mandatory for the employee's operational role.",
    )

    renewable = fields.Boolean(
        string="Renewable",
        default=True,
        tracking=True,
        help="Indicates whether this certification can or should be renewed periodically.",
    )

    training_required = fields.Boolean(
        string="Training Required",
        default=False,
        tracking=True,
        help="Indicates whether additional training is still required.",
    )

    medical_followup_required = fields.Boolean(
        string="Medical Follow-up Required",
        default=False,
        tracking=True,
        help="Indicates whether follow-up medical action is required.",
    )

    document_received = fields.Boolean(
        string="Document Received",
        default=False,
        tracking=True,
        help="Indicates whether the official certificate document has been received.",
    )

    document_received_date = fields.Date(
        string="Document Received Date",
        tracking=True,
        help="Date when the official certificate document was received.",
    )

    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        required=True,
        default=lambda self: self.env.company.currency_id,
        help="Currency used for certification fee and penalty amounts.",
    )

    certification_fee = fields.Monetary(
        string="Certification Fee",
        currency_field="currency_id",
        tracking=True,
        help="Fee paid for certification, examination, or training.",
    )

    penalty_amount = fields.Monetary(
        string="Penalty Amount",
        currency_field="currency_id",
        tracking=True,
        help="Penalty amount related to non-compliance, no-show, failed follow-up, or administrative issues.",
    )

    last_notification_date = fields.Date(
        string="Last Notification Date",
        tracking=True,
        help="Date when the last reminder or operational notification was sent.",
    )

    compliance_status = fields.Selection(
        selection=[
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
        ],
        string="Compliance Status",
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        tracking=True,
        help="Compliance helper derived from business state, expiry status, and certification outcome.",
    )

    is_overdue_for_renewal = fields.Boolean(
        string="Overdue for Renewal",
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        help="True when the certification is expired or otherwise not operationally valid.",
    )

    is_operationally_valid = fields.Boolean(
        string="Operationally Valid",
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        help="Technical helper indicating whether the employee can be treated as currently valid for this certification.",
    )

    color = fields.Integer(
        string="Color Index",
        compute="_compute_color",
        readonly=True,
        help="Kanban color helper.",
    )

    @api.depends("active", "state", "expiry_status", "result_status", "medical_status")
    def _compute_compliance_status(self):
        for record in self:
            non_compliant = (
                not record.active
                or record.state != "active"
                or record.expiry_status == "expired"
                or record.result_status == "fail"
                or record.medical_status in ("temporary_unfit", "unfit")
            )
            warning = (
                record.expiry_status == "expiring"
                or record.result_status in ("conditional", "pending")
                or record.medical_status == "fit_with_restriction"
            )

            if non_compliant:
                record.compliance_status = "non_compliant"
                record.is_overdue_for_renewal = True
                record.is_operationally_valid = False
            elif warning:
                record.compliance_status = "warning"
                record.is_overdue_for_renewal = False
                record.is_operationally_valid = True
            else:
                record.compliance_status = "compliant"
                record.is_overdue_for_renewal = False
                record.is_operationally_valid = True

    @api.depends("compliance_status")
    def _compute_color(self):
        color_map = {
            "compliant": 10,
            "warning": 3,
            "non_compliant": 1,
        }
        for record in self:
            record.color = color_map.get(record.compliance_status, 0)

    @api.constrains("employee_id", "company_id")
    def _check_employee_company_consistency(self):
        for record in self:
            employee_company = record.employee_id.company_id
            if employee_company and employee_company != record.company_id:
                raise ValidationError(
                    _("The selected employee belongs to a different company than this driver certification record.")
                )

    @api.constrains("certification_fee", "penalty_amount")
    def _check_amounts_non_negative(self):
        for record in self:
            if record.certification_fee < 0:
                raise ValidationError(_("Certification Fee cannot be negative."))
            if record.penalty_amount < 0:
                raise ValidationError(_("Penalty Amount cannot be negative."))

    @api.constrains("document_received", "document_received_date")
    def _check_document_received_consistency(self):
        for record in self:
            if record.document_received_date and not record.document_received:
                raise ValidationError(
                    _("Document Received Date cannot be set when Document Received is not enabled.")
                )

    @api.constrains("score")
    def _check_score(self):
        for record in self:
            if record.score and record.score < 0:
                raise ValidationError(_("Score cannot be negative."))

    @api.constrains("result_status", "renewable")
    def _check_result_and_renewable(self):
        for record in self:
            if record.result_status == "fail" and not record.renewable:
                continue

    @api.model
    def _sanitize_code(self, value):
        value = (value or "").strip().upper()
        value = re.sub(r"[^A-Z0-9]+", "-", value)
        value = re.sub(r"-{2,}", "-", value)
        return value.strip("-")

    @api.model
    def _generate_code(self, vals):
        company = self.env["res.company"].browse(vals.get("company_id")) if vals.get("company_id") else self.env.company
        employee = self.env["hr.employee"].browse(vals.get("employee_id")) if vals.get("employee_id") else self.env["hr.employee"]
        certification_type = (
            self.env["fleetone.certification.type"].browse(vals.get("certification_type_id"))
            if vals.get("certification_type_id")
            else self.env["fleetone.certification.type"]
        )

        company_part = self._sanitize_code(company.name if company else "COMP") or "COMP"
        employee_part = self._sanitize_code(employee.name if employee else "") or "DRIVER"
        type_part = self._sanitize_code(certification_type.name if certification_type else "") or "CERT"

        sequence_code = self.env["ir.sequence"].next_by_code("fleetone.driver.certification") or _("New")
        return "%s/%s/%s/%s" % (company_part, employee_part, type_part, sequence_code)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("company_id"):
                vals["company_id"] = self.env.company.id

            if not vals.get("currency_id"):
                company = self.env["res.company"].browse(vals["company_id"])
                vals["currency_id"] = company.currency_id.id

            if vals.get("code", _("New")) == _("New"):
                vals["code"] = self._generate_code(vals)

            if not vals.get("name"):
                employee_name = ""
                if vals.get("employee_id"):
                    employee = self.env["hr.employee"].browse(vals["employee_id"])
                    employee_name = employee.name or ""

                certification_type_name = ""
                if vals.get("certification_type_id"):
                    certification_type = self.env["fleetone.certification.type"].browse(vals["certification_type_id"])
                    certification_type_name = certification_type.display_name or certification_type.name or ""

                vals["name"] = " / ".join(
                    [part for part in [certification_type_name, employee_name] if part]
                ) or vals["code"]

            if not vals.get("badge_id") and vals.get("employee_id"):
                employee = self.env["hr.employee"].browse(vals["employee_id"])
                employee_badge = getattr(employee, "barcode", False) or getattr(employee, "identification_id", False) or False
                if employee_badge:
                    vals["badge_id"] = employee_badge

        records = super().create(vals_list)
        return records

    def write(self, vals):
        vals = dict(vals)

        if "document_received_date" in vals and vals.get("document_received_date") and "document_received" not in vals:
            vals["document_received"] = True

        result = super().write(vals)
        return result

    def _get_attachment_domain(self):
        self.ensure_one()
        domain = super()._get_attachment_domain()
        if self.employee_id:
            domain = ["|"] + domain + [
                "&",
                ("res_model", "=", "hr.employee"),
                ("res_id", "=", self.employee_id.id),
            ]
        return domain

    def _get_default_renewal_values(self):
        self.ensure_one()
        values = super()._get_default_renewal_values()
        values.update({
            "document_received": False,
            "document_received_date": False,
            "penalty_amount": 0.0,
        })
        return values

    def action_receive_document(self):
        today = fields.Date.context_today(self)
        self.write({
            "document_received": True,
            "document_received_date": today,
        })
        return True

    def action_set_last_notification_today(self):
        self.write({
            "last_notification_date": fields.Date.context_today(self),
        })
        return True

    def action_open_employee(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee / Driver"),
            "res_model": "hr.employee",
            "res_id": self.employee_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_related_contact(self):
        self.ensure_one()
        if not self.partner_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Related Contact"),
            "res_model": "res.partner",
            "res_id": self.partner_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_mark_pending_result(self):
        self.write({"result_status": "pending"})
        return True

    def action_mark_passed(self):
        self.write({"result_status": "pass", "state": "active"})
        return True

    def action_mark_failed(self):
        self.write({"result_status": "fail", "state": "suspended"})
        return True

    @api.model
    def _cron_update_driver_certification_status(self):
        return self._cron_update_expiry_state()

    @api.model
    def _cron_schedule_driver_certification_activities(self):
        return self._cron_schedule_expiry_activities()

    def name_get(self):
        result = []
        for record in self:
            parts = [
                record.code or "",
                record.employee_id.name or "",
                record.certificate_number or record.reference or "",
            ]
            label = " - ".join([part for part in parts if part]) or record.name or _("New Driver Certification")
            result.append((record.id, label))
        return result

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])

        if name:
            search_domain = [
                "|", "|", "|", "|", "|",
                ("code", operator, name),
                ("name", operator, name),
                ("reference", operator, name),
                ("certificate_number", operator, name),
                ("badge_id", operator, name),
                ("employee_id", operator, name),
            ]
            domain = search_domain + domain

        return self.search(domain, limit=limit).name_get()


