
# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    driver_license_ids = fields.One2many(
        comodel_name="fleetone.driver.license",
        inverse_name="employee_id",
        string="Driver Licenses",
        help="Driver license records linked to this employee.",
    )

    driver_certification_ids = fields.One2many(
        comodel_name="fleetone.driver.certification",
        inverse_name="employee_id",
        string="Driver Certifications",
        help="Driver certification records linked to this employee.",
    )

    driver_license_count = fields.Integer(
        string="Driver License Count",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Number of driver license records linked to this employee.",
    )

    driver_certification_count = fields.Integer(
        string="Driver Certification Count",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Number of driver certification records linked to this employee.",
    )

    expiring_driver_license_count = fields.Integer(
        string="Expiring Driver Licenses",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Number of linked driver licenses that are expiring soon.",
    )

    expired_driver_license_count = fields.Integer(
        string="Expired Driver Licenses",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Number of linked driver licenses that are already expired.",
    )

    expiring_driver_certification_count = fields.Integer(
        string="Expiring Driver Certifications",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Number of linked driver certifications that are expiring soon.",
    )

    expired_driver_certification_count = fields.Integer(
        string="Expired Driver Certifications",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Number of linked driver certifications that are already expired.",
    )

    total_license_cert_count = fields.Integer(
        string="Total License/Cert Records",
        compute="_compute_fleetone_license_cert_counts",
        readonly=True,
        help="Total number of FleetOne driver license and certification records linked to this employee.",
    )

    fleetone_license_cert_status = fields.Selection(
        selection=[
            ("no_record", "No Record"),
            ("compliant", "Compliant"),
            ("warning", "Warning"),
            ("non_compliant", "Non-Compliant"),
        ],
        string="License/Cert Status",
        compute="_compute_fleetone_license_cert_status",
        store=True,
        readonly=True,
        help="Overall FleetOne licensing and certification status for this employee.",
    )

    has_expired_driver_documents = fields.Boolean(
        string="Has Expired Driver Documents",
        compute="_compute_fleetone_license_cert_status",
        store=True,
        readonly=True,
        help="True if this employee has at least one expired driver license or certification.",
    )

    has_expiring_driver_documents = fields.Boolean(
        string="Has Expiring Driver Documents",
        compute="_compute_fleetone_license_cert_status",
        store=True,
        readonly=True,
        help="True if this employee has at least one driver license or certification expiring soon.",
    )

    is_driver_document_compliant = fields.Boolean(
        string="Driver Document Compliant",
        compute="_compute_fleetone_license_cert_status",
        store=True,
        readonly=True,
        help="Technical helper indicating whether this employee is compliant from the FleetOne driver document perspective.",
    )

    primary_driver_license_id = fields.Many2one(
        comodel_name="fleetone.driver.license",
        string="Primary Driver License",
        compute="_compute_primary_driver_documents",
        store=True,
        readonly=True,
        help="Primary driver license selected automatically from the best available active record.",
    )

    primary_driver_certification_id = fields.Many2one(
        comodel_name="fleetone.driver.certification",
        string="Primary Driver Certification",
        compute="_compute_primary_driver_documents",
        store=True,
        readonly=True,
        help="Primary driver certification selected automatically from the best available active record.",
    )

    primary_driver_license_expiry_date = fields.Date(
        string="Primary License Expiry Date",
        related="primary_driver_license_id.expiry_date",
        store=True,
        readonly=True,
        help="Expiry date of the primary driver license.",
    )

    primary_driver_certification_expiry_date = fields.Date(
        string="Primary Certification Expiry Date",
        related="primary_driver_certification_id.expiry_date",
        store=True,
        readonly=True,
        help="Expiry date of the primary driver certification.",
    )

    fleetone_emergency_contact_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="FleetOne Emergency Contact",
        compute="_compute_fleetone_emergency_contact_partner",
        store=True,
        readonly=False,
        help="Suggested emergency contact partner for FleetOne driver licensing/certification records.",
    )

    fleetone_license_cert_note = fields.Text(
        string="FleetOne License/Cert Note",
        help="Internal note for FleetOne driver licensing and certification administration.",
    )

    @api.depends(
        "driver_license_ids",
        "driver_license_ids.expiry_status",
        "driver_certification_ids",
        "driver_certification_ids.expiry_status",
    )
    def _compute_fleetone_license_cert_counts(self):
        for employee in self:
            licenses = employee.driver_license_ids
            certifications = employee.driver_certification_ids

            employee.driver_license_count = len(licenses)
            employee.driver_certification_count = len(certifications)

            employee.expiring_driver_license_count = len(
                licenses.filtered(lambda rec: rec.expiry_status == "expiring")
            )
            employee.expired_driver_license_count = len(
                licenses.filtered(lambda rec: rec.expiry_status == "expired")
            )

            employee.expiring_driver_certification_count = len(
                certifications.filtered(lambda rec: rec.expiry_status == "expiring")
            )
            employee.expired_driver_certification_count = len(
                certifications.filtered(lambda rec: rec.expiry_status == "expired")
            )

            employee.total_license_cert_count = (
                employee.driver_license_count + employee.driver_certification_count
            )

    @api.depends(
        "driver_license_ids",
        "driver_license_ids.expiry_status",
        "driver_license_ids.state",
        "driver_certification_ids",
        "driver_certification_ids.expiry_status",
        "driver_certification_ids.state",
    )
    def _compute_fleetone_license_cert_status(self):
        for employee in self:
            licenses = employee.driver_license_ids
            certifications = employee.driver_certification_ids

            if not licenses and not certifications:
                employee.fleetone_license_cert_status = "no_record"
                employee.has_expired_driver_documents = False
                employee.has_expiring_driver_documents = False
                employee.is_driver_document_compliant = False
                continue

            has_expired = any(rec.expiry_status == "expired" for rec in licenses) or any(
                rec.expiry_status == "expired" for rec in certifications
            )
            has_expiring = any(rec.expiry_status == "expiring" for rec in licenses) or any(
                rec.expiry_status == "expiring" for rec in certifications
            )
            has_suspended_or_cancel = any(rec.state in ("suspended", "cancel") for rec in licenses) or any(
                rec.state in ("suspended", "cancel") for rec in certifications
            )

            employee.has_expired_driver_documents = has_expired
            employee.has_expiring_driver_documents = has_expiring

            if has_expired or has_suspended_or_cancel:
                employee.fleetone_license_cert_status = "non_compliant"
                employee.is_driver_document_compliant = False
            elif has_expiring:
                employee.fleetone_license_cert_status = "warning"
                employee.is_driver_document_compliant = True
            else:
                employee.fleetone_license_cert_status = "compliant"
                employee.is_driver_document_compliant = True

    @api.depends(
        "driver_license_ids",
        "driver_license_ids.expiry_status",
        "driver_license_ids.state",
        "driver_license_ids.expiry_date",
        "driver_certification_ids",
        "driver_certification_ids.expiry_status",
        "driver_certification_ids.state",
        "driver_certification_ids.expiry_date",
    )
    def _compute_primary_driver_documents(self):
        def _sort_key(record):
            return (
                0 if record.state == "active" else 1,
                0 if record.expiry_status == "valid" else 1 if record.expiry_status == "expiring" else 2,
                record.expiry_date or fields.Date.to_date("2099-12-31"),
                -record.id,
            )

        for employee in self:
            licenses = employee.driver_license_ids.sorted(key=_sort_key)
            certifications = employee.driver_certification_ids.sorted(key=_sort_key)

            employee.primary_driver_license_id = licenses[:1].id if licenses else False
            employee.primary_driver_certification_id = certifications[:1].id if certifications else False

    @api.depends("work_contact_id", "user_partner_id")
    def _compute_fleetone_emergency_contact_partner(self):
        for employee in self:
            employee.fleetone_emergency_contact_partner_id = employee.work_contact_id or employee.user_partner_id or False

    @api.constrains("fleetone_emergency_contact_partner_id", "company_id")
    def _check_fleetone_emergency_contact_partner_company(self):
        for employee in self:
            partner = employee.fleetone_emergency_contact_partner_id
            if partner and partner.company_id and employee.company_id and partner.company_id != employee.company_id:
                raise ValidationError(
                    _("The selected FleetOne Emergency Contact belongs to a different company.")
                )

    def action_view_driver_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Licenses"),
            "res_model": "fleetone.driver.license",
            "view_mode": "list,form",
            "target": "current",
            "domain": [("employee_id", "=", self.id)],
            "context": {
                "default_employee_id": self.id,
                "default_company_id": self.company_id.id,
                "default_badge_id": self.barcode or False,
                "default_partner_id": self.work_contact_id.id if self.work_contact_id else False,
                "default_emergency_contact_id": (
                    self.fleetone_emergency_contact_partner_id.id
                    if self.fleetone_emergency_contact_partner_id
                    and "emergency_contact_id" in self.env["fleetone.driver.license"]._fields
                    else False
                ),
            },
        }

    def action_view_driver_certifications(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Certifications"),
            "res_model": "fleetone.driver.certification",
            "view_mode": "list,form",
            "target": "current",
            "domain": [("employee_id", "=", self.id)],
            "context": {
                "default_employee_id": self.id,
                "default_company_id": self.company_id.id,
                "default_badge_id": self.barcode or False,
                "default_partner_id": self.work_contact_id.id if self.work_contact_id else False,
                "default_emergency_contact_id": (
                    self.fleetone_emergency_contact_partner_id.id
                    if self.fleetone_emergency_contact_partner_id
                    and "emergency_contact_id" in self.env["fleetone.driver.certification"]._fields
                    else False
                ),
            },
        }

    def action_open_primary_driver_license(self):
        self.ensure_one()
        if not self.primary_driver_license_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Primary Driver License"),
            "res_model": "fleetone.driver.license",
            "res_id": self.primary_driver_license_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_primary_driver_certification(self):
        self.ensure_one()
        if not self.primary_driver_certification_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Primary Driver Certification"),
            "res_model": "fleetone.driver.certification",
            "res_id": self.primary_driver_certification_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_create_driver_license(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Driver License"),
            "res_model": "fleetone.driver.license",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_employee_id": self.id,
                "default_company_id": self.company_id.id,
                "default_badge_id": self.barcode or False,
                "default_partner_id": self.work_contact_id.id if self.work_contact_id else False,
                "default_birth_date": self.birthday or False,
                "default_emergency_contact_id": (
                    self.fleetone_emergency_contact_partner_id.id
                    if self.fleetone_emergency_contact_partner_id
                    and "emergency_contact_id" in self.env["fleetone.driver.license"]._fields
                    else False
                ),
            },
        }

    def action_create_driver_certification(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("New Driver Certification"),
            "res_model": "fleetone.driver.certification",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_employee_id": self.id,
                "default_company_id": self.company_id.id,
                "default_badge_id": self.barcode or False,
                "default_partner_id": self.work_contact_id.id if self.work_contact_id else False,
                "default_emergency_contact_id": (
                    self.fleetone_emergency_contact_partner_id.id
                    if self.fleetone_emergency_contact_partner_id
                    and "emergency_contact_id" in self.env["fleetone.driver.certification"]._fields
                    else False
                ),
            },
        }

    def action_sync_fleetone_driver_document_defaults(self):
        driver_license_model = self.env["fleetone.driver.license"]
        driver_certification_model = self.env["fleetone.driver.certification"]

        for employee in self:
            license_vals = {}
            certification_vals = {}

            if employee.barcode:
                if "badge_id" in driver_license_model._fields:
                    license_vals["badge_id"] = employee.barcode
                if "badge_id" in driver_certification_model._fields:
                    certification_vals["badge_id"] = employee.barcode

            if employee.work_contact_id:
                if "partner_id" in driver_license_model._fields:
                    license_vals["partner_id"] = employee.work_contact_id.id
                if "partner_id" in driver_certification_model._fields:
                    certification_vals["partner_id"] = employee.work_contact_id.id

            if employee.fleetone_emergency_contact_partner_id:
                if "emergency_contact_id" in driver_license_model._fields:
                    license_vals["emergency_contact_id"] = employee.fleetone_emergency_contact_partner_id.id
                if "emergency_contact_id" in driver_certification_model._fields:
                    certification_vals["emergency_contact_id"] = employee.fleetone_emergency_contact_partner_id.id

            if employee.birthday and "birth_date" in driver_license_model._fields:
                license_vals["birth_date"] = employee.birthday

            if license_vals and employee.driver_license_ids:
                employee.driver_license_ids.write(license_vals)

            if certification_vals and employee.driver_certification_ids:
                employee.driver_certification_ids.write(certification_vals)

        return True

