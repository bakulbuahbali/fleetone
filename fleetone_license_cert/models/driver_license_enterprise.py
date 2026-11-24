# -*- coding: utf-8 -*-
"""Canonical Driver-profile integration and legacy Driver handoff compatibility."""

from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetOneDriverLicenseEnterprise(models.Model):
    _inherit = "fleetone.driver.license"

    # Canonical FleetOne Driver relation reclaimed from addon #7.
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver Profile",
        required=True,
        index=True,
        ondelete="restrict",
        tracking=True,
        help="Canonical FleetOne Driver profile that owns this license.",
    )

    driver_status = fields.Selection(
        [("active", "Active"), ("on_leave", "On Leave"),
         ("suspended", "Suspended"), ("inactive", "Inactive")],
        compute="_compute_profile_driver_status", store=True, readonly=True,
        string="Driver Status",
        help="Current status from the canonical Driver Profile, not a creation-time snapshot.",
    )

    @api.depends("driver_id", "driver_id.state", "driver_id.active", "driver_id.date_terminated")
    def _compute_profile_driver_status(self):
        for record in self:
            driver = record.driver_id
            if not driver or not driver.active or driver.date_terminated:
                record.driver_status = "inactive"
            else:
                record.driver_status = {"draft": "inactive", "terminated": "inactive"}.get(driver.state, driver.state)

    # Preserved fields from the original Driver-owned license contract.
    license_number = fields.Char(
        related="reference",
        string="Number / Reference",
        readonly=False,
        store=True,
        index=True,
        help="Compatibility alias for the license number used by the original Driver addon.",
    )
    issuing_authority = fields.Char(
        string="Issuing Authority (Text)",
        tracking=True,
        help="Free-text authority retained for legacy/import compatibility; use Authority partner when possible.",
    )
    is_certification = fields.Boolean(
        string="Is Certification",
        default=False,
        readonly=True,
        help="Compatibility flag. Records in this model are licenses; certifications use Driver Certification.",
    )
    days_to_expire = fields.Integer(
        related="days_to_expiry",
        string="Days to Expire",
        store=True,
        readonly=True,
    )
    is_due_soon = fields.Boolean(
        related="is_expiring",
        string="Due Soon",
        store=True,
        readonly=True,
    )

    @api.depends("name", "reference", "serial_number", "driver_id", "license_type_id")
    def _compute_display_name(self):
        for record in self:
            type_name = record.license_type_id.name if record.license_type_id else ""
            driver_name = record.driver_id.name if record.driver_id else record.employee_id.name
            number = record.reference or record.serial_number or ""
            parts = [part for part in [type_name, driver_name, number] if part]
            record.display_name = " - ".join(parts) or record.name or record.code or _("Driver License")

    @api.constrains("issue_date", "expiry_date")
    def _check_dates(self):
        for record in self:
            if record.issue_date and record.expiry_date and record.expiry_date < record.issue_date:
                raise ValidationError(_("Expiry Date cannot be earlier than Issue Date."))

    @api.constrains("license_number")
    def _check_license_number(self):
        for record in self:
            if record.license_number is not False and record.license_number is not None:
                if record.license_number and not record.license_number.strip():
                    raise ValidationError(_("License Number cannot contain only whitespace."))

    def _compute_expiration_status(self):
        """Compatibility method retained from Driver #7 handoff."""
        return self._compute_expiry_metrics()

    @api.model
    def _domain_expiring_within(self, days=30):
        days = max(int(days or 0), 0)
        today = fields.Date.context_today(self)
        return [
            ("active", "=", True),
            ("expiry_date", "!=", False),
            ("expiry_date", ">=", today),
            ("expiry_date", "<=", today + timedelta(days=days)),
        ]

    @api.onchange("issue_date")
    def _onchange_issue_date(self):
        for record in self:
            if record.issue_date and not record.effective_date:
                record.effective_date = record.issue_date

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for record in self:
            if not record.driver_id:
                continue
            record.employee_id = record.driver_id.employee_id
            record.partner_id = record.driver_id.partner_id
            state_map = {"terminated": "inactive", "draft": "inactive"}
            record.driver_status = state_map.get(record.driver_id.state, record.driver_id.state)
            record.company_id = record.driver_id.company_id

    @api.onchange("license_type_id")
    def _onchange_license_type_id(self):
        for record in self:
            if not record.license_type_id:
                continue
            record.reminder_days = record.license_type_id.default_reminder_days
            if record.license_type_id.country_id:
                record.country_id = record.license_type_id.country_id

    @api.constrains("driver_id", "employee_id", "company_id")
    def _check_driver_employee_consistency(self):
        for record in self:
            driver = record.driver_id
            if not driver:
                raise ValidationError(_("A FleetOne Driver Profile is required."))
            if not driver.is_driver:
                raise ValidationError(_("The selected FleetOne profile is not marked as a Driver."))
            if driver.company_id != record.company_id:
                raise ValidationError(_("Driver Profile and Driver License must belong to the same company."))
            if driver.employee_id and record.employee_id != driver.employee_id:
                raise ValidationError(_("Employee does not match the selected FleetOne Driver Profile."))

    @api.model
    def _resolve_driver_from_vals(self, vals):
        Driver = self.env["fleetone.driver"]
        if vals.get("driver_id"):
            return Driver.browse(vals["driver_id"])
        if vals.get("employee_id"):
            return Driver.search([("employee_id", "=", vals["employee_id"])], limit=1)
        return Driver

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            driver = self._resolve_driver_from_vals(vals)
            if not driver:
                raise ValidationError(
                    _("Create or link the FleetOne Driver Profile before creating a driver license.")
                )
            vals["driver_id"] = driver.id
            vals["employee_id"] = driver.employee_id.id
            vals.setdefault("partner_id", driver.partner_id.id)
            vals["company_id"] = driver.company_id.id
            vals.pop("driver_status", None)
            if vals.get("license_type_id"):
                license_type = self.env["fleetone.license.type"].browse(vals["license_type_id"])
                vals.setdefault("reminder_days", license_type.default_reminder_days)
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if "driver_id" in vals:
            driver = self.env["fleetone.driver"].browse(vals["driver_id"])
            vals["employee_id"] = driver.employee_id.id
            vals["partner_id"] = driver.partner_id.id
            vals["company_id"] = driver.company_id.id
        return super().write(vals)

    def action_open_driver(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.display_name,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_receive_document(self):
        self._lc_require_officer()
        return super().action_receive_document()

