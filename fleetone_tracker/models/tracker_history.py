# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetoneTrackerHistory(models.Model):
    _name = "fleetone.tracker.history"
    _description = "FleetOne Tracker History"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start_datetime desc, sequence, code, id"
    _rec_name = "display_name"

    _fleetone_tracker_history_company_code_uniq = models.Constraint(
        "unique(company_id, code)",
        "Tracker History Code must be unique per company."
    )

    _WORKFLOW_FIELDS = {
        "tracker_unit_id",
        "source_location_id",
        "location_id",
        "start_datetime",
        "end_datetime",
        "state",
        "close_reason",
        "start_meter_value",
        "end_meter_value",
    }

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
        help="Controls the display order of tracker history records.",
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
        string="History Code",
        required=True,
        index=True,
        tracking=True,
        help="Unique history transaction code.",
    )
    name = fields.Char(
        string="History Name",
        required=True,
        tracking=True,
    )
    display_name = fields.Char(
        string="Display Name",
        compute="_compute_display_name",
        store=True,
        index=True,
    )

    state = fields.Selection(
        selection=[
            ("open", "Open"),
            ("closed", "Closed"),
            ("cancel", "Cancelled"),
        ],
        string="Status",
        required=True,
        default="open",
        index=True,
        tracking=True,
        help="Operational state of the tracker history record.",
    )
    close_reason = fields.Selection(
        selection=[
            ("transfer", "Transfer"),
            ("manual", "Manual Close"),
            ("return", "Return"),
            ("repair", "Repair / Service"),
            ("billing_cutoff", "Billing Cutoff"),
            ("cancel", "Cancelled"),
            ("other", "Other"),
        ],
        string="Close Reason",
        tracking=True,
    )

    tracker_unit_id = fields.Many2one(
        comodel_name="fleetone.tracker.unit",
        string="Tracker Unit",
        required=True,
        index=True,
        tracking=True,
        help="Tracker unit for which this location history is recorded.",
    )

    source_location_id = fields.Many2one(
        comodel_name="fleetone.tracker.location",
        string="Source Location",
        tracking=True,
        help="Previous location before the unit moved into this history location.",
    )
    source_location_code = fields.Char(
        string="Source Location Code Snapshot",
        readonly=True,
        copy=False,
    )
    source_location_name = fields.Char(
        string="Source Location Name Snapshot",
        readonly=True,
        copy=False,
    )

    location_id = fields.Many2one(
        comodel_name="fleetone.tracker.location",
        string="Location",
        required=True,
        index=True,
        tracking=True,
        help="Location where the unit is assigned/parked during this history period.",
    )
    location_code = fields.Char(
        string="Location Code Snapshot",
        readonly=True,
        copy=False,
    )
    location_name = fields.Char(
        string="Location Name Snapshot",
        readonly=True,
        copy=False,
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
        string="Location Type Snapshot",
        readonly=True,
        copy=False,
    )
    location_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Location Partner Snapshot",
        readonly=True,
        copy=False,
    )

    start_datetime = fields.Datetime(
        string="Start Datetime",
        required=True,
        default=lambda self: fields.Datetime.now(),
        index=True,
        tracking=True,
        help="Datetime when the unit entered this location history period.",
    )
    end_datetime = fields.Datetime(
        string="End Datetime",
        tracking=True,
        help="Datetime when the unit left this location history period.",
    )

    opened_by_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Opened By",
        default=lambda self: self.env.user,
        readonly=True,
        copy=False,
    )
    closed_by_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Closed By",
        readonly=True,
        copy=False,
    )

    transfer_reference = fields.Char(
        string="Transfer Reference",
        index=True,
        help="Operational reference from a wizard, external document, or manual process.",
    )
    transfer_note = fields.Text(
        string="Transfer / Operational Note",
        help="Operational notes for this history entry.",
    )

    start_meter_value = fields.Float(
        string="Start Meter",
        digits=(16, 4),
        help="Optional start odometer/hour meter snapshot.",
    )
    end_meter_value = fields.Float(
        string="End Meter",
        digits=(16, 4),
        help="Optional end odometer/hour meter snapshot.",
    )
    meter_difference = fields.Float(
        string="Meter Difference",
        compute="_compute_meter_difference",
        store=True,
        digits=(16, 4),
    )

    duration_hours = fields.Float(
        string="Duration (Hours)",
        compute="_compute_duration_hours",
        store=True,
        digits=(16, 4),
    )
    is_closed = fields.Boolean(
        string="Is Closed",
        compute="_compute_is_closed",
        store=True,
    )
    is_billable_candidate = fields.Boolean(
        string="Billable Candidate",
        compute="_compute_is_billable_candidate",
        store=True,
        help="True when the history record has complete data to run billing computation.",
    )

    # =========================================================
    # Billing / Rate Fields
    # =========================================================

    tracker_rate_id = fields.Many2one(
        comodel_name="fleetone.tracker.rate",
        string="Tracker Rate",
        tracking=True,
        help="Applied rate used to compute should-have-earned for this history record.",
    )
    tracker_rate_code = fields.Char(
        string="Rate Code Snapshot",
        readonly=True,
        copy=False,
    )
    tracker_rate_name = fields.Char(
        string="Rate Name Snapshot",
        readonly=True,
        copy=False,
    )
    tracker_rate_scope = fields.Selection(
        selection=[
            ("global", "Global"),
            ("location", "Specific Location"),
            ("location_type", "Location Type"),
        ],
        string="Rate Scope Snapshot",
        readonly=True,
        copy=False,
    )
    tracker_billing_uom = fields.Selection(
        selection=[
            ("hour", "Per Hour"),
            ("day", "Per Day"),
            ("week", "Per Week"),
            ("month", "Per Month"),
            ("fixed", "Fixed"),
        ],
        string="Billing Unit Snapshot",
        readonly=True,
        copy=False,
    )
    tracker_rate_amount = fields.Monetary(
        string="Rate Amount Snapshot",
        currency_field="currency_id",
        readonly=True,
        copy=False,
    )
    tracker_rounding_method = fields.Selection(
        selection=[
            ("exact", "Exact"),
            ("up", "Round Up"),
            ("down", "Round Down"),
            ("nearest", "Round to Nearest"),
        ],
        string="Rounding Method Snapshot",
        readonly=True,
        copy=False,
    )
    tracker_rounding_interval = fields.Float(
        string="Rounding Interval Snapshot",
        digits=(16, 4),
        readonly=True,
        copy=False,
    )
    tracker_minimum_amount = fields.Monetary(
        string="Minimum Amount Snapshot",
        currency_field="currency_id",
        readonly=True,
        copy=False,
    )

    manual_rate_override = fields.Boolean(
        string="Manual Rate Override",
        default=False,
        help="Enable manual override for applied rate amount.",
    )
    manual_rate_amount = fields.Monetary(
        string="Manual Rate Amount",
        currency_field="currency_id",
        help="Optional manual rate amount used when manual override is enabled.",
    )
    effective_duration_hours = fields.Float(
        string="Effective Duration (Hours)",
        digits=(16, 4),
        readonly=True,
        copy=False,
    )
    raw_billable_units = fields.Float(
        string="Raw Billable Units",
        digits=(16, 4),
        readonly=True,
        copy=False,
    )
    rounded_billable_units = fields.Float(
        string="Rounded Billable Units",
        digits=(16, 4),
        readonly=True,
        copy=False,
    )
    billable_units = fields.Float(
        string="Billable Units",
        digits=(16, 4),
        readonly=True,
        copy=False,
    )
    should_have_earned = fields.Monetary(
        string="Should Have Earned",
        currency_field="currency_id",
        readonly=True,
        copy=False,
        help="Expected earned amount based on the applied tracker rate.",
    )
    earnings_computation_state = fields.Selection(
        selection=[
            ("pending", "Pending"),
            ("rated", "Rated"),
            ("not_billable", "Not Billable"),
            ("manual", "Manual"),
            ("error", "Error"),
        ],
        string="Earnings Computation State",
        default="pending",
        tracking=True,
        copy=False,
    )
    earnings_note = fields.Text(
        string="Earnings Note",
        copy=False,
        help="Operational note about the billing/earnings computation result.",
    )
    rate_applied_on = fields.Datetime(
        string="Rate Applied On",
        readonly=True,
        copy=False,
    )
    billing_result_json = fields.Text(
        string="Billing Result JSON",
        readonly=True,
        copy=False,
        help="Serialized lightweight billing result snapshot for audit/troubleshooting.",
    )

    # =========================================================
    # Level 2 — Safe Integration Placeholders / Preparation
    # =========================================================

    prepared_for_transfer_flow = fields.Boolean(
        string="Prepared for Transfer Flow",
        default=True,
        help=(
            "Safe placeholder indicating this history model is ready to be consumed "
            "later by transfer unit wizard / transfer closeout logic."
        ),
    )
    prepared_for_meter_bridge = fields.Boolean(
        string="Prepared for Meter Bridge",
        default=True,
        help=(
            "Safe placeholder for later integration with meter/odometer addon "
            "without hard dependency now."
        ),
    )
    prepared_for_earnings_summary = fields.Boolean(
        string="Prepared for Earnings Summary",
        default=True,
        help=(
            "Safe placeholder indicating this history record exposes enough billing "
            "data for summary and reporting layers."
        ),
    )

    # =========================================================
    # Compute
    # =========================================================

    @api.depends("code", "name", "state")
    def _compute_display_name(self):
        for record in self:
            base_name = record.name or record.code or ""
            if record.code and record.name:
                label = "[%s] %s" % (record.code, record.name)
            else:
                label = record.code or record.name or False

            if label and record.state == "open":
                record.display_name = "%s • OPEN" % label
            elif label and record.state == "closed":
                record.display_name = "%s • CLOSED" % label
            elif label and record.state == "cancel":
                record.display_name = "%s • CANCELLED" % label
            else:
                record.display_name = base_name or False

    @api.depends("start_meter_value", "end_meter_value")
    def _compute_meter_difference(self):
        for record in self:
            if record.end_meter_value >= record.start_meter_value:
                record.meter_difference = record.end_meter_value - record.start_meter_value
            else:
                record.meter_difference = 0.0

    @api.depends("start_datetime", "end_datetime")
    def _compute_duration_hours(self):
        for record in self:
            if record.start_datetime and record.end_datetime and record.end_datetime > record.start_datetime:
                delta = fields.Datetime.to_datetime(record.end_datetime) - fields.Datetime.to_datetime(record.start_datetime)
                record.duration_hours = delta.total_seconds() / 3600.0
            else:
                record.duration_hours = 0.0

    @api.depends("state")
    def _compute_is_closed(self):
        for record in self:
            record.is_closed = record.state == "closed"

    @api.depends("state", "start_datetime", "end_datetime")
    def _compute_is_billable_candidate(self):
        for record in self:
            record.is_billable_candidate = bool(
                record.state == "closed"
                and record.start_datetime
                and record.end_datetime
                and record.end_datetime > record.start_datetime
            )

    # =========================================================
    # Onchange
    # =========================================================

    @api.onchange("location_id")
    def _onchange_location_id(self):
        for record in self:
            if not record.location_id:
                continue
            if not record.name:
                record.name = record._get_default_history_name(
                    tracker_unit=record.tracker_unit_id,
                    location=record.location_id,
                )
            snapshot_vals = record._prepare_location_snapshot_vals(record.location_id)
            record._apply_in_memory_snapshot_vals(snapshot_vals)

    @api.onchange("source_location_id")
    def _onchange_source_location_id(self):
        for record in self:
            source = record.source_location_id
            if not source:
                continue
            record.source_location_code = source.code
            record.source_location_name = source.name

    @api.onchange("manual_rate_override")
    def _onchange_manual_rate_override(self):
        for record in self:
            if not record.manual_rate_override:
                record.manual_rate_amount = 0.0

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
                raise ValidationError(_("History Code cannot be empty or whitespace only."))

            invalid_chars = set('<>"\'`')
            if any(char in invalid_chars for char in normalized):
                raise ValidationError(
                    _("History Code contains invalid characters: < > \" ' `")
                )

    @api.constrains("start_datetime", "end_datetime")
    def _check_datetime_range(self):
        for record in self:
            if record.end_datetime and record.start_datetime and record.end_datetime < record.start_datetime:
                raise ValidationError(_("End Datetime cannot be earlier than Start Datetime."))

    @api.constrains("state", "end_datetime", "close_reason")
    def _check_state_consistency(self):
        for record in self:
            if record.state == "closed" and not record.end_datetime:
                raise ValidationError(_("Closed history must have End Datetime."))
            if record.state == "open" and record.end_datetime:
                raise ValidationError(_("Open history must not have End Datetime."))
            if record.state == "cancel" and record.close_reason != "cancel":
                raise ValidationError(_("Cancelled history must use Close Reason = Cancelled."))

    @api.constrains("manual_rate_override", "manual_rate_amount")
    def _check_manual_rate_override(self):
        for record in self:
            if record.manual_rate_override and record.manual_rate_amount < 0:
                raise ValidationError(_("Manual Rate Amount cannot be negative."))

    @api.constrains("start_meter_value", "end_meter_value")
    def _check_meter_values(self):
        for record in self:
            if record.start_meter_value < 0:
                raise ValidationError(_("Start Meter cannot be negative."))
            if record.end_meter_value < 0:
                raise ValidationError(_("End Meter cannot be negative."))
            if record.end_meter_value and record.end_meter_value < record.start_meter_value:
                raise ValidationError(_("End Meter cannot be lower than Start Meter."))

    @api.constrains("tracker_unit_id", "state", "active")
    def _check_single_open_history_per_unit(self):
        for record in self.filtered(lambda r: r.state == "open" and r.active):
            others = self.search_count([
                ("id", "!=", record.id),
                ("tracker_unit_id", "=", record.tracker_unit_id.id),
                ("state", "=", "open"),
                ("active", "=", True),
            ])
            if others:
                raise ValidationError(
                    _("Only one active open tracker history is allowed per Tracker Unit.")
                )

    @api.constrains(
        "company_id",
        "tracker_unit_id",
        "location_id",
        "source_location_id",
        "tracker_rate_id",
    )
    def _check_company_consistency(self):
        for record in self:
            if record.tracker_unit_id.company_id != record.company_id:
                raise ValidationError(_("Tracker History and Tracker Unit must use the same company."))
            for location in record.location_id | record.source_location_id:
                if location.company_id != record.company_id:
                    raise ValidationError(_("Tracker History locations must use the same company."))
            if record.tracker_rate_id and record.tracker_rate_id.company_id != record.company_id:
                raise ValidationError(_("Tracker Rate must use the same company as Tracker History."))

    @api.model
    def _create_from_transfer(self, vals):
        """Private append primitive used only by the Transfer Unit wizard."""
        payload = dict(vals)
        tracker_unit = self.env["fleetone.tracker.unit"].browse(payload.get("tracker_unit_id"))
        if tracker_unit:
            payload.setdefault("company_id", tracker_unit.company_id.id)
        payload.setdefault("opened_by_user_id", self.env.user.id)
        created = self.sudo().with_context(fleetone_tracker_history_create=True).create([payload])
        return self.browse(created.id)

    def _check_tracker_operator(self):
        if self.env.su:
            return True
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_user")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("You do not have permission to operate Tracker History."))
        return True

    def _check_tracker_manager(self):
        if self.env.su:
            return True
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("Only a Tracker Manager may perform this history action."))
        return True

    # =========================================================
    # ORM Overrides
    # =========================================================

    @api.model_create_multi
    def create(self, vals_list):
        # A context key by itself is not a security boundary because RPC clients
        # can forge context. Only private helpers create history under sudo.
        if not (self.env.su and self.env.context.get("fleetone_tracker_history_create")):
            raise UserError(_("Tracker History must be created through Transfer Unit."))
        for vals in vals_list:
            code = (vals.get("code") or "").strip()
            if code:
                vals["code"] = code.upper()
            else:
                vals["code"] = self.env["ir.sequence"].next_by_code("tracker.history") or _("NEW")

            if not vals.get("name"):
                location = self.env["fleetone.tracker.location"].browse(vals.get("location_id")) if vals.get("location_id") else self.env["fleetone.tracker.location"]
                tracker_unit = self.env["fleetone.tracker.unit"].browse(vals.get("tracker_unit_id")) if vals.get("tracker_unit_id") else self.env["fleetone.tracker.unit"]
                vals["name"] = self._get_default_history_name(
                    tracker_unit=tracker_unit if tracker_unit else False,
                    location=location if location else False,
                    code=vals["code"],
                )

            if vals.get("state") == "cancel":
                vals.setdefault("close_reason", "cancel")

            if vals.get("location_id"):
                location = self.env["fleetone.tracker.location"].browse(vals["location_id"])
                vals.update(self._prepare_location_snapshot_vals(location))

            if vals.get("source_location_id"):
                source = self.env["fleetone.tracker.location"].browse(vals["source_location_id"])
                vals.update({
                    "source_location_code": source.code,
                    "source_location_name": source.name,
                })

        records = super().create(vals_list)
        records._sync_tracker_unit_current_location()
        records._auto_apply_tracker_rate_after_change()
        return records

    def write(self, vals):
        vals = dict(vals)

        protected = self._WORKFLOW_FIELDS.intersection(vals)
        if protected and not (
            self.env.su and self.env.context.get("fleetone_tracker_history_workflow")
        ):
            raise ValidationError(
                _("Tracker movement fields can only be changed through tracker workflow actions.")
            )

        if "code" in vals and vals.get("code"):
            vals["code"] = vals["code"].strip().upper()

        if vals.get("state") == "cancel":
            vals.setdefault("close_reason", "cancel")

        if "location_id" in vals and vals.get("location_id"):
            location = self.env["fleetone.tracker.location"].browse(vals["location_id"])
            vals.update(self._prepare_location_snapshot_vals(location))
        elif "location_id" in vals and not vals.get("location_id"):
            vals.update({
                "location_code": False,
                "location_name": False,
                "location_type": False,
                "location_partner_id": False,
            })

        if "source_location_id" in vals and vals.get("source_location_id"):
            source = self.env["fleetone.tracker.location"].browse(vals["source_location_id"])
            vals.update({
                "source_location_code": source.code,
                "source_location_name": source.name,
            })
        elif "source_location_id" in vals and not vals.get("source_location_id"):
            vals.update({
                "source_location_code": False,
                "source_location_name": False,
            })

        result = super().write(vals)
        self._sync_tracker_unit_current_location()
        self._auto_apply_tracker_rate_after_change(changed_fields=set(vals.keys()))
        return result

    def unlink(self):
        if not self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin"):
            raise ValidationError(
                _("Tracker History is operational evidence and may only be deleted by a Tracker Administrator.")
            )
        return super().unlink()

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
                "|",
                ("code", operator, name),
                ("name", operator, name),
                ("location_name", operator, name),
                ("tracker_rate_code", operator, name),
            ] + domain

        return super().name_search(
            name=name,
            domain=domain,
            operator=operator,
            limit=limit,
        )

    # =========================================================
    # Default / Snapshot Helpers
    # =========================================================

    @api.model
    def _get_default_history_name(self, tracker_unit=False, location=False, code=False):
        tracker_label = False
        if tracker_unit:
            tracker_label = tracker_unit.display_name or tracker_unit.name or False

        location_label = False
        if location:
            location_label = location.display_name or location.name or False

        if tracker_label and location_label:
            return _("%s @ %s") % (tracker_label, location_label)
        if tracker_label:
            return tracker_label
        if location_label:
            return location_label
        return code or _("Tracker History")

    @api.model
    def _prepare_location_snapshot_vals(self, location):
        if not location:
            return {
                "location_code": False,
                "location_name": False,
                "location_type": False,
                "location_partner_id": False,
            }

        if hasattr(location, "_prepare_location_snapshot_vals"):
            snapshot = location._prepare_location_snapshot_vals()
            return {
                "location_code": snapshot.get("current_location_code"),
                "location_name": snapshot.get("current_location_name"),
                "location_type": snapshot.get("current_location_type"),
                "location_partner_id": snapshot.get("current_partner_id"),
            }

        return {
            "location_code": location.code,
            "location_name": location.name,
            "location_type": location.location_type,
            "location_partner_id": location.partner_id.id or False,
        }

    def _apply_in_memory_snapshot_vals(self, snapshot_vals):
        for record in self:
            record.location_code = snapshot_vals.get("location_code")
            record.location_name = snapshot_vals.get("location_name")
            record.location_type = snapshot_vals.get("location_type")
            record.location_partner_id = snapshot_vals.get("location_partner_id")

    def _prepare_history_payload(self):
        self.ensure_one()
        return {
            "id": self.id,
            "company_id": self.company_id.id,
            "code": self.code,
            "name": self.name,
            "state": self.state,
            "tracker_unit_id": self.tracker_unit_id.id,
            "source_location_id": self.source_location_id.id or False,
            "source_location_code": self.source_location_code,
            "source_location_name": self.source_location_name,
            "location_id": self.location_id.id,
            "location_code": self.location_code,
            "location_name": self.location_name,
            "location_type": self.location_type,
            "location_partner_id": self.location_partner_id.id or False,
            "start_datetime": self.start_datetime.isoformat() if self.start_datetime else False,
            "end_datetime": self.end_datetime.isoformat() if self.end_datetime else False,
            "duration_hours": self.duration_hours,
            "tracker_rate_id": self.tracker_rate_id.id or False,
            "tracker_rate_code": self.tracker_rate_code,
            "should_have_earned": self.should_have_earned,
            "earnings_computation_state": self.earnings_computation_state,
        }

    # =========================================================
    # Billing / Rate Helpers
    # =========================================================

    def _get_history_start_datetime_for_rating(self):
        self.ensure_one()
        return self.start_datetime

    def _get_history_end_datetime_for_rating(self):
        self.ensure_one()
        return self.end_datetime

    def _get_history_location_for_rating(self):
        self.ensure_one()
        return self.location_id

    def _get_history_company_for_rating(self):
        self.ensure_one()
        return self.company_id or self.env.company

    def _prepare_tracker_rate_snapshot_vals(self, rate, result):
        self.ensure_one()

        snapshot = {}
        if rate:
            snapshot.update(rate._prepare_rate_snapshot_vals())

        snapshot.update({
            "effective_duration_hours": result.get("effective_duration_hours", 0.0),
            "raw_billable_units": result.get("raw_units", 0.0),
            "rounded_billable_units": result.get("rounded_units", 0.0),
            "billable_units": result.get("billable_units", 0.0),
            "should_have_earned": result.get("earned_amount", 0.0),
            "rate_applied_on": fields.Datetime.now(),
        })
        return snapshot

    @api.model
    def _serialize_billing_result(self, result):
        if not result:
            return False

        ordered_keys = [
            "rate_id",
            "rate_code",
            "rate_name",
            "company_id",
            "currency_id",
            "location_id",
            "is_location_match",
            "billing_enabled",
            "billing_uom",
            "rounding_method",
            "rounding_interval",
            "duration_hours",
            "effective_duration_hours",
            "raw_units",
            "rounded_units",
            "billable_units",
            "rate_amount",
            "earned_amount",
            "minimum_amount",
            "maximum_amount",
            "grace_period_minutes",
        ]
        parts = []
        for key in ordered_keys:
            parts.append("%s=%s" % (key, result.get(key)))
        return "; ".join(parts)

    def _get_suggested_tracker_rate(self):
        self.ensure_one()

        if self.tracker_rate_id:
            return self.tracker_rate_id

        target_date = False
        if self.start_datetime:
            target_date = fields.Datetime.to_datetime(self.start_datetime).date()

        return self.env["fleetone.tracker.rate"]._find_applicable_rate(
            location=self.location_id,
            target_date=target_date,
            company=self.company_id,
        )

    def action_apply_tracker_rate(self):
        for record in self:
            if not record.is_billable_candidate:
                record.write({
                    "tracker_rate_id": False,
                    "tracker_rate_code": False,
                    "tracker_rate_name": False,
                    "tracker_rate_scope": False,
                    "tracker_billing_uom": False,
                    "tracker_rate_amount": 0.0,
                    "tracker_rounding_method": False,
                    "tracker_rounding_interval": 0.0,
                    "tracker_minimum_amount": 0.0,
                    "effective_duration_hours": 0.0,
                    "raw_billable_units": 0.0,
                    "rounded_billable_units": 0.0,
                    "billable_units": 0.0,
                    "should_have_earned": 0.0,
                    "earnings_computation_state": "not_billable",
                    "earnings_note": _("History record is not yet billable because it is not closed or its datetime range is incomplete."),
                    "billing_result_json": False,
                    "rate_applied_on": False,
                })
                continue

            rate = record._get_suggested_tracker_rate()
            if not rate:
                record.write({
                    "earnings_computation_state": "error",
                    "earnings_note": _("No applicable tracker rate could be found."),
                })
                continue

            result = rate.compute_billing_result(
                start_datetime=record.start_datetime,
                end_datetime=record.end_datetime,
                location=record.location_id,
                manual_rate_amount=record.manual_rate_amount if record.manual_rate_override and record.manual_rate_amount else False,
            )
            snapshot_vals = record._prepare_tracker_rate_snapshot_vals(rate, result)
            snapshot_vals.update({
                "tracker_rate_id": rate.id,
                "billing_result_json": record._serialize_billing_result(result),
                "earnings_computation_state": "manual" if record.manual_rate_override else "rated",
                "earnings_note": _("Tracker rate applied successfully."),
            })
            record.write(snapshot_vals)
        return True

    def action_reset_tracker_rate(self):
        self.write({
            "tracker_rate_id": False,
            "tracker_rate_code": False,
            "tracker_rate_name": False,
            "tracker_rate_scope": False,
            "tracker_billing_uom": False,
            "tracker_rate_amount": 0.0,
            "tracker_rounding_method": False,
            "tracker_rounding_interval": 0.0,
            "tracker_minimum_amount": 0.0,
            "effective_duration_hours": 0.0,
            "raw_billable_units": 0.0,
            "rounded_billable_units": 0.0,
            "billable_units": 0.0,
            "should_have_earned": 0.0,
            "earnings_computation_state": "pending",
            "earnings_note": False,
            "billing_result_json": False,
            "rate_applied_on": False,
            "manual_rate_override": False,
            "manual_rate_amount": 0.0,
        })
        return True

    def _auto_apply_tracker_rate_after_change(self, changed_fields=None):
        if self.env.context.get("skip_tracker_rate_auto_apply"):
            return True

        relevant_fields = {
            "state",
            "start_datetime",
            "end_datetime",
            "location_id",
            "tracker_rate_id",
            "manual_rate_override",
            "manual_rate_amount",
        }

        if changed_fields is not None and not (relevant_fields & set(changed_fields)):
            return True

        records = self.filtered(lambda r: r.state in ("open", "closed"))
        if records:
            records.with_context(skip_tracker_rate_auto_apply=True).action_apply_tracker_rate()
        return True

    # =========================================================
    # Tracker Unit Sync Helpers
    # =========================================================

    def _sync_tracker_unit_current_location(self):
        if self.env.context.get("skip_tracker_unit_location_sync"):
            return True

        for record in self.filtered(lambda r: r.tracker_unit_id and r.location_id and r.state == "open"):
            tracker_unit = record.tracker_unit_id
            if "current_location_id" in tracker_unit._fields:
                if hasattr(tracker_unit, "_apply_transfer_snapshot"):
                    tracker_unit._apply_transfer_snapshot({
                        "current_location_id": record.location_id.id,
                    })
                else:
                    tracker_unit.with_context(
                        skip_tracker_unit_location_sync=True,
                        fleetone_tracker_transfer_write=True,
                    ).write({"current_location_id": record.location_id.id})
        return True

    # =========================================================
    # Workflow Actions
    # =========================================================

    def action_close_history(
        self,
        end_datetime=False,
        close_reason="manual",
        end_meter_value=None,
    ):
        self._check_tracker_operator()
        close_dt = end_datetime or fields.Datetime.now()
        actor_id = self.env.user.id
        for record in self:
            if record.state != "open":
                raise UserError(_("Only an open Tracker History record can be closed."))
            vals = {
                "state": "closed",
                "end_datetime": close_dt,
                "close_reason": close_reason or "manual",
                "closed_by_user_id": actor_id,
            }
            if end_meter_value is not None:
                vals["end_meter_value"] = end_meter_value
            record.sudo().with_context(fleetone_tracker_history_workflow=True).write(vals)
        return True

    def action_reopen_history(self):
        self._check_tracker_manager()
        self.check_access("read")
        for record in self:
            if record.state != "closed":
                raise UserError(_("Only a closed Tracker History interval can be reopened."))
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                                ("fleetone.tracker.unit.transfer", record.tracker_unit_id.id))
            later = self.search_count([
                ("tracker_unit_id", "=", record.tracker_unit_id.id), ("active", "=", True),
                ("state", "!=", "cancel"), "|", ("start_datetime", ">", record.start_datetime),
                "&", ("start_datetime", "=", record.start_datetime), ("id", ">", record.id)], limit=1)
            if later:
                raise UserError(_("A later movement exists. Historical intervals cannot be reopened across later transfers."))
            record.sudo().with_context(fleetone_tracker_history_workflow=True).write({
                "state": "open",
                "end_datetime": False,
                "close_reason": False,
                "closed_by_user_id": False,
                "earnings_computation_state": "pending",
                "earnings_note": _("History reopened. Billing should be recomputed after closure."),
            })
        return True

    def action_cancel_history(self):
        self._check_tracker_manager()
        actor_id = self.env.user.id
        self.check_access("read")
        for record in self:
            if record.state == "open":
                raise UserError(_("Transfer or close the current location interval before cancellation."))
            record.sudo().with_context(fleetone_tracker_history_workflow=True).write({
                "state": "cancel",
                "close_reason": "cancel",
                "end_datetime": False,
                "closed_by_user_id": actor_id,
            })
        return True

    def action_close_as_transfer(self):
        return self.action_close_history(
            end_datetime=fields.Datetime.now(),
            close_reason="transfer",
        )

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker History"),
            "res_model": "fleetone.tracker.history",
            "view_mode": "form",
            "res_id": self.id,
            "target": "current",
        }

    # =========================================================
    # Summary Helpers
    # =========================================================

    def _prepare_earnings_summary_payload(self):
        self.ensure_one()
        return {
            "history_id": self.id,
            "company_id": self.company_id.id,
            "tracker_unit_id": self.tracker_unit_id.id,
            "location_id": self.location_id.id,
            "location_code": self.location_code,
            "location_name": self.location_name,
            "tracker_rate_id": self.tracker_rate_id.id or False,
            "tracker_rate_code": self.tracker_rate_code,
            "tracker_rate_name": self.tracker_rate_name,
            "duration_hours": self.duration_hours,
            "effective_duration_hours": self.effective_duration_hours,
            "billable_units": self.billable_units,
            "should_have_earned": self.should_have_earned,
            "earnings_computation_state": self.earnings_computation_state,
            "rate_applied_on": self.rate_applied_on,
        }

    # =========================================================
    # Smart Actions
    # =========================================================

    def action_open_tracker_rate(self):
        self.ensure_one()
        if not self.tracker_rate_id:
            return True

        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Rate"),
            "res_model": "fleetone.tracker.rate",
            "view_mode": "form",
            "res_id": self.tracker_rate_id.id,
            "target": "current",
        }

    def action_open_tracker_unit(self):
        self.ensure_one()
        if not self.tracker_unit_id:
            return True

        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Unit"),
            "res_model": "fleetone.tracker.unit",
            "view_mode": "form",
            "res_id": self.tracker_unit_id.id,
            "target": "current",
        }

    # =========================================================
    # Level 3 — Future Integration Hook Remarks
    # =========================================================

    # =========================================================
    # FUTURE INTEGRATION HOOKS
    # =========================================================
    # TODO[FleetOne]:
    # Target addon: fleetone_meter
    # Suggested future file: fleetone_meter/models/tracker_history_inherit_meter.py
    # Candidate logic:
    # - validate meter progression using official odometer/hour-meter sources
    # - auto-create meter logs when history is closed
    # Warning:
    # - meter-owned bridge must live in fleetone_meter, not here.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_transfer
    # Suggested future file: fleetone_transfer/models/tracker_history_inherit_transfer.py
    # Candidate logic:
    # - bind transfer documents / stock transfers to history closeout
    # - enrich close_reason and transfer_reference from formal transfer records
    # Warning:
    # - transfer-owned business bridge must live in fleetone_transfer.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_reporting
    # Suggested future file: fleetone_reporting/models/tracker_history_inherit_reporting.py
    # Candidate logic:
    # - consume _prepare_earnings_summary_payload()
    # - aggregate should-have-earned by location, unit, and rate
    # Warning:
    # - reporting aggregates must not be hard-coded in core tracker model.
    #
    # TODO[FleetOne]:
    # Target addon: fleetone_contract
    # Suggested future file: fleetone_contract/models/tracker_history_inherit_contract.py
    # Candidate logic:
    # - compare should-have-earned with contract-driven commercial rules
    # - introduce actual revenue / invoice linkage
    # Warning:
    # - contract-owned pricing overrides must live in fleetone_contract.

