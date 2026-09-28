# -*- coding: utf-8 -*-

import re

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetonePermitType(models.Model):
    _name = "fleetone.permit.type"
    _description = "FleetOne Permit Type"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name, code"

    name = fields.Char(
        string="Permit Type Name",
        required=True,
        tracking=True,
        index=True,
        help="Business name of the permit type, for example STNK, Route Permit, Road Tax, or Operating Permit.",
    )
    code = fields.Char(
        string="Code",
        required=True,
        copy=False,
        tracking=True,
        index=True,
        help="Unique technical code for this permit type.",
    )
    active = fields.Boolean(
        string="Active",
        default=True,
        tracking=True,
        help="If unchecked, this permit type is archived and hidden from normal selections.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        index=True,
        help="Controls the display order.",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        help="Company scope for this permit type.",
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    permit_scope = fields.Selection(
        selection=[
            ("unit", "Unit / Vehicle"),
            ("employee", "Employee"),
            ("vendor", "Vendor / Partner"),
            ("mixed", "Mixed / Shared"),
        ],
        string="Permit Scope",
        required=True,
        default="unit",
        tracking=True,
        index=True,
        help="Indicates where this permit type is typically applied.",
    )
    permit_category = fields.Selection(
        selection=[
            ("registration", "Registration"),
            ("operational", "Operational"),
            ("route", "Route"),
            ("tax", "Tax / Levy"),
            ("safety", "Safety / Inspection"),
            ("environment", "Environment"),
            ("insurance_related", "Insurance Related"),
            ("compliance", "Compliance"),
            ("other", "Other"),
        ],
        string="Permit Category",
        required=True,
        default="operational",
        tracking=True,
        index=True,
        help="High-level classification of the permit type.",
    )
    authority_level = fields.Selection(
        selection=[
            ("internal", "Internal"),
            ("local", "Local Government"),
            ("regional", "Regional Government"),
            ("national", "National Government"),
            ("private", "Private / Third Party"),
            ("mixed", "Mixed"),
        ],
        string="Authority Level",
        required=True,
        default="national",
        tracking=True,
        help="Main authority level responsible for issuing or governing this permit.",
    )
    authority_name = fields.Char(
        string="Default Issuing Authority",
        tracking=True,
        help="Default issuing authority name, for example Police Department or Transportation Agency.",
    )
    jurisdiction_country_id = fields.Many2one(
        comodel_name="res.country",
        string="Jurisdiction Country",
        help="Optional default country / national jurisdiction.",
    )
    jurisdiction_state_id = fields.Many2one(
        comodel_name="res.country.state",
        string="Jurisdiction State / Province",
        domain=lambda self: [("country_id", "!=", False)],
        help="Optional default state / province jurisdiction.",
    )

    renewal_rule = fields.Selection(
        selection=[
            ("manual", "Manual Renewal"),
            ("fixed_days", "Fixed Days Validity"),
            ("fixed_months", "Fixed Months Validity"),
            ("fixed_years", "Fixed Years Validity"),
            ("non_expiring", "Non Expiring"),
        ],
        string="Renewal Rule",
        required=True,
        default="fixed_years",
        tracking=True,
        help="Defines how the expiry of the permit is managed.",
    )
    validity_unit = fields.Selection(
        selection=[
            ("days", "Days"),
            ("months", "Months"),
            ("years", "Years"),
        ],
        string="Default Validity Unit",
        default="years",
        tracking=True,
        help="Default validity unit used when generating or renewing permit records.",
    )
    default_validity_value = fields.Integer(
        string="Default Validity Value",
        default=1,
        tracking=True,
        help="Default validity duration for this permit type.",
    )
    remind_before_days = fields.Integer(
        string="Remind Before (Days)",
        default=30,
        tracking=True,
        help="Default number of days before expiry to trigger reminders.",
    )
    grace_period_days = fields.Integer(
        string="Grace Period (Days)",
        default=0,
        tracking=True,
        help="Optional grace period after expiry before the permit is considered critically overdue.",
    )

    requires_issue_date = fields.Boolean(
        string="Requires Issue Date",
        default=True,
        tracking=True,
        help="Indicates whether permit documents of this type should have an issue date.",
    )
    requires_expiry_date = fields.Boolean(
        string="Requires Expiry Date",
        default=True,
        tracking=True,
        help="Indicates whether permit documents of this type should have an expiry date.",
    )
    requires_permit_number = fields.Boolean(
        string="Requires Permit Number",
        default=True,
        tracking=True,
        help="Indicates whether documents of this type should have an official permit number.",
    )
    requires_authority = fields.Boolean(
        string="Requires Issuing Authority",
        default=False,
        tracking=True,
        help="Indicates whether the issuing authority must be filled in final permit records.",
    )
    requires_attachment = fields.Boolean(
        string="Requires Attachment",
        default=False,
        tracking=True,
        help="Indicates whether the final permit record must include a scanned document.",
    )
    requires_vehicle_link = fields.Boolean(
        string="Requires Vehicle Link",
        default=True,
        tracking=True,
        help="Indicates whether this permit type normally requires a linked unit / vehicle.",
    )

    mandatory_for_owned_unit = fields.Boolean(
        string="Mandatory for Owned Unit",
        default=False,
        tracking=True,
        help="Use this when the permit is mandatory for company-owned units.",
    )
    mandatory_for_rented_unit = fields.Boolean(
        string="Mandatory for Rented Unit",
        default=False,
        tracking=True,
        help="Use this when the permit is mandatory for rented / leased units.",
    )
    mandatory_for_contracted_unit = fields.Boolean(
        string="Mandatory for Contracted Unit",
        default=False,
        tracking=True,
        help="Use this when the permit is mandatory for contractor-owned units handled by the company.",
    )
    mandatory_for_driver = fields.Boolean(
        string="Mandatory for Driver",
        default=False,
        tracking=True,
        help="Use this flag when this permit type also applies to drivers or operators.",
    )
    mandatory_for_vendor = fields.Boolean(
        string="Mandatory for Vendor / Partner",
        default=False,
        tracking=True,
        help="Use this flag when this permit type may also be required for partners or vendors.",
    )

    compliance_level = fields.Selection(
        selection=[
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
            ("critical", "Critical"),
        ],
        string="Compliance Level",
        default="high",
        tracking=True,
        index=True,
        help="Business criticality level for compliance monitoring.",
    )
    blocking_policy = fields.Selection(
        selection=[
            ("none", "No Blocking"),
            ("warning", "Warning Only"),
            ("prevent_operation", "Prevent Operation"),
            ("prevent_assignment", "Prevent Assignment"),
            ("prevent_dispatch", "Prevent Dispatch"),
        ],
        string="Blocking Policy",
        default="warning",
        tracking=True,
        help="Optional operational effect when related permits are expired or missing.",
    )

    department_ids = fields.Many2many(
        comodel_name="hr.department",
        relation="fleetone_permit_type_hr_department_rel",
        column1="permit_type_id",
        column2="department_id",
        string="Applicable Departments",
        help="Optional departments where this permit type is typically used.",
    )
    vehicle_tag_ids = fields.Many2many(
        comodel_name="fleet.vehicle.tag",
        relation="fleetone_permit_type_vehicle_tag_rel",
        column1="permit_type_id",
        column2="tag_id",
        string="Applicable Vehicle Tags",
        help="Optional unit tags commonly associated with this permit type.",
    )

    description = fields.Text(
        string="Description",
        tracking=True,
        help="Functional description of the permit type.",
    )
    renewal_instructions = fields.Text(
        string="Renewal Instructions",
        help="SOP or operational notes for renewal handling.",
    )
    legal_reference = fields.Text(
        string="Legal / Regulatory Reference",
        help="Reference to the regulation, law, or policy supporting this permit requirement.",
    )
    note = fields.Text(
        string="Internal Note",
        help="Internal administrative notes.",
    )

    color = fields.Integer(
        string="Color Index",
        default=0,
        help="Kanban color helper.",
    )
    default_name_pattern = fields.Char(
        string="Default Name Pattern",
        help="Optional naming hint, for example: {type} - {number}.",
    )

    is_expiring_type = fields.Boolean(
        string="Is Expiring Type",
        compute="_compute_permit_flags",
        store=True,
        help="Technical flag indicating whether this permit type normally expires.",
    )
    can_apply_to_unit = fields.Boolean(
        string="Can Apply to Unit",
        compute="_compute_permit_flags",
        store=True,
    )
    can_apply_to_employee = fields.Boolean(
        string="Can Apply to Employee",
        compute="_compute_permit_flags",
        store=True,
    )
    can_apply_to_vendor = fields.Boolean(
        string="Can Apply to Vendor",
        compute="_compute_permit_flags",
        store=True,
    )
    is_mandatory_anywhere = fields.Boolean(
        string="Mandatory Anywhere",
        compute="_compute_permit_flags",
        store=True,
    )

    unit_permit_count = fields.Integer(
        string="Unit Permit Count",
        compute="_compute_document_counts",
        help="Number of related unit / vehicle permit records.",
    )
    employee_permit_count = fields.Integer(
        string="Employee Permit Count",
        compute="_compute_document_counts",
        help="Number of related employee permit / license records using this permit type.",
    )
    total_document_count = fields.Integer(
        string="Total Document Count",
        compute="_compute_document_counts",
        help="Total number of related records using this permit type.",
    )
    expired_document_count = fields.Integer(
        string="Expired Document Count",
        compute="_compute_document_counts",
        help="Number of expired records using this permit type.",
    )
    expiring_document_count = fields.Integer(
        string="Expiring Soon Count",
        compute="_compute_document_counts",
        help="Number of records approaching expiry.",
    )

    _fleetone_permit_type_code_company_uniq = models.Constraint(
        "unique(company_id, code)",
        "The permit type code must be unique per company.",
    )
    _fleetone_permit_type_name_company_uniq = models.Constraint(
        "unique(company_id, name)",
        "The permit type name must be unique per company.",
    )
    _fleetone_permit_type_default_validity_value_check = models.Constraint(
        "CHECK(default_validity_value >= 0)",
        "Default Validity Value must be greater than or equal to zero.",
    )
    _fleetone_permit_type_remind_before_days_check = models.Constraint(
        "CHECK(remind_before_days >= 0)",
        "Remind Before (Days) must be greater than or equal to zero.",
    )
    _fleetone_permit_type_grace_period_days_check = models.Constraint(
        "CHECK(grace_period_days >= 0)",
        "Grace Period (Days) must be greater than or equal to zero.",
    )
    _fleetone_permit_type_sequence_check = models.Constraint(
        "CHECK(sequence >= 0)",
        "Sequence must be greater than or equal to zero.",
    )

    @api.depends(
        "renewal_rule",
        "requires_expiry_date",
        "permit_scope",
        "mandatory_for_owned_unit",
        "mandatory_for_rented_unit",
        "mandatory_for_contracted_unit",
        "mandatory_for_driver",
        "mandatory_for_vendor",
    )
    def _compute_permit_flags(self):
        for record in self:
            record.is_expiring_type = (
                record.requires_expiry_date and record.renewal_rule != "non_expiring"
            )
            record.can_apply_to_unit = record.permit_scope in ("unit", "mixed")
            record.can_apply_to_employee = record.permit_scope in ("employee", "mixed")
            record.can_apply_to_vendor = record.permit_scope in ("vendor", "mixed")
            record.is_mandatory_anywhere = any([
                record.mandatory_for_owned_unit,
                record.mandatory_for_rented_unit,
                record.mandatory_for_contracted_unit,
                record.mandatory_for_driver,
                record.mandatory_for_vendor,
            ])

    def _compute_document_counts(self):
        UnitLicense = self.env["fleetone.unit.license"]
        EmployeeLicense = self.env["fleetone.employee.license"]

        unit_groups = UnitLicense.read_group(
            [("permit_type_id", "in", self.ids)],
            ["permit_type_id"],
            ["permit_type_id"],
        )
        employee_groups = EmployeeLicense.read_group(
            [("permit_type_id", "in", self.ids)],
            ["permit_type_id"],
            ["permit_type_id"],
        )
        unit_expired_groups = UnitLicense.read_group(
            [("permit_type_id", "in", self.ids), ("is_expired", "=", True)],
            ["permit_type_id"],
            ["permit_type_id"],
        )
        employee_expired_groups = EmployeeLicense.read_group(
            [("permit_type_id", "in", self.ids), ("is_expired", "=", True)],
            ["permit_type_id"],
            ["permit_type_id"],
        )
        unit_expiring_groups = UnitLicense.read_group(
            [("permit_type_id", "in", self.ids), ("is_expiring_soon", "=", True)],
            ["permit_type_id"],
            ["permit_type_id"],
        )
        employee_expiring_groups = EmployeeLicense.read_group(
            [("permit_type_id", "in", self.ids), ("is_expiring_soon", "=", True)],
            ["permit_type_id"],
            ["permit_type_id"],
        )

        unit_count_map = {
            group["permit_type_id"][0]: group["permit_type_id_count"]
            for group in unit_groups
            if group.get("permit_type_id")
        }
        employee_count_map = {
            group["permit_type_id"][0]: group["permit_type_id_count"]
            for group in employee_groups
            if group.get("permit_type_id")
        }
        unit_expired_map = {
            group["permit_type_id"][0]: group["permit_type_id_count"]
            for group in unit_expired_groups
            if group.get("permit_type_id")
        }
        employee_expired_map = {
            group["permit_type_id"][0]: group["permit_type_id_count"]
            for group in employee_expired_groups
            if group.get("permit_type_id")
        }
        unit_expiring_map = {
            group["permit_type_id"][0]: group["permit_type_id_count"]
            for group in unit_expiring_groups
            if group.get("permit_type_id")
        }
        employee_expiring_map = {
            group["permit_type_id"][0]: group["permit_type_id_count"]
            for group in employee_expiring_groups
            if group.get("permit_type_id")
        }

        for record in self:
            record.unit_permit_count = unit_count_map.get(record.id, 0)
            record.employee_permit_count = employee_count_map.get(record.id, 0)
            record.total_document_count = record.unit_permit_count + record.employee_permit_count
            record.expired_document_count = (
                unit_expired_map.get(record.id, 0) + employee_expired_map.get(record.id, 0)
            )
            record.expiring_document_count = (
                unit_expiring_map.get(record.id, 0) + employee_expiring_map.get(record.id, 0)
            )

    @api.constrains("default_validity_value", "renewal_rule")
    def _check_default_validity_value(self):
        for record in self:
            if record.renewal_rule in ("fixed_days", "fixed_months", "fixed_years") and record.default_validity_value <= 0:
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
                raise ValidationError(
                    _("Non Expiring renewal rule cannot require an expiry date.")
                )

    @api.constrains("mandatory_for_driver", "permit_scope")
    def _check_driver_scope_consistency(self):
        for record in self:
            if record.mandatory_for_driver and record.permit_scope not in ("employee", "mixed"):
                raise ValidationError(
                    _("A permit type marked as Mandatory for Driver must use scope Employee or Mixed.")
                )

    @api.constrains(
        "mandatory_for_owned_unit",
        "mandatory_for_rented_unit",
        "mandatory_for_contracted_unit",
        "permit_scope",
    )
    def _check_unit_scope_consistency(self):
        for record in self:
            if (
                record.mandatory_for_owned_unit
                or record.mandatory_for_rented_unit
                or record.mandatory_for_contracted_unit
            ) and record.permit_scope not in ("unit", "mixed"):
                raise ValidationError(
                    _("A permit type marked mandatory for units must use scope Unit / Vehicle or Mixed.")
                )

    @api.constrains("mandatory_for_vendor", "permit_scope")
    def _check_vendor_scope_consistency(self):
        for record in self:
            if record.mandatory_for_vendor and record.permit_scope not in ("vendor", "mixed"):
                raise ValidationError(
                    _("A permit type marked Mandatory for Vendor / Partner must use scope Vendor / Partner or Mixed.")
                )

    @api.constrains("code")
    def _check_code_format(self):
        for record in self:
            if record.code and not re.fullmatch(r"[A-Z0-9_./-]+", record.code):
                raise ValidationError(
                    _(
                        "Code may only contain uppercase letters, numbers, underscore (_), dash (-), slash (/), and dot (.)."
                    )
                )

    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals_list = []

        for vals in vals_list:
            prepared_vals = dict(vals)

            if prepared_vals.get("name"):
                prepared_vals["name"] = prepared_vals["name"].strip()

            if prepared_vals.get("code"):
                prepared_vals["code"] = self._sanitize_code(prepared_vals["code"])
            elif prepared_vals.get("name"):
                prepared_vals["code"] = self._generate_code_from_name(prepared_vals["name"])

            if not prepared_vals.get("company_id"):
                prepared_vals["company_id"] = self.env.company.id

            prepared_vals_list.append(prepared_vals)

        return super().create(prepared_vals_list)

    def write(self, vals):
        vals = dict(vals)

        if "name" in vals and vals.get("name"):
            vals["name"] = vals["name"].strip()

        if "code" in vals:
            vals["code"] = self._sanitize_code(vals.get("code"))
        elif "name" in vals and vals.get("name"):
            for record in self.filtered(lambda r: not r.code):
                super(FleetonePermitType, record).write({
                    "code": record._generate_code_from_name(vals["name"]),
                })

        return super().write(vals)

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        default_scope = self.env.context.get("default_permit_scope")
        if default_scope and "permit_scope" in fields_list:
            values["permit_scope"] = default_scope
        return values

    @api.model
    def name_create(self, name):
        name = (name or "").strip()
        if not name:
            raise UserError(_("Permit Type name is required."))
        record = self.create({
            "name": name,
            "code": self._generate_code_from_name(name),
        })
        return record.id, record.display_name

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = ["|", "|", ("name", operator, name), ("code", operator, name), ("description", operator, name)] + domain
        return super().name_search(name=name, domain=domain, operator=operator, limit=limit)

    def _sanitize_code(self, value):
        value = (value or "").strip().upper()
        value = re.sub(r"\s+", "_", value)
        value = re.sub(r"[^A-Z0-9_./-]", "", value)
        value = re.sub(r"_+", "_", value)
        value = value.strip("_")
        return value

    def _generate_code_from_name(self, name):
        sanitized = self._sanitize_code(name or "")
        if sanitized:
            return sanitized
        return "PERMIT_TYPE"

    def _get_validity_date_from(self, base_date=None, value=None, unit=None):
        self.ensure_one()
        start_date = base_date or fields.Date.context_today(self)
        validity_value = value if value is not None else self.default_validity_value
        validity_unit = unit or self.validity_unit

        if validity_value < 0:
            raise ValidationError(_("Validity value cannot be negative."))

        if validity_unit == "days":
            return fields.Date.add(start_date, days=validity_value)
        if validity_unit == "months":
            return fields.Date.add(start_date, months=validity_value)
        return fields.Date.add(start_date, years=validity_value)

    def _prepare_document_defaults(self):
        self.ensure_one()
        return {
            "permit_type_id": self.id,
            "name": self.name,
            "issued_by": self.authority_name or False,
        }

    def action_open_unit_permits(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Permits"),
            "res_model": "fleetone.unit.license",
            "view_mode": "list,form",
            "domain": [("permit_type_id", "=", self.id)],
            "context": {
                "default_permit_type_id": self.id,
                "default_name": self.name,
            },
        }

    def action_open_employee_permits(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Permits"),
            "res_model": "fleetone.employee.license",
            "view_mode": "list,form",
            "domain": [("permit_type_id", "=", self.id)],
            "context": {
                "default_permit_type_id": self.id,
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

            if record.renewal_rule in ("fixed_days", "fixed_months", "fixed_years") and record.default_validity_value <= 0:
                errors.append(_("Fixed validity rule requires a default validity value greater than zero."))

            if record.requires_vehicle_link and not record.can_apply_to_unit:
                errors.append(_("Requires Vehicle Link should only be used for permit types applicable to units."))

            if record.mandatory_for_driver and not record.can_apply_to_employee:
                errors.append(_("Mandatory for Driver requires an employee-applicable scope."))

            if (
                record.mandatory_for_owned_unit
                or record.mandatory_for_rented_unit
                or record.mandatory_for_contracted_unit
            ) and not record.can_apply_to_unit:
                errors.append(_("Unit mandatory options require a unit-applicable scope."))

            if record.mandatory_for_vendor and not record.can_apply_to_vendor:
                errors.append(_("Mandatory for Vendor / Partner requires a vendor-applicable scope."))

            if errors:
                raise ValidationError("\n".join(errors))
        return True

    def copy(self, default=None):
        default = dict(default or {})
        default.setdefault("name", _("%s (Copy)") % self.name)
        default.setdefault("code", _("%s_COPY") % self.code)
        return super().copy(default)

