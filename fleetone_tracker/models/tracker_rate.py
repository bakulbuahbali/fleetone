# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

import math
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetoneTrackerRate(models.Model):
    _name = "fleetone.tracker.rate"
    _description = "FleetOne Tracker Rate"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name, id"
    _rec_name = "display_name"

    _fleetone_tracker_rate_company_code_uniq = models.Constraint(
        "unique(company_id, code)",
        "Tracker Rate Code must be unique per company."
    )

    # =========================================================
    # Level 1 — Safe Core Fields
    # =========================================================

    active = fields.Boolean(
        string="Active",
        default=True,
        tracking=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Controls the display order of tracker rate records.",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
        index=True,
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )

    code = fields.Char(
        string="Rate Code",
        required=True,
        index=True,
        tracking=True,
        help="Technical and business code for the tracker rate.",
    )
    name = fields.Char(
        string="Rate Name",
        required=True,
        tracking=True,
    )
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        index=True,
    )
    note = fields.Text(
        string="Internal Notes",
        help="Internal notes about this billing/rate rule.",
    )

    is_default = fields.Boolean(
        string="Default Rate",
        default=False,
        tracking=True,
        help="Mark as the default tracker rate for the company.",
    )
    priority = fields.Integer(
        string="Priority",
        default=100,
        help=(
            "Lower number means higher priority when selecting an applicable rate "
            "automatically."
        ),
    )

    date_start = fields.Date(
        string="Valid From",
        tracking=True,
        help="Optional validity start date.",
    )
    date_end = fields.Date(
        string="Valid Until",
        tracking=True,
        help="Optional validity end date.",
    )

    rate_scope = fields.Selection(
        selection=[
            ("global", "Global"),
            ("location", "Specific Location"),
            ("location_type", "Location Type"),
        ],
        string="Rate Scope",
        required=True,
        default="global",
        tracking=True,
        help=(
            "Determines whether this rate applies globally, to one specific tracker "
            "location, or to a tracker location type."
        ),
    )
    location_id = fields.Many2one(
        comodel_name="fleetone.tracker.location",
        string="Tracker Location",
        tracking=True,
        help="Used when Rate Scope is Specific Location.",
    )
    location_type = fields.Selection(
        selection=[
            ("customer", "Customer"),
            ("vendor", "Vendor"),
            ("location", "Location"),
            ("shop", "Shop"),
            ("yard", "Yard"),
            ("other", "Other"),
        ],
        string="Location Type",
        tracking=True,
        help="Used when Rate Scope is Location Type.",
    )

    billing_enabled = fields.Boolean(
        string="Billing Enabled",
        default=True,
        tracking=True,
        help="Disable this rate if it should not generate any earned amount.",
    )
    billable_only = fields.Boolean(
        string="Billable Location Only",
        default=False,
        tracking=True,
        help=(
            "If enabled, this rate should only be applied to tracker locations that "
            "are marked as billing locations."
        ),
    )

    billing_uom = fields.Selection(
        selection=[
            ("hour", "Per Hour"),
            ("day", "Per Day"),
            ("week", "Per Week"),
            ("month", "Per Month"),
            ("fixed", "Fixed"),
        ],
        string="Billing Unit",
        required=True,
        default="day",
        tracking=True,
        help="Primary unit used for should-have-earned calculation.",
    )
    rate_amount = fields.Monetary(
        string="Rate Amount",
        required=True,
        currency_field="currency_id",
        tracking=True,
        help="Amount charged per billing unit.",
    )
    minimum_amount = fields.Monetary(
        string="Minimum Amount",
        currency_field="currency_id",
        help="Minimum earned amount for a single computation.",
    )
    maximum_amount = fields.Monetary(
        string="Maximum Amount",
        currency_field="currency_id",
        help="Optional maximum earned amount for a single computation.",
    )

    grace_period_minutes = fields.Integer(
        string="Grace Period (Minutes)",
        default=0,
        help="Duration under this threshold can be ignored before billing starts.",
    )
    minimum_billable_units = fields.Float(
        string="Minimum Billable Units",
        default=0.0,
        digits=(16, 4),
        help="Minimum billable quantity after rounding.",
    )
    maximum_billable_units = fields.Float(
        string="Maximum Billable Units",
        default=0.0,
        digits=(16, 4),
        help="Optional maximum billable quantity after rounding. Use 0 for unlimited.",
    )

    rounding_method = fields.Selection(
        selection=[
            ("exact", "Exact"),
            ("up", "Round Up"),
            ("down", "Round Down"),
            ("nearest", "Round to Nearest"),
        ],
        string="Rounding Method",
        required=True,
        default="up",
        tracking=True,
        help="Controls how billable units are rounded.",
    )
    rounding_interval = fields.Float(
        string="Rounding Interval",
        default=1.0,
        required=True,
        digits=(16, 4),
        help=(
            "Rounding block in billing units. Example: 1.0 hour, 0.5 hour, 1 day, "
            "1 week."
        ),
    )

    minimum_duration_hours = fields.Float(
        string="Minimum Duration (Hours)",
        default=0.0,
        digits=(16, 4),
        help="If actual duration is below this threshold, the record is not billable.",
    )
    maximum_duration_hours = fields.Float(
        string="Maximum Duration (Hours)",
        default=0.0,
        digits=(16, 4),
        help="Optional maximum considered duration in hours. Use 0 for unlimited.",
    )

    allow_manual_override = fields.Boolean(
        string="Allow Manual Override",
        default=True,
        help=(
            "Used by future UI/wizard flows to allow the operator to override "
            "suggested rates safely."
        ),
    )
    auto_apply_on_transfer = fields.Boolean(
        string="Auto Apply on Transfer",
        default=True,
        help=(
            "Indicates that new transfer/history entries may auto-suggest this rate "
            "when it matches the location and date."
        ),
    )

    # =========================================================
    # Level 2 — Safe Integration Placeholders / Preparation
    # =========================================================

    prepared_for_history_rating = fields.Boolean(
        string="Prepared for History Billing",
        default=True,
        help=(
            "Safe placeholder indicating that this rate is designed to be consumed "
            "later by tracker history earnings computation."
        ),
    )
    prepared_for_reporting = fields.Boolean(
        string="Prepared for Reporting",
        default=True,
        help=(
            "Safe placeholder indicating that this rate exposes enough metadata to be "
            "used later in reporting and dashboard layers."
        ),
    )
    prepared_for_contract_bridge = fields.Boolean(
        string="Prepared for Contract Bridge",
        default=False,
        help=(
            "Safe placeholder only. The actual contract-owned bridge must later live "
            "in the owning addon, not here."
        ),
    )

    # =========================================================
    # Compute
    # =========================================================

    @api.depends("code", "name")
    def _compute_display_name(self):
        for record in self:
            if record.code and record.name:
                record.display_name = "[%s] %s" % (record.code, record.name)
            else:
                record.display_name = record.code or record.name or False

    # =========================================================
    # Onchange
    # =========================================================

    @api.onchange("rate_scope")
    def _onchange_rate_scope(self):
        for record in self:
            if record.rate_scope == "global":
                record.location_id = False
                record.location_type = False
            elif record.rate_scope == "location":
                record.location_type = False
            elif record.rate_scope == "location_type":
                record.location_id = False

    @api.onchange("location_id")
    def _onchange_location_id(self):
        for record in self:
            location = record.location_id
            if not location:
                continue

            if record.rate_scope == "location" and location.is_billing_location:
                record.billable_only = True

    # =========================================================
    # Constraints
    # =========================================================

    @api.constrains("code")
    def _check_code(self):
        for record in self:
            if not record.code:
                continue

            normalized = record.code.strip()
            if not normalized:
                raise ValidationError(_("Rate Code cannot be empty or whitespace only."))

            invalid_chars = set('<>"\'`')
            if any(char in invalid_chars for char in normalized):
                raise ValidationError(
                    _("Rate Code contains invalid characters: < > \" ' `")
                )

    @api.constrains("date_start", "date_end")
    def _check_date_range(self):
        for record in self:
            if record.date_start and record.date_end and record.date_end < record.date_start:
                raise ValidationError(_("Valid Until cannot be earlier than Valid From."))

    @api.constrains("rate_scope", "location_id", "location_type")
    def _check_scope_consistency(self):
        for record in self:
            if record.rate_scope == "global":
                if record.location_id or record.location_type:
                    raise ValidationError(
                        _("Global rate must not set Tracker Location or Location Type.")
                    )

            elif record.rate_scope == "location":
                if not record.location_id:
                    raise ValidationError(
                        _("Specific Location scope requires Tracker Location.")
                    )
                if record.location_type:
                    raise ValidationError(
                        _("Specific Location scope must not set Location Type.")
                    )

            elif record.rate_scope == "location_type":
                if not record.location_type:
                    raise ValidationError(
                        _("Location Type scope requires Location Type.")
                    )
                if record.location_id:
                    raise ValidationError(
                        _("Location Type scope must not set Tracker Location.")
                    )

    @api.constrains(
        "rate_amount",
        "minimum_amount",
        "maximum_amount",
        "minimum_billable_units",
        "maximum_billable_units",
        "rounding_interval",
        "grace_period_minutes",
        "minimum_duration_hours",
        "maximum_duration_hours",
    )
    def _check_numeric_values(self):
        for record in self:
            if record.rate_amount < 0:
                raise ValidationError(_("Rate Amount cannot be negative."))
            if record.minimum_amount < 0:
                raise ValidationError(_("Minimum Amount cannot be negative."))
            if record.maximum_amount < 0:
                raise ValidationError(_("Maximum Amount cannot be negative."))
            if record.minimum_billable_units < 0:
                raise ValidationError(_("Minimum Billable Units cannot be negative."))
            if record.maximum_billable_units < 0:
                raise ValidationError(_("Maximum Billable Units cannot be negative."))
            if record.rounding_interval <= 0:
                raise ValidationError(_("Rounding Interval must be greater than zero."))
            if record.grace_period_minutes < 0:
                raise ValidationError(_("Grace Period cannot be negative."))
            if record.minimum_duration_hours < 0:
                raise ValidationError(_("Minimum Duration cannot be negative."))
            if record.maximum_duration_hours < 0:
                raise ValidationError(_("Maximum Duration cannot be negative."))

            if (
                record.maximum_amount
                and record.minimum_amount
                and record.maximum_amount < record.minimum_amount
            ):
                raise ValidationError(
                    _("Maximum Amount cannot be lower than Minimum Amount.")
                )

            if (
                record.maximum_billable_units
                and record.minimum_billable_units
                and record.maximum_billable_units < record.minimum_billable_units
            ):
                raise ValidationError(
                    _("Maximum Billable Units cannot be lower than Minimum Billable Units.")
                )

            if (
                record.maximum_duration_hours
                and record.minimum_duration_hours
                and record.maximum_duration_hours < record.minimum_duration_hours
            ):
                raise ValidationError(
                    _("Maximum Duration cannot be lower than Minimum Duration.")
                )

    @api.constrains("is_default", "company_id", "active")
    def _check_single_default(self):
        for record in self.filtered(lambda r: r.is_default and r.active):
            others = self.search_count([
                ("id", "!=", record.id),
                ("company_id", "=", record.company_id.id),
                ("is_default", "=", True),
                ("active", "=", True),
            ])
            if others:
                raise ValidationError(
                    _("Only one active Default Tracker Rate is allowed per company.")
                )

    # =========================================================
    # ORM Overrides
    # =========================================================

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            code = (vals.get("code") or "").strip()
            if code:
                vals["code"] = code.upper()

            if vals.get("rate_scope") == "global":
                vals.setdefault("location_id", False)
                vals.setdefault("location_type", False)
            elif vals.get("rate_scope") == "location":
                vals.setdefault("location_type", False)
            elif vals.get("rate_scope") == "location_type":
                vals.setdefault("location_id", False)

        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)

        if "code" in vals and vals.get("code"):
            vals["code"] = vals["code"].strip().upper()

        if vals.get("rate_scope") == "global":
            vals.setdefault("location_id", False)
            vals.setdefault("location_type", False)
        elif vals.get("rate_scope") == "location":
            vals.setdefault("location_type", False)
        elif vals.get("rate_scope") == "location_type":
            vals.setdefault("location_id", False)

        return super().write(vals)

    # =========================================================
    # Name Search / Display
    # =========================================================

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])

        if name:
            domain = [
                "|",
                "|",
                ("code", operator, name),
                ("name", operator, name),
                ("display_name", operator, name),
            ] + domain

        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    # =========================================================
    # Core Selection Logic
    # =========================================================

    def _is_date_applicable(self, target_date=False):
        self.ensure_one()
        target_date = target_date or fields.Date.context_today(self)

        if self.date_start and target_date < self.date_start:
            return False
        if self.date_end and target_date > self.date_end:
            return False
        return True

    def _matches_location(self, location=False):
        self.ensure_one()

        if not location:
            return self.rate_scope == "global"

        if self.billable_only and not location.is_billing_location:
            return False

        if self.rate_scope == "global":
            return True

        if self.rate_scope == "location":
            return self.location_id.id == location.id

        if self.rate_scope == "location_type":
            return self.location_type == location.location_type

        return False

    def _is_applicable_for_location(self, location=False, target_date=False):
        self.ensure_one()
        return self.active and self.billing_enabled and self._is_date_applicable(target_date) and self._matches_location(location)

    @api.model
    def _find_applicable_rate(self, location=False, target_date=False, company=False):
        """
        Safe helper to locate the best applicable rate.
        This method intentionally avoids hard dependencies on future addon fields.
        """
        company = company or self.env.company
        target_date = target_date or fields.Date.context_today(self)

        domain = [
            ("company_id", "=", company.id),
            ("active", "=", True),
            ("billing_enabled", "=", True),
            "|",
            ("date_start", "=", False),
            ("date_start", "<=", target_date),
            "|",
            ("date_end", "=", False),
            ("date_end", ">=", target_date),
        ]

        candidates = self.search(domain, order="priority asc, sequence asc, code asc, id asc")
        for rate in candidates:
            if rate._matches_location(location):
                return rate
        return self.env["fleetone.tracker.rate"]

    # =========================================================
    # Duration / Quantity / Amount Helpers
    # =========================================================

    @api.model
    def _normalize_datetime(self, value):
        if not value:
            return False
        return fields.Datetime.to_datetime(value)

    @api.model
    def _get_duration_hours(self, start_datetime, end_datetime):
        start_dt = self._normalize_datetime(start_datetime)
        end_dt = self._normalize_datetime(end_datetime)

        if not start_dt or not end_dt:
            return 0.0
        if end_dt <= start_dt:
            return 0.0

        duration = end_dt - start_dt
        return duration.total_seconds() / 3600.0

    def _apply_duration_limits(self, duration_hours):
        self.ensure_one()

        duration_hours = max(duration_hours or 0.0, 0.0)

        if self.grace_period_minutes:
            grace_hours = self.grace_period_minutes / 60.0
            if duration_hours <= grace_hours:
                return 0.0
            duration_hours -= grace_hours

        if self.minimum_duration_hours and duration_hours < self.minimum_duration_hours:
            return 0.0

        if self.maximum_duration_hours and duration_hours > self.maximum_duration_hours:
            duration_hours = self.maximum_duration_hours

        return duration_hours

    def _convert_duration_to_units(self, duration_hours):
        self.ensure_one()

        if not duration_hours or duration_hours <= 0:
            return 0.0

        if self.billing_uom == "hour":
            return duration_hours
        if self.billing_uom == "day":
            return duration_hours / 24.0
        if self.billing_uom == "week":
            return duration_hours / (24.0 * 7.0)
        if self.billing_uom == "month":
            return duration_hours / (24.0 * 30.0)
        if self.billing_uom == "fixed":
            return 1.0

        return 0.0

    def _apply_rounding(self, raw_units):
        self.ensure_one()

        if raw_units <= 0:
            return 0.0

        if self.billing_uom == "fixed":
            return 1.0

        interval = self.rounding_interval or 1.0
        quotient = raw_units / interval

        if self.rounding_method == "exact":
            rounded_units = raw_units
        elif self.rounding_method == "up":
            rounded_units = math.ceil(quotient) * interval
        elif self.rounding_method == "down":
            rounded_units = math.floor(quotient) * interval
        elif self.rounding_method == "nearest":
            rounded_units = round(quotient) * interval
        else:
            rounded_units = raw_units

        if rounded_units < 0:
            rounded_units = 0.0

        return rounded_units

    def _apply_unit_limits(self, units):
        self.ensure_one()

        units = max(units or 0.0, 0.0)

        if self.minimum_billable_units and units < self.minimum_billable_units:
            units = self.minimum_billable_units

        if self.maximum_billable_units and units > self.maximum_billable_units:
            units = self.maximum_billable_units

        return units

    def _compute_amount_from_units(self, units, rate_amount=False):
        self.ensure_one()

        if not self.billing_enabled:
            return 0.0

        effective_rate = self.rate_amount if rate_amount is False else rate_amount
        amount = (units or 0.0) * (effective_rate or 0.0)

        if self.minimum_amount and amount < self.minimum_amount and units > 0:
            amount = self.minimum_amount

        if self.maximum_amount and amount > self.maximum_amount:
            amount = self.maximum_amount

        return amount

    def compute_billing_result(
        self,
        start_datetime,
        end_datetime,
        location=False,
        manual_rate_amount=False,
    ):
        """
        Standalone billing helper for tracker history / summary logic.

        Returns a pure dict so future addons and reports can consume it safely.
        """
        self.ensure_one()

        duration_hours = self._get_duration_hours(start_datetime, end_datetime)
        limited_duration_hours = self._apply_duration_limits(duration_hours)
        raw_units = self._convert_duration_to_units(limited_duration_hours)
        rounded_units = self._apply_rounding(raw_units)
        billable_units = self._apply_unit_limits(rounded_units)
        earned_amount = self._compute_amount_from_units(
            billable_units,
            rate_amount=manual_rate_amount,
        )

        location_match = True
        if location:
            location_match = self._matches_location(location)

        return {
            "rate_id": self.id,
            "rate_code": self.code,
            "rate_name": self.name,
            "company_id": self.company_id.id,
            "currency_id": self.currency_id.id,
            "location_id": location.id if location else False,
            "is_location_match": location_match,
            "billing_enabled": self.billing_enabled,
            "billing_uom": self.billing_uom,
            "rounding_method": self.rounding_method,
            "rounding_interval": self.rounding_interval,
            "duration_hours": duration_hours,
            "effective_duration_hours": limited_duration_hours,
            "raw_units": raw_units,
            "rounded_units": rounded_units,
            "billable_units": billable_units,
            "rate_amount": manual_rate_amount if manual_rate_amount is not False else self.rate_amount,
            "earned_amount": earned_amount,
            "minimum_amount": self.minimum_amount,
            "maximum_amount": self.maximum_amount,
            "grace_period_minutes": self.grace_period_minutes,
        }

    def compute_should_have_earned(
        self,
        start_datetime,
        end_datetime,
        location=False,
        manual_rate_amount=False,
    ):
        self.ensure_one()
        result = self.compute_billing_result(
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            location=location,
            manual_rate_amount=manual_rate_amount,
        )
        return result.get("earned_amount", 0.0)

    # =========================================================
    # Snapshot / Payload Helpers
    # =========================================================

    def _prepare_rate_snapshot_vals(self):
        self.ensure_one()
        return {
            "tracker_rate_id": self.id,
            "tracker_rate_code": self.code,
            "tracker_rate_name": self.name,
            "tracker_rate_scope": self.rate_scope,
            "tracker_billing_uom": self.billing_uom,
            "tracker_rate_amount": self.rate_amount,
            "tracker_rounding_method": self.rounding_method,
            "tracker_rounding_interval": self.rounding_interval,
            "tracker_minimum_amount": self.minimum_amount,
        }

    def _prepare_rate_export_payload(self):
        self.ensure_one()
        return {
            "id": self.id,
            "company_id": self.company_id.id,
            "company_name": self.company_id.display_name,
            "code": self.code,
            "name": self.name,
            "active": self.active,
            "rate_scope": self.rate_scope,
            "location_id": self.location_id.id or False,
            "location_code": self.location_id.code if self.location_id else False,
            "location_type": self.location_type,
            "billing_enabled": self.billing_enabled,
            "billable_only": self.billable_only,
            "billing_uom": self.billing_uom,
            "rate_amount": self.rate_amount,
            "minimum_amount": self.minimum_amount,
            "maximum_amount": self.maximum_amount,
            "grace_period_minutes": self.grace_period_minutes,
            "minimum_billable_units": self.minimum_billable_units,
            "maximum_billable_units": self.maximum_billable_units,
            "rounding_method": self.rounding_method,
            "rounding_interval": self.rounding_interval,
            "date_start": self.date_start.isoformat() if self.date_start else False,
            "date_end": self.date_end.isoformat() if self.date_end else False,
        }

    # =========================================================
    # Smart Actions
    # =========================================================

    def action_set_as_default(self):
        for record in self:
            existing_defaults = self.search([
                ("company_id", "=", record.company_id.id),
                ("is_default", "=", True),
                ("id", "!=", record.id),
            ])
            if existing_defaults:
                existing_defaults.write({"is_default": False})
            record.write({"is_default": True})
        return True

    def action_open_tracker_history(self):
        """
        Safe action stub. We do not depend on a direct inverse field now.
        Future tracker_history integration can later refine this domain if the
        history model stores tracker_rate_id or snapshot columns.
        """
        self.ensure_one()
        action = self.env.ref(
            "fleetone_tracker.action_fleetone_tracker_history",
            raise_if_not_found=False,
        )
        if not action:
            return True

        result = action.read()[0]
        result["context"] = {
            "search_default_tracker_rate_code": self.code,
            "default_tracker_rate_code": self.code,
        }
        return result

    # =========================================================
    # Level 3 — Future Integration Hook Remarks
    # =========================================================

    # =========================================================
    # FUTURE INTEGRATION HOOKS
    # =========================================================
    # TODO[FleetOne]:
    # Target addon: fleetone_tracker
    # Suggested future file: models/tracker_history_inherit_rate.py
    # Candidate logic:
    # - Add explicit Many2one tracker_rate_id on fleetone.tracker.history
    # - Persist snapshot columns produced by _prepare_rate_snapshot_vals()
    # - Use compute_billing_result() during transfer/history close-out
    # Warning:
    # - DO NOT add hard dependency here until tracker_history final fields are verified.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_contract
    # Suggested future file: fleetone_contract/models/tracker_rate_inherit.py
    # Candidate logic:
    # - Contract-owned pricing bridge
    # - Advanced commercial rules, SLA pricing, customer-specific overrides
    # Warning:
    # - The bridge must live in fleetone_contract as the owning addon, not here.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_reporting / fleetone_dashboard
    # Suggested future files:
    # - fleetone_reporting/models/tracker_rate_report_bridge.py
    # - fleetone_dashboard/models/tracker_rate_dashboard_bridge.py
    # Candidate logic:
    # - Revenue leakage analysis
    # - Should-have-earned versus actual earned KPI
    # - Location profitability breakdown
    # Warning:
    # - Keep reporting-specific aggregates out of this core model for now.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_integration
    # Suggested future file: fleetone_integration/models/tracker_rate_inherit.py
    # Candidate logic:
    # - External export/import mapping
    # - ERP billing profile sync
    # Warning:
    # - Integration-owned technical fields must live in the owning addon.

