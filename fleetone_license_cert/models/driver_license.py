# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneDriverLicense(models.Model):
    _name = "fleetone.driver.license"
    _description = "Fleet Driver License"
    _inherit = ["fleetone.license.cert.mixin"]
    _order = "expiry_date asc, id desc"

    _fleetone_driver_license_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "Driver license code must be unique per company.",
    )

    code = fields.Char(
        string="License Code",
        required=True,
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
        default=lambda self: _("New"),
        help="Unique technical code generated automatically for the driver license record.",
    )

    employee_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Employee / Driver",
        required=True,
        tracking=True,
        index=True,
        help="Driver or employee who owns this license.",
    )

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Related Contact",
        tracking=True,
        help="Optional related contact for this driver license record.",
    )

    badge_id = fields.Char(
        string="Badge / Employee ID",
        tracking=True,
        index=True,
        help="Internal employee or badge number for operational reference.",
    )

    license_type_id = fields.Many2one(
        comodel_name="fleetone.license.type",
        string="License Type",
        tracking=True,
        help="Driver license type such as SIM A, SIM B1, SIM B2, or other internal/legal categories.",
    )

    license_class = fields.Char(
        string="License Class",
        tracking=True,
        help="Class/category written on the license card or classified internally.",
    )

    endorsement = fields.Char(
        string="Endorsement",
        tracking=True,
        help="Additional endorsement or special authorization attached to this driver license.",
    )

    restriction_notes = fields.Char(
        string="Restrictions",
        tracking=True,
        help="Driving restrictions or special limitations stated on the license.",
    )

    issuing_office = fields.Char(
        string="Issuing Office",
        tracking=True,
        help="Office or branch where the driver license was issued.",
    )

    issue_place = fields.Char(
        string="Issue Place",
        tracking=True,
        help="City or place where the driver license was issued.",
    )

    nationality_id = fields.Many2one(
        comodel_name="res.country",
        string="Nationality",
        tracking=True,
        help="Nationality related to the driver license holder, if needed operationally.",
    )

    birth_date = fields.Date(
        string="Birth Date",
        tracking=True,
        help="Birth date of the driver as written on the official license document or HR record.",
    )

    blood_type = fields.Selection(
        selection=[
            ("a", "A"),
            ("b", "B"),
            ("ab", "AB"),
            ("o", "O"),
            ("unknown", "Unknown"),
        ],
        string="Blood Type",
        default="unknown",
        tracking=True,
        help="Blood type of the driver, if needed for emergency and document reference.",
    )

    emergency_contact_id = fields.Many2one(
        comodel_name="res.partner",
        string="Emergency Contact",
        tracking=True,
        help="Emergency contact related to the driver.",
    )

    driver_status = fields.Selection(
        selection=[
            ("active", "Active"),
            ("on_leave", "On Leave"),
            ("suspended", "Suspended"),
            ("inactive", "Inactive"),
        ],
        string="Driver Status",
        default="active",
        tracking=True,
        help="Operational status of the driver in relation to the license record.",
    )

    medical_clearance_required = fields.Boolean(
        string="Medical Clearance Required",
        default=False,
        tracking=True,
        help="Indicates whether medical clearance is required alongside this license.",
    )

    training_required = fields.Boolean(
        string="Training Required",
        default=False,
        tracking=True,
        help="Indicates whether periodic or mandatory training is required alongside this license.",
    )

    document_received = fields.Boolean(
        string="Document Received",
        default=False,
        tracking=True,
        help="Indicates whether the physical or official license document has been received.",
    )

    document_received_date = fields.Date(
        string="Document Received Date",
        tracking=True,
        help="Date when the physical or official driver license document was received.",
    )

    renewal_cost = fields.Monetary(
        string="Renewal Cost",
        currency_field="currency_id",
        tracking=True,
        help="Estimated or actual renewal cost for the driver license.",
    )

    penalty_amount = fields.Monetary(
        string="Penalty Amount",
        currency_field="currency_id",
        tracking=True,
        help="Penalty amount related to late renewal, compliance issue, or administrative sanction.",
    )

    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        required=True,
        default=lambda self: self.env.company.currency_id,
        help="Currency used for renewal and penalty amounts.",
    )

    last_notification_date = fields.Date(
        string="Last Notification Date",
        tracking=True,
        help="Date when the last reminder or notification was sent.",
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
        help="Compliance helper derived from business state, expiry status, and driver operational status.",
    )

    is_overdue_for_renewal = fields.Boolean(
        string="Overdue for Renewal",
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        help="True when the driver license is expired or operationally not acceptable.",
    )

    is_allowed_to_drive = fields.Boolean(
        string="Allowed to Drive",
        compute="_compute_compliance_status",
        store=True,
        readonly=True,
        help="Technical helper indicating whether the driver can be treated as currently eligible to drive.",
    )

    color = fields.Integer(
        string="Color Index",
        compute="_compute_color",
        readonly=True,
        help="Kanban color helper.",
    )

    @api.depends("active", "state", "expiry_status", "driver_status", "driver_id.operational_eligible")
    def _compute_compliance_status(self):
        for record in self:
            if (
                not record.active
                or not record.driver_id.operational_eligible
                or record.state != "active"
                or record.expiry_status == "expired"
                or record.driver_status in ("suspended", "inactive")
            ):
                record.compliance_status = "non_compliant"
                record.is_overdue_for_renewal = True
                record.is_allowed_to_drive = False
            elif record.expiry_status == "expiring" or record.driver_status == "on_leave":
                record.compliance_status = "warning"
                record.is_overdue_for_renewal = False
                record.is_allowed_to_drive = record.driver_status != "on_leave"
            else:
                record.compliance_status = "compliant"
                record.is_overdue_for_renewal = False
                record.is_allowed_to_drive = True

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
                    _("The selected employee belongs to a different company than this driver license record.")
                )

    @api.constrains("renewal_cost", "penalty_amount")
    def _check_amounts_non_negative(self):
        for record in self:
            if record.renewal_cost < 0:
                raise ValidationError(_("Renewal Cost cannot be negative."))
            if record.penalty_amount < 0:
                raise ValidationError(_("Penalty Amount cannot be negative."))

    @api.constrains("document_received", "document_received_date")
    def _check_document_received_consistency(self):
        for record in self:
            if record.document_received_date and not record.document_received:
                raise ValidationError(
                    _("Document Received Date cannot be set when Document Received is not enabled.")
                )

    @api.constrains("employee_id", "birth_date")
    def _check_birth_date_consistency(self):
        for record in self:
            if record.birth_date and record.issue_date and record.birth_date > record.issue_date:
                raise ValidationError(_("Birth Date cannot be later than Issue Date."))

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
        license_type = self.env["fleetone.license.type"].browse(vals.get("license_type_id")) if vals.get("license_type_id") else self.env["fleetone.license.type"]

        company_part = self._sanitize_code(company.name if company else "COMP") or "COMP"
        employee_part = self._sanitize_code(employee.name if employee else "") or "DRIVER"
        type_part = self._sanitize_code(license_type.name if license_type else "") or "LICENSE"

        sequence_code = self.env["ir.sequence"].next_by_code("fleetone.driver.license") or _("New")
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

                license_type_name = ""
                if vals.get("license_type_id"):
                    license_type = self.env["fleetone.license.type"].browse(vals["license_type_id"])
                    license_type_name = license_type.display_name or license_type.name or ""

                vals["name"] = " / ".join([part for part in [license_type_name, employee_name] if part]) or vals["code"]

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

    @api.model
    def _cron_update_driver_license_status(self):
        return self._cron_update_expiry_state()

    @api.model
    def _cron_schedule_driver_license_activities(self):
        return self._cron_schedule_expiry_activities()

    def name_get(self):
        result = []
        for record in self:
            parts = [
                record.code or "",
                record.employee_id.name or "",
                record.reference or record.serial_number or "",
            ]
            label = " - ".join([part for part in parts if part]) or record.name or _("New Driver License")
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
                ("serial_number", operator, name),
                ("badge_id", operator, name),
                ("employee_id", operator, name),
            ]
            domain = search_domain + domain

        return self.search(domain, limit=limit).name_get()


