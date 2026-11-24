# -*- coding: utf-8 -*-
"""Compatibility lifecycle API for the original FleetOne #9 license mixin.

The canonical lifecycle implementation already lives in predecessor addon
fleetone_license_cert.  This abstract model preserves the published #9 API
without creating a second workflow engine.
"""

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FleetoneLicenseMixin(models.AbstractModel):
    _name = "fleetone.license.mixin"
    _description = "FleetOne Vehicle License Compatibility Mixin"
    _inherit = [
        "fleetone.license.cert.mixin",
        "fleetone.vehicle.license.access.mixin",
    ]
    _order = "expiry_date asc, id desc"

    code = fields.Char(
        string="Code",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
        help="Stable FleetOne internal document code generated from a sequence.",
    )
    license_number = fields.Char(
        string="License / Permit Number",
        required=True,
        index=True,
        tracking=True,
        help="Official number printed on the vehicle license, registration or permit.",
    )
    renewal_date = fields.Date(
        string="Renewal Date",
        tracking=True,
        help="Date of the latest completed renewal. Kept for #9 API compatibility.",
    )
    issued_by = fields.Char(
        string="Issued By",
        tracking=True,
        help="Human-readable issuing authority retained for legacy integrations.",
    )
    issuing_location = fields.Char(
        string="Issuing Location",
        tracking=True,
        help="Office/location that issued the document.",
    )
    is_suspended = fields.Boolean(
        string="Suspended",
        compute="_compute_license_lifecycle_fields",
        store=True,
        readonly=True,
        index=True,
    )
    is_cancelled = fields.Boolean(
        string="Cancelled",
        compute="_compute_license_lifecycle_fields",
        store=True,
        readonly=True,
        index=True,
    )
    status = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("expiring", "Expiring Soon"),
            ("expired", "Expired"),
            ("suspended", "Suspended"),
            ("cancelled", "Cancelled"),
            ("archived", "Archived"),
        ],
        compute="_compute_license_lifecycle_fields",
        store=True,
        readonly=True,
        index=True,
        string="Legacy Status",
        help="Compatibility status mapped from the canonical lifecycle and expiry status.",
    )
    is_expiring_soon = fields.Boolean(
        string='Expiry Reminder Due',
        related="is_expiring",
        store=True,
        readonly=True,
    )
    expiry_alert_date = fields.Date(
        string="Expiry Alert Date",
        compute="_compute_expiry_alert_date",
        store=True,
        readonly=True,
    )
    last_status_check_date = fields.Date(
        string="Last Status Check Date",
        compute="_compute_last_status_check_date",
        store=True,
        readonly=True,
    )

    @api.depends("expiry_date", "reminder_days")
    def _compute_last_status_check_date(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.last_status_check_date = today

    @api.depends("expiry_date", "reminder_days")
    def _compute_expiry_alert_date(self):
        for record in self:
            if record.expiry_date:
                record.expiry_alert_date = fields.Date.subtract(
                    record.expiry_date,
                    days=max(record._get_expiring_threshold_days(), 0),
                )
            else:
                record.expiry_alert_date = False

    @api.depends("active", "state", "expiry_status")
    def _compute_license_lifecycle_fields(self):
        for record in self:
            record.is_suspended = record.state == "suspended"
            record.is_cancelled = record.state == "cancel"
            if not record.active:
                status = "archived"
            elif record.state == "cancel":
                status = "cancelled"
            elif record.state == "suspended":
                status = "suspended"
            elif record.expiry_status == "expired" or record.state == "expired":
                status = "expired"
            elif record.expiry_status == "expiring":
                status = "expiring"
            elif record.state == "draft":
                status = "draft"
            else:
                status = "active"
            record.status = status

    @api.constrains("name", "license_number")
    def _check_required_text_values(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError(_("Document Name must not be empty."))
            if not (record.license_number or "").strip():
                raise ValidationError(_("License / Permit Number must not be empty."))

    @api.constrains("issue_date", "expiry_date")
    def _check_issue_and_expiry_date(self):
        for record in self:
            if record.issue_date and record.expiry_date and record.expiry_date < record.issue_date:
                raise ValidationError(_("Expiry Date cannot be earlier than Issue Date."))

    @api.constrains("renewal_date", "issue_date", "expiry_date")
    def _check_renewal_date_consistency(self):
        for record in self:
            if record.renewal_date and record.issue_date and record.renewal_date < record.issue_date:
                raise ValidationError(_("Renewal Date cannot be earlier than Issue Date."))
            if record.renewal_date and record.expiry_date and record.renewal_date > record.expiry_date:
                raise ValidationError(_("Renewal Date cannot be later than Expiry Date."))

    @api.constrains("state", "active")
    def _check_state_flags_consistency(self):
        # The canonical state is authoritative; compatibility booleans are computed.
        return True

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for vals in vals_list:
            values = dict(vals)
            if values.get("license_number"):
                values["license_number"] = values["license_number"].strip()
            if not values.get("reference") and values.get("license_number"):
                values["reference"] = values["license_number"]
            if not values.get("name"):
                values["name"] = self._build_default_name_from_vals(values)
            if not values.get("code"):
                generated = self._generate_mixin_code(values)
                if generated:
                    values["code"] = generated
            prepared.append(values)
        return super().create(prepared)

    def write(self, vals):
        values = dict(vals)
        if values.get("license_number"):
            values["license_number"] = values["license_number"].strip()
            values.setdefault("reference", values["license_number"])
        return super().write(values)

    # Original #9 lifecycle API preserved as wrappers over the canonical #8 lifecycle.
    def action_mark_active(self):
        return self.action_activate_record()

    def action_mark_suspended(self):
        return self.action_suspend_record()

    def action_mark_cancelled(self):
        return self.action_cancel_record()

    def action_reset_to_draft(self):
        return self.action_set_to_draft()

    def action_archive_document(self):
        self._vl_require_manager()
        self._lc_internal().write({"active": False})
        return True

    def action_restore_document(self):
        self._vl_require_manager()
        self._lc_internal().write({"active": True})
        return True

    def action_renew_document(self, renewal_date=None, new_expiry_date=None):
        renewal_day = renewal_date or fields.Date.context_today(self)
        result = self.action_renew_record(
            expiry_date=new_expiry_date,
            issue_date=renewal_day,
            effective_date=renewal_day,
            reason=_("Renewed through FleetOne License compatibility API"),
        )
        self._lc_internal().write({"renewal_date": renewal_day})
        return result

    def _get_expiring_threshold_days(self):
        self.ensure_one()
        raw = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_license.expiring_soon_days", "30"
        )
        try:
            return max(int(raw or 30), 0)
        except (TypeError, ValueError):
            return 30

    def _is_within_expiring_threshold(self, days_to_expiry):
        return days_to_expiry >= 0 and days_to_expiry <= self._get_expiring_threshold_days()

    def _generate_mixin_code(self, vals):
        return False

    def _build_default_name_from_vals(self, vals):
        return _("New Vehicle License / Permit")

    def _get_display_status_label(self):
        self.ensure_one()
        return dict(self._fields["status"].selection).get(self.status, self.status or "")

    def _get_days_to_expiry_text(self):
        self.ensure_one()
        if not self.expiry_date:
            return _("No expiry")
        return _("%s day(s)") % self.days_to_expiry

    def _is_expired_today(self):
        self.ensure_one()
        return bool(self.expiry_date and self.expiry_date < fields.Date.context_today(self))

    def _is_expiring_today_or_soon(self):
        self.ensure_one()
        return bool(self.expiry_date and not self._is_expired_today() and self.is_expiring_soon)

    @api.model
    def _cron_refresh_lifecycle_status(self):
        result = self._cron_update_expiry_state()
        records = self.sudo().search([("active", "in", [True, False])])
        if records:
            records._compute_license_lifecycle_fields()
            records._compute_last_status_check_date()
        return result

