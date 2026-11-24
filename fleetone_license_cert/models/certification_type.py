# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneCertificationType(models.Model):
    _name = "fleetone.certification.type"
    _inherit = ["mail.thread"]
    _description = "FleetOne Certification Type"
    _order = "sequence, name, id"
    _rec_name = "display_name"

    _fleetone_certification_type_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "Certification Type code must be unique per company.",
    )

    active = fields.Boolean(
        string="Active",
        default=True,
        help="If unchecked, the certification type is archived without being deleted.",
    )

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Sequence used to order certification types in lists and selections.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        help="Company owning this certification type.",
    )

    name = fields.Char(
        string="Certification Type",
        required=True,
        tracking=True,
        help="Human-readable name of the certification type.",
    )

    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        readonly=True,
        help="Computed display label combining the certification type name and code.",
    )

    code = fields.Char(
        string="Code",
        required=True,
        copy=False,
        index=True,
        tracking=True,
        help="Unique technical code for this certification type.",
    )

    category = fields.Selection(
        selection=[
            ("medical", "Medical"),
            ("training", "Training"),
            ("safety", "Safety"),
            ("compliance", "Compliance"),
            ("operational", "Operational"),
            ("other", "Other"),
        ],
        string="Category",
        default="operational",
        required=True,
        tracking=True,
        help="High-level category used to classify this certification type.",
    )

    scope = fields.Selection(
        selection=[
            ("person", "Person"),
            ("vehicle_type", "Vehicle Type"),
            ("cargo_type", "Cargo Type"),
            ("site", "Site / Location"),
            ("route", "Route"),
            ("other", "Other"),
        ],
        string="Scope",
        default="person",
        required=True,
        tracking=True,
        help="Default operational scope commonly associated with this certification type.",
    )

    default_result_status = fields.Selection(
        selection=[
            ("pass", "Pass"),
            ("fail", "Fail"),
            ("conditional", "Conditional"),
            ("pending", "Pending"),
        ],
        string="Default Result Status",
        default="pass",
        required=True,
        tracking=True,
        help="Default result status applied when creating a certification record from this type.",
    )

    default_medical_status = fields.Selection(
        selection=[
            ("fit", "Fit"),
            ("fit_with_restriction", "Fit with Restriction"),
            ("temporary_unfit", "Temporary Unfit"),
            ("unfit", "Unfit"),
            ("na", "N/A"),
        ],
        string="Default Medical Status",
        default="na",
        required=True,
        tracking=True,
        help="Default medical status applied when relevant for this certification type.",
    )

    requires_expiry = fields.Boolean(
        string="Requires Expiry",
        default=True,
        tracking=True,
        help="Indicates whether certifications of this type normally have an expiry date.",
    )

    default_reminder_days = fields.Integer(
        string="Default Reminder Days",
        default=30,
        tracking=True,
        help="Default number of days before expiry when reminder processes should begin.",
    )

    mandatory = fields.Boolean(
        string="Mandatory",
        default=False,
        tracking=True,
        help="Indicates whether this certification type is generally mandatory.",
    )

    renewable = fields.Boolean(
        string="Renewable",
        default=True,
        tracking=True,
        help="Indicates whether certifications of this type are generally renewable.",
    )

    training_required = fields.Boolean(
        string="Training Required",
        default=False,
        tracking=True,
        help="Indicates whether this certification type generally requires training activity.",
    )

    medical_followup_required = fields.Boolean(
        string="Medical Follow-up Required",
        default=False,
        tracking=True,
        help="Indicates whether this certification type generally requires medical follow-up.",
    )

    issuer_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Default Issuer",
        tracking=True,
        help="Default issuer typically associated with this certification type.",
    )

    authority_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Default Authority",
        tracking=True,
        help="Default authority typically associated with this certification type.",
    )

    provider_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Default Provider",
        tracking=True,
        help="Default provider, clinic, trainer, or training body typically associated with this certification type.",
    )

    country_id = fields.Many2one(
        comodel_name="res.country",
        string="Country",
        tracking=True,
        help="Country where this certification type is commonly used or regulated.",
    )

    notes = fields.Text(
        string="Notes",
        help="Internal notes and implementation guidance for this certification type.",
    )

    driver_certification_count = fields.Integer(
        string="Driver Certifications",
        compute="_compute_driver_certification_count",
        readonly=True,
        help="Number of driver certification records using this certification type.",
    )

    active_driver_certification_count = fields.Integer(
        string="Active Driver Certifications",
        compute="_compute_driver_certification_count",
        readonly=True,
        help="Number of active driver certification records using this certification type.",
    )

    expiring_driver_certification_count = fields.Integer(
        string="Expiring Driver Certifications",
        compute="_compute_driver_certification_count",
        readonly=True,
        help="Number of expiring driver certification records using this certification type.",
    )

    expired_driver_certification_count = fields.Integer(
        string="Expired Driver Certifications",
        compute="_compute_driver_certification_count",
        readonly=True,
        help="Number of expired driver certification records using this certification type.",
    )

    @api.depends("name", "code")
    def _compute_display_name(self):
        for record in self:
            if record.code:
                record.display_name = "%s [%s]" % (record.name, record.code)
            else:
                record.display_name = record.name or ""

    def _compute_driver_certification_count(self):
        certification_model = self.env["fleetone.driver.certification"].sudo()

        for record in self:
            all_records = certification_model.search([
                ("certification_type_id", "=", record.id),
            ])

            record.driver_certification_count = len(all_records)
            record.active_driver_certification_count = len(
                all_records.filtered(lambda rec: rec.active)
            )
            record.expiring_driver_certification_count = len(
                all_records.filtered(lambda rec: rec.expiry_status == "expiring")
            )
            record.expired_driver_certification_count = len(
                all_records.filtered(lambda rec: rec.expiry_status == "expired")
            )

    @api.constrains("default_reminder_days")
    def _check_default_reminder_days(self):
        for record in self:
            if record.default_reminder_days < 0:
                raise ValidationError(_("Default Reminder Days cannot be negative."))

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            if not record.code or not record.code.strip():
                raise ValidationError(_("Code cannot be empty."))

    @api.model
    def _sanitize_code(self, value):
        value = (value or "").strip().upper()
        value = re.sub(r"[^A-Z0-9]+", "_", value)
        value = re.sub(r"_+", "_", value)
        return value.strip("_")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("company_id"):
                vals["company_id"] = self.env.company.id

            if not vals.get("code") and vals.get("name"):
                vals["code"] = self._sanitize_code(vals["name"])

        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)

        if "name" in vals and vals.get("name") and not vals.get("code"):
            vals["code"] = self._sanitize_code(vals["name"])

        return super().write(vals)

    def name_get(self):
        result = []
        for record in self:
            label = record.display_name or record.name or _("Unnamed Certification Type")
            result.append((record.id, label))
        return result

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])

        if name:
            search_domain = [
                "|",
                ("name", operator, name),
                ("code", operator, name),
            ]
            domain = search_domain + domain

        return self.search(domain, limit=limit).name_get()

    def action_view_driver_certifications(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Certifications"),
            "res_model": "fleetone.driver.certification",
            "view_mode": "list,form",
            "target": "current",
            "domain": [("certification_type_id", "=", self.id)],
            "context": {
                "default_certification_type_id": self.id,
                "default_company_id": self.company_id.id,
                "default_result_status": self.default_result_status,
                "default_medical_status": self.default_medical_status,
                "default_reminder_days": self.default_reminder_days,
                "default_training_required": self.training_required,
                "default_medical_followup_required": self.medical_followup_required,
                "default_issuer_partner_id": self.issuer_partner_id.id if self.issuer_partner_id else False,
                "default_authority_partner_id": self.authority_partner_id.id if self.authority_partner_id else False,
                "default_provider_partner_id": self.provider_partner_id.id if self.provider_partner_id else False,
                "default_country_id": self.country_id.id if self.country_id else False,
            },
        }


