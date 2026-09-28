# -*- coding: utf-8 -*-
"""Canonical shared License Type master.

The model reconciles the full active `fleetone_license` License Type contract
*early* in addon #8 because Driver License needs it before addon #9 can exist.
Addon #9 must therefore extend/reuse this identity rather than define a second
master.  Unit-specific counters/actions activate dynamically only after the
later Unit License model is loaded.
"""

import re
from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetOneLicenseType(models.Model):
    _name = "fleetone.license.type"
    _description = "FleetOne License Type"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, code"

    name = fields.Char(
        string="License Type Name",
        required=True,
        tracking=True,
        index=True,
        help="Functional name of the license / permit / certification type.",
    )
    code = fields.Char(
        string="Code",
        required=True,
        copy=False,
        tracking=True,
        index=True,
        help="Unique technical code for this license type.",
    )
    active = fields.Boolean(default=True, tracking=True)
    sequence = fields.Integer(default=10, index=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        help="Company scope for this license type.",
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", store=True, readonly=True
    )

    category = fields.Selection(
        [
            ("driver", "Driver License"),
            ("employee", "Employee Certification"),
            ("vehicle", "Vehicle License"),
            ("permit", "Permit"),
            ("mixed", "Mixed / Shared"),
            ("other", "Other"),
        ],
        required=True,
        default="driver",
        tracking=True,
        index=True,
    )
    scope = fields.Selection(
        [
            ("internal", "Internal"),
            ("external", "External / Government"),
            ("both", "Both"),
        ],
        required=True,
        default="both",
        tracking=True,
    )
    renewal_rule = fields.Selection(
        [
            ("manual", "Manual Renewal"),
            ("fixed_days", "Fixed Days Validity"),
            ("fixed_months", "Fixed Months Validity"),
            ("fixed_years", "Fixed Years Validity"),
            ("non_expiring", "Non Expiring"),
        ],
        required=True,
        default="fixed_years",
        tracking=True,
    )
    validity_unit = fields.Selection(
        [("days", "Days"), ("months", "Months"), ("years", "Years")],
        default="years",
        tracking=True,
    )
    default_validity_value = fields.Integer(default=1, tracking=True)
    remind_before_days = fields.Integer(default=30, tracking=True)

    mandatory_for_driver = fields.Boolean(default=False, tracking=True)
    mandatory_for_employee = fields.Boolean(default=False, tracking=True)
    mandatory_for_vehicle = fields.Boolean(default=False, tracking=True)
    mandatory_for_vendor = fields.Boolean(default=False, tracking=True)

    requires_issue_date = fields.Boolean(default=True, tracking=True)
    requires_expiry_date = fields.Boolean(default=True, tracking=True)
    requires_license_number = fields.Boolean(default=True, tracking=True)
    requires_attachment = fields.Boolean(default=False, tracking=True)
    requires_issuer = fields.Boolean(default=False, tracking=True)

    compliance_level = fields.Selection(
        [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")],
        default="medium",
        tracking=True,
        index=True,
    )
    color = fields.Integer(default=0)
    department_ids = fields.Many2many(
        "hr.department",
        "fleetone_license_type_hr_department_rel",
        "license_type_id",
        "department_id",
        string="Applicable Departments",
    )
    tag_ids = fields.Many2many(
        "fleet.vehicle.tag",
        "fleetone_license_type_fleet_vehicle_tag_rel",
        "license_type_id",
        "tag_id",
        string="Applicable Vehicle Tags",
        help="Forward-compatible Unit scope for addon #9; no Unit License engine is loaded here.",
    )
    description = fields.Text(tracking=True)
    renewal_instructions = fields.Text()
    note = fields.Text(string="Internal Note")
    default_name_pattern = fields.Char()

    document_count = fields.Integer(compute="_compute_document_counts")
    unit_license_count = fields.Integer(compute="_compute_document_counts")
    employee_license_count = fields.Integer(compute="_compute_document_counts")
    expired_document_count = fields.Integer(compute="_compute_document_counts")
    expiring_document_count = fields.Integer(compute="_compute_document_counts")
    is_expiring_type = fields.Boolean(compute="_compute_is_expiring_type", store=True)
    can_apply_to_unit = fields.Boolean(compute="_compute_applicability_flags", store=True)
    can_apply_to_employee = fields.Boolean(compute="_compute_applicability_flags", store=True)
    is_mandatory_anywhere = fields.Boolean(compute="_compute_applicability_flags", store=True)

    # Addon #8 compatibility aliases used by the active Driver License source.
    default_reminder_days = fields.Integer(
        related="remind_before_days", readonly=False, store=True, string="Default Reminder Days"
    )
    requires_expiry = fields.Boolean(
        related="requires_expiry_date", readonly=False, store=True, string="Requires Expiry"
    )
    mandatory = fields.Boolean(
        related="mandatory_for_driver", readonly=False, store=True, string="Mandatory for Driver"
    )
    country_id = fields.Many2one("res.country", string="Default Country", tracking=True)
    notes = fields.Text(related="note", readonly=False, string="Notes")
    driver_license_count = fields.Integer(compute="_compute_document_counts")
    active_driver_license_count = fields.Integer(compute="_compute_document_counts")
    expiring_driver_license_count = fields.Integer(compute="_compute_document_counts")
    expired_driver_license_count = fields.Integer(compute="_compute_document_counts")

    _fleetone_license_type_code_company_uniq = models.Constraint(
        "unique(company_id, code)", "The license type code must be unique per company."
    )
    _fleetone_license_type_name_company_uniq = models.Constraint(
        "unique(company_id, name)", "The license type name must be unique per company."
    )
    _fleetone_license_type_default_validity_value_check = models.Constraint(
        "CHECK(default_validity_value >= 0)",
        "Default Validity Value must be greater than or equal to zero.",
    )
    _fleetone_license_type_remind_before_days_check = models.Constraint(
        "CHECK(remind_before_days >= 0)",
        "Remind Before (Days) must be greater than or equal to zero.",
    )
    _fleetone_license_type_sequence_check = models.Constraint(
        "CHECK(sequence >= 0)", "Sequence must be greater than or equal to zero."
    )

    @api.depends(
        "mandatory_for_driver",
        "mandatory_for_employee",
        "mandatory_for_vehicle",
        "mandatory_for_vendor",
        "category",
    )
    def _compute_applicability_flags(self):
        for record in self:
            record.can_apply_to_unit = record.category in ("vehicle", "permit", "mixed")
            record.can_apply_to_employee = record.category in ("driver", "employee", "mixed")
            record.is_mandatory_anywhere = any(
                [
                    record.mandatory_for_driver,
                    record.mandatory_for_employee,
                    record.mandatory_for_vehicle,
                    record.mandatory_for_vendor,
                ]
            )

    @api.depends("renewal_rule", "requires_expiry_date")
    def _compute_is_expiring_type(self):
        for record in self:
            record.is_expiring_type = (
                record.requires_expiry_date and record.renewal_rule != "non_expiring"
            )

    def _dynamic_unit_license_model(self):
        for model_name in ("fleetone.unit.license", "fleetone.vehicle.license"):
            if model_name in self.env.registry.models:
                return self.env[model_name]
        return False

    def _compute_document_counts(self):
        DriverLicense = self.env["fleetone.driver.license"]
        UnitLicense = self._dynamic_unit_license_model()
        today = fields.Date.context_today(self)

        for record in self:
            driver_domain = [("license_type_id", "=", record.id)]
            driver_count = DriverLicense.search_count(driver_domain)
            active_driver = DriverLicense.search_count(driver_domain + [("state", "=", "active")])
            expired_driver = DriverLicense.search_count(
                driver_domain + [("expiry_date", "!=", False), ("expiry_date", "<", today)]
            )
            expiring_driver = DriverLicense.search_count(
                driver_domain
                + [
                    ("expiry_date", ">=", today),
                    ("expiry_date", "<=", today + timedelta(days=max(record.remind_before_days or 0, 0))),
                ]
            )
            unit_count = 0
            unit_expired = 0
            unit_expiring = 0
            if UnitLicense:
                unit_domain = [("license_type_id", "=", record.id)]
                unit_count = UnitLicense.search_count(unit_domain)
                # Prefer stable generic expiry fields shared by the original Unit License source.
                if "is_expired" in UnitLicense._fields:
                    unit_expired = UnitLicense.search_count(unit_domain + [("is_expired", "=", True)])
                if "is_expiring_soon" in UnitLicense._fields:
                    unit_expiring = UnitLicense.search_count(unit_domain + [("is_expiring_soon", "=", True)])

            record.driver_license_count = driver_count
            record.active_driver_license_count = active_driver
            record.expiring_driver_license_count = expiring_driver
            record.expired_driver_license_count = expired_driver
            record.employee_license_count = driver_count
            record.unit_license_count = unit_count
            record.document_count = driver_count + unit_count
            record.expired_document_count = expired_driver + unit_expired
            record.expiring_document_count = expiring_driver + unit_expiring

    @api.constrains("default_validity_value", "renewal_rule")
    def _check_default_validity_value(self):
        for record in self:
            if (
                record.renewal_rule in ("fixed_days", "fixed_months", "fixed_years")
                and record.default_validity_value <= 0
            ):
                raise ValidationError(
                    _("Default Validity Value must be greater than zero for fixed validity renewal rules.")
                )

    @api.constrains("requires_expiry_date", "renewal_rule")
    def _check_expiry_rule_consistency(self):
        for record in self:
            if not record.requires_expiry_date and record.renewal_rule != "non_expiring":
                raise ValidationError(
                    _("If Requires Expiry Date is disabled, Renewal Rule must be set to Non Expiring.")
                )
            if record.renewal_rule == "non_expiring" and record.requires_expiry_date:
                raise ValidationError(_("Non Expiring renewal rule cannot require an expiry date."))

    @api.constrains("mandatory_for_driver", "category")
    def _check_driver_category_consistency(self):
        for record in self:
            if record.mandatory_for_driver and record.category not in ("driver", "employee", "mixed"):
                raise ValidationError(
                    _("A type marked as Mandatory for Driver must use category Driver, Employee, or Mixed.")
                )

    @api.constrains("mandatory_for_vehicle", "category")
    def _check_vehicle_category_consistency(self):
        for record in self:
            if record.mandatory_for_vehicle and record.category not in ("vehicle", "permit", "mixed"):
                raise ValidationError(
                    _("A type marked as Mandatory for Vehicle must use category Vehicle, Permit, or Mixed.")
                )

    @api.constrains("code")
    def _check_code_format(self):
        for record in self:
            if record.code and not re.fullmatch(r"[A-Z0-9_./-]+", record.code):
                raise ValidationError(
                    _("Code may only contain uppercase letters, numbers, underscore, dash, slash, and dot.")
                )

    @api.constrains("default_reminder_days")
    def _check_default_reminder_days(self):
        for record in self:
            if record.default_reminder_days < 0:
                raise ValidationError(_("Default Reminder Days cannot be negative."))

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for vals in vals_list:
            values = dict(vals)
            if values.get("name"):
                values["name"] = values["name"].strip()
            if values.get("code"):
                values["code"] = self._sanitize_code(values["code"])
            elif values.get("name"):
                values["code"] = self._generate_code_from_name(values["name"])
            values.setdefault("company_id", self.env.company.id)
            prepared.append(values)
        return super().create(prepared)

    def write(self, vals):
        vals = dict(vals)
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        if "code" in vals:
            vals["code"] = self._sanitize_code(vals.get("code"))
        elif vals.get("name"):
            for record in self.filtered(lambda rec: not rec.code):
                super(FleetOneLicenseType, record).write(
                    {"code": record._generate_code_from_name(vals["name"])}
                )
        return super().write(vals)

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        default_category = self.env.context.get("default_category")
        if default_category and "category" in fields_list:
            values["category"] = default_category
        return values

    @api.model
    def name_create(self, name):
        name = (name or "").strip()
        if not name:
            raise UserError(_("License Type name is required."))
        record = self.create({"name": name, "code": self._generate_code_from_name(name)})
        return record.id, record.display_name

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = [
                "|", "|",
                ("name", operator, name),
                ("code", operator, name),
                ("description", operator, name),
            ] + domain
        return super().name_search(name=name, domain=domain, operator=operator, limit=limit)

    @api.depends("name", "code", "category", "company_id")
    def _compute_display_name(self):
        for record in self:
            parts = []
            if record.code:
                parts.append("[%s]" % record.code)
            if record.name:
                parts.append(record.name)
            if record.company_id:
                parts.append(record.company_id.name)
            record.display_name = " - ".join(parts)

    def _sanitize_code(self, value):
        value = (value or "").strip().upper()
        value = re.sub(r"\s+", "_", value)
        value = re.sub(r"[^A-Z0-9_./-]", "", value)
        value = re.sub(r"_+", "_", value)
        return value.strip("_")

    def _generate_code_from_name(self, name):
        return self._sanitize_code(name or "") or "LICENSE_TYPE"

    def _get_validity_delta(self, value=None, unit=None):
        self.ensure_one()
        validity_value = value if value is not None else self.default_validity_value
        validity_unit = unit or self.validity_unit
        if validity_value < 0:
            raise ValidationError(_("Validity value cannot be negative."))
        today = fields.Date.context_today(self)
        if validity_unit == "days":
            return fields.Date.add(today, days=validity_value)
        if validity_unit == "months":
            return fields.Date.add(today, months=validity_value)
        return fields.Date.add(today, years=validity_value)

    def _prepare_document_defaults(self):
        self.ensure_one()
        return {"license_type_id": self.id, "name": self.name, "issued_by": False}

    def action_open_unit_licenses(self):
        self.ensure_one()
        UnitLicense = self._dynamic_unit_license_model()
        if not UnitLicense:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne License"),
                    "message": _("Unit licensing becomes available with FleetOne License (#9)."),
                    "type": "info",
                    "sticky": False,
                },
            }
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Licenses"),
            "res_model": UnitLicense._name,
            "view_mode": "list,form",
            "domain": [("license_type_id", "=", self.id)],
            "context": {"default_license_type_id": self.id, "default_name": self.name},
        }

    def action_open_employee_licenses(self):
        self.ensure_one()
        return self.action_view_driver_licenses()

    def action_view_driver_licenses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Licenses"),
            "res_model": "fleetone.driver.license",
            "view_mode": "list,form",
            "domain": [("license_type_id", "=", self.id)],
            "context": {
                "default_license_type_id": self.id,
                "default_company_id": self.company_id.id,
                "default_name": self.name,
            },
        }

    def action_archive_type(self):
        self.write({"active": False})
        return True

    def action_activate_type(self):
        self.write({"active": True})
        return True

    def action_validate_usage_readiness(self):
        for record in self:
            errors = []
            if record.requires_expiry_date and record.renewal_rule == "non_expiring":
                errors.append(_("Expiry date is required but renewal rule is Non Expiring."))
            if (
                record.renewal_rule in ("fixed_days", "fixed_months", "fixed_years")
                and record.default_validity_value <= 0
            ):
                errors.append(_("Fixed validity rule requires a default validity value greater than zero."))
            if record.mandatory_for_driver and not record.can_apply_to_employee:
                errors.append(_("Mandatory for Driver requires an employee-applicable category."))
            if record.mandatory_for_vehicle and not record.can_apply_to_unit:
                errors.append(_("Mandatory for Vehicle requires a unit-applicable category."))
            if errors:
                raise ValidationError("\n".join(errors))
        return True

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.setdefault("name", _("%s (Copy)") % self.name)
        default.setdefault("code", _("%s_COPY") % self.code)
        return super().copy(default)

