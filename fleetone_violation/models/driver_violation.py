# -*- coding: utf-8 -*-
"""Canonical traffic-violation event and detail contracts.

The two public model identities and their original fields/methods were published
by FleetOne Driver #7 for named-owner reconciliation in addon #29.  This file
therefore keeps those contracts intact and adds enterprise workflow, provenance,
points, appeal, settlement, and audit evidence without creating a second engine.
"""

from datetime import datetime, time

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_violation_operation,
    require_violation_manager,
    require_violation_officer,
    require_violation_user,
    require_violation_viewer,
)
from .violation_stage import VIOLATION_STATES


class FleetOneDriverViolation(models.Model):
    _name = "fleetone.driver.violation"
    _description = "Driver Traffic Violation (Event)"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.mail.thread.mixin"]
    _order = "violation_date desc, violation_datetime desc, id desc"
    _check_company_auto = True

    # ------------------------------------------------------------------
    # Original Driver #7 public contract — preserved exactly by name.
    # ------------------------------------------------------------------
    name = fields.Char(
        string="Violation Ref",
        required=True,
        copy=False,
        readonly=True,
        default="New",
        tracking=True,
        index=True,
        help="Stable FleetOne reference for this traffic-violation event.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        related="company_id.currency_id",
        readonly=True,
        store=True,
    )
    violation_date = fields.Date(
        string="Violation Date",
        required=True,
        default=fields.Date.context_today,
        tracking=True,
        index=True,
    )
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver",
        required=True,
        index=True,
        tracking=True,
        ondelete="restrict",
        domain="[('company_id', '=', company_id)]",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        index=True,
        tracking=True,
        ondelete="set null",
        domain="[('company_id', '=', company_id)]",
    )
    state = fields.Selection(
        VIOLATION_STATES,
        string="Status",
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    line_ids = fields.One2many(
        "fleetone.driver.violation.line",
        "violation_id",
        string="Violation Details",
        copy=True,
    )
    total_cost = fields.Monetary(
        string="Total Fine / Cost",
        currency_field="currency_id",
        compute="_compute_totals",
        store=True,
        readonly=True,
        tracking=True,
    )
    notes = fields.Text(string="Notes")
    active = fields.Boolean(default=True, tracking=True)

    _uniq_driver_violation_name_company = models.Constraint(
        "UNIQUE(name, company_id)",
        "Violation reference must be unique per company.",
    )

    # ------------------------------------------------------------------
    # Enterprise identity, operational provenance and responsibility.
    # ------------------------------------------------------------------
    employee_id = fields.Many2one(
        "hr.employee",
        related="driver_id.employee_id",
        store=True,
        readonly=True,
        string="HR Employee",
    )
    violation_datetime = fields.Datetime(
        string="Violation Datetime",
        tracking=True,
        index=True,
        help="Use when the exact event time is known. Date remains the FleetWise-compatible required value.",
    )
    citation_number = fields.Char(index=True, tracking=True)
    issuing_authority = fields.Char(tracking=True)
    jurisdiction = fields.Char(tracking=True)
    court_case_reference = fields.Char(tracking=True)
    officer_name = fields.Char(tracking=True)
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Case Owner",
        required=True,
        default=lambda self: self.env.user,
        tracking=True,
        domain="[('share', '=', False)]",
        ondelete="restrict",
    )
    trip_id = fields.Many2one(
        "fleetone.trip",
        string="Trip",
        ondelete="set null",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id)]",
    )
    assignment_id = fields.Many2one(
        "fleetone.assignment",
        string="Assignment",
        ondelete="set null",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id)]",
    )
    assignment_line_id = fields.Many2one(
        "fleetone.assignment.line",
        string="Assignment Line",
        ondelete="set null",
        tracking=True,
    )
    driver_assignment_id = fields.Many2one(
        "fleetone.driver.assignment",
        string="Unit / Driver Period",
        ondelete="set null",
        tracking=True,
        help="Time-bounded Assignment evidence that matched the Driver/Unit at the event time.",
    )
    tracker_unit_id = fields.Many2one(
        "fleetone.tracker.unit",
        string="Tracker Unit",
        ondelete="set null",
        tracking=True,
    )
    tracker_location_id = fields.Many2one(
        "fleetone.tracker.location",
        string="Tracker Location Snapshot",
        ondelete="set null",
        readonly=True,
        copy=False,
    )
    location_text = fields.Char(
        string="Event Location",
        tracking=True,
        help="Human-readable event location or road/site description; independent of Tracker availability.",
    )

    # ------------------------------------------------------------------
    # Protected lifecycle evidence.
    # ------------------------------------------------------------------
    stage_id = fields.Many2one(
        "fleetone.violation.stage",
        string="Stage",
        readonly=True,
        copy=False,
        index=True,
    )
    review_user_id = fields.Many2one("res.users", readonly=True, copy=False)
    review_datetime = fields.Datetime(readonly=True, copy=False)
    confirmed_user_id = fields.Many2one("res.users", readonly=True, copy=False)
    confirmed_datetime = fields.Datetime(readonly=True, copy=False)
    closed_user_id = fields.Many2one("res.users", readonly=True, copy=False)
    closed_datetime = fields.Datetime(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    # ------------------------------------------------------------------
    # Fine / appeal / sanction metrics. No accounting or payroll posting.
    # ------------------------------------------------------------------
    fine_due_date = fields.Date(
        string="Fine Due Date",
        tracking=True,
        index=True,
    )
    appeal_deadline = fields.Date(
        string="Appeal Deadline",
        tracking=True,
        index=True,
    )
    total_points = fields.Float(
        string="Assessed Points",
        compute="_compute_totals",
        store=True,
    )
    total_paid = fields.Monetary(
        string="Settled Amount",
        currency_field="currency_id",
        compute="_compute_totals",
        store=True,
    )
    balance_amount = fields.Monetary(
        string="Outstanding Fine",
        currency_field="currency_id",
        compute="_compute_totals",
        store=True,
    )
    effective_points = fields.Float(
        string="Effective Point Impact",
        compute="_compute_effective_points",
        help="Signed total of immutable point-ledger entries created by this case.",
    )
    severity = fields.Selection(
        [("minor", "Minor"), ("moderate", "Moderate"), ("major", "Major"), ("critical", "Critical")],
        compute="_compute_severity",
        store=True,
        index=True,
    )
    sanction_level = fields.Selection(
        [
            ("none", "No Additional Sanction"),
            ("advisory", "Advisory"),
            ("written_warning", "Written Warning"),
            ("review_required", "Management Review Required"),
            ("suspension_review", "Suspension Review Recommended"),
        ],
        string="Recommended Sanction",
        default="none",
        tracking=True,
        help="Recommendation evidence only. Driver lifecycle remains owned by FleetOne Driver and is never changed automatically here.",
    )
    is_fine_overdue = fields.Boolean(compute="_compute_live_flags")
    is_appeal_window_open = fields.Boolean(compute="_compute_live_flags")

    appeal_ids = fields.One2many("fleetone.violation.appeal", "violation_id", readonly=True, copy=False)
    settlement_ids = fields.One2many("fleetone.violation.settlement", "violation_id", readonly=True, copy=False)
    point_ledger_ids = fields.One2many("fleetone.violation.point.ledger", "violation_id", readonly=True, copy=False)
    event_ids = fields.One2many("fleetone.violation.event", "violation_id", readonly=True, copy=False)
    appeal_count = fields.Integer(compute="_compute_counts")
    settlement_count = fields.Integer(compute="_compute_counts")
    point_entry_count = fields.Integer(compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    detail_count = fields.Integer(compute="_compute_counts")

    # ------------------------------------------------------------------
    # Computes and original public method `_compute_total_cost`.
    # ------------------------------------------------------------------
    @api.depends("line_ids.cost", "line_ids.points", "settlement_ids.amount", "settlement_ids.state")
    def _compute_totals(self):
        for record in self:
            record.total_cost = sum(record.line_ids.mapped("cost"))
            record.total_points = sum(record.line_ids.mapped("points"))
            posted = record.settlement_ids.filtered(lambda item: item.state == "posted")
            record.total_paid = sum(posted.mapped("amount"))
            record.balance_amount = max(record.total_cost - record.total_paid, 0.0)

    def _compute_total_cost(self):
        """Original Driver #7 method kept as an explicit compatibility entry point."""
        self._compute_totals()

    @api.depends("point_ledger_ids.signed_points")
    def _compute_effective_points(self):
        for record in self:
            record.effective_points = sum(record.point_ledger_ids.mapped("signed_points"))

    @api.depends("line_ids.severity")
    def _compute_severity(self):
        rank = {"minor": 1, "moderate": 2, "major": 3, "critical": 4}
        for record in self:
            severities = record.line_ids.mapped("severity")
            record.severity = max(severities, key=lambda value: rank.get(value, 0), default="minor")

    @api.depends("appeal_ids", "settlement_ids", "point_ledger_ids", "event_ids", "line_ids")
    def _compute_counts(self):
        for record in self:
            record.appeal_count = len(record.appeal_ids)
            record.settlement_count = len(record.settlement_ids)
            record.point_entry_count = len(record.point_ledger_ids)
            record.event_count = len(record.event_ids)
            record.detail_count = len(record.line_ids)

    @api.depends("fine_due_date", "appeal_deadline", "state", "balance_amount")
    def _compute_live_flags(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.is_fine_overdue = bool(
                record.state not in ("paid", "closed", "cancelled")
                and record.balance_amount > 0
                and record.fine_due_date
                and record.fine_due_date < today
            )
            record.is_appeal_window_open = bool(
                record.state in ("confirmed", "settled", "paid")
                and (not record.appeal_deadline or record.appeal_deadline >= today)
            )

    # ------------------------------------------------------------------
    # Original onchange contract plus owner-safe predecessor reconciliation.
    # ------------------------------------------------------------------
    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        """Preserve original defaulting and use the canonical current-driver bridge when available."""
        Vehicle = self.env["fleet.vehicle"]
        for record in self:
            if not record.driver_id or record.vehicle_id:
                continue
            if record.driver_id._fields.get("vehicle_id") and record.driver_id.vehicle_id:
                record.vehicle_id = record.driver_id.vehicle_id
                continue
            current = Vehicle.search(
                [("company_id", "=", record.company_id.id), ("fleetone_driver_id", "=", record.driver_id.id)],
                limit=1,
            )
            record.vehicle_id = current

    @api.onchange("trip_id")
    def _onchange_trip_id(self):
        for record in self:
            trip = record.trip_id
            if not trip:
                continue
            record.driver_id = trip.driver_id
            record.vehicle_id = trip.vehicle_id
            record.assignment_id = trip.assignment_id
            record.assignment_line_id = trip.assignment_line_id
            record.driver_assignment_id = trip.driver_assignment_id
            record.tracker_unit_id = trip.tracker_unit_id

    @api.onchange("violation_datetime")
    def _onchange_violation_datetime(self):
        for record in self:
            if record.violation_datetime:
                record.violation_date = fields.Date.to_date(record.violation_datetime)

    # ------------------------------------------------------------------
    # Integrity.
    # ------------------------------------------------------------------
    @api.constrains(
        "company_id", "driver_id", "vehicle_id", "trip_id", "assignment_id",
        "assignment_line_id", "driver_assignment_id", "tracker_unit_id",
    )
    def _check_company_consistency(self):
        for record in self:
            if record.driver_id.company_id != record.company_id:
                raise ValidationError(_("Driver and Violation must belong to the same company."))
            for related, label in (
                (record.vehicle_id, _("Unit")),
                (record.trip_id, _("Trip")),
                (record.assignment_id, _("Assignment")),
                (record.assignment_line_id, _("Assignment Line")),
                (record.driver_assignment_id, _("Unit / Driver Period")),
                (record.tracker_unit_id, _("Tracker Unit")),
            ):
                if related and "company_id" in related._fields and related.company_id != record.company_id:
                    raise ValidationError(_("%(label)s must belong to the Violation company.", label=label))
            if record.trip_id:
                if record.trip_id.driver_id and record.trip_id.driver_id != record.driver_id:
                    raise ValidationError(_("Trip Driver must match the Violation Driver."))
                if record.vehicle_id and record.trip_id.vehicle_id and record.trip_id.vehicle_id != record.vehicle_id:
                    raise ValidationError(_("Trip Unit must match the Violation Unit."))
            if record.assignment_line_id:
                if record.assignment_line_id.driver_id != record.driver_id:
                    raise ValidationError(_("Assignment Line Driver must match the Violation Driver."))
                if record.vehicle_id and record.assignment_line_id.vehicle_id != record.vehicle_id:
                    raise ValidationError(_("Assignment Line Unit must match the Violation Unit."))
            if record.driver_assignment_id:
                if record.driver_assignment_id.driver_id != record.driver_id:
                    raise ValidationError(_("Unit / Driver Period Driver must match the Violation Driver."))
                if record.vehicle_id and record.driver_assignment_id.vehicle_id != record.vehicle_id:
                    raise ValidationError(_("Unit / Driver Period Unit must match the Violation Unit."))

    @api.constrains("fine_due_date", "appeal_deadline", "violation_date")
    def _check_deadlines(self):
        for record in self:
            if record.fine_due_date and record.fine_due_date < record.violation_date:
                raise ValidationError(_("Fine Due Date cannot be earlier than the Violation Date."))
            if record.appeal_deadline and record.appeal_deadline < record.violation_date:
                raise ValidationError(_("Appeal Deadline cannot be earlier than the Violation Date."))

    # ------------------------------------------------------------------
    # CRUD protection. Original `create` remains published.
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        require_violation_user(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Violations must be created in Draft."))
            if vals.get("name", "New") in (False, "New", _("New")):
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.driver.violation") or "New"
            company_id = vals.get("company_id") or self.env.company.id
            vals.setdefault("company_id", company_id)
            if not vals.get("stage_id"):
                stage=self._find_stage("draft", company_id)
                if stage: vals["stage_id"]=stage.id
            prepared.append(vals)
        records=super().create(prepared)
        records._check_company_consistency()
        for record in records:
            record._create_event("created", _("Violation case created."))
        return records

    def write(self, vals):
        vals=dict(vals)
        internal=is_internal_violation_operation(self.env)
        if not internal:
            require_violation_user(self.env)
            protected={
                "state", "stage_id", "review_user_id", "review_datetime",
                "confirmed_user_id", "confirmed_datetime", "closed_user_id",
                "closed_datetime", "cancel_reason", "tracker_location_id",
            }
            if protected.intersection(vals):
                raise AccessError(_("Violation lifecycle/evidence fields can only be changed through workflow actions."))
            identity={
                "company_id", "driver_id", "vehicle_id", "violation_date", "violation_datetime",
                "trip_id", "assignment_id", "assignment_line_id", "driver_assignment_id", "tracker_unit_id",
            }
            if identity.intersection(vals) and any(record.state not in ("draft", "review") for record in self):
                raise AccessError(_("Violation operational identity is locked after confirmation."))
            if any(record.state in ("closed", "cancelled") for record in self):
                allowed={"notes", "active"}
                if set(vals)-allowed:
                    raise AccessError(_("Closed or Cancelled Violations are operationally locked."))
        result=super().write(vals)
        self._check_company_consistency()
        if not internal and vals:
            for record in self:
                record._create_event("updated", _("Violation details updated: %s") % ", ".join(sorted(vals)))
        return result

    def unlink(self):
        require_violation_manager(self.env)
        for record in self:
            if record.state != "draft":
                raise UserError(_("Only Draft Violations may be deleted."))
            if record.event_ids.filtered(lambda event: event.event_type != "created") or record.point_ledger_ids or record.settlement_ids or record.appeal_ids:
                raise UserError(_("Violations with lifecycle evidence cannot be deleted."))
        return super().unlink()

    # ------------------------------------------------------------------
    # Internal helpers.
    # ------------------------------------------------------------------
    @api.model
    def _find_stage(self, state_key, company_id):
        return self.env["fleetone.violation.stage"].search(
            [
                ("state_key", "=", state_key), ("active", "=", True),
                "|", ("company_id", "=", company_id), ("company_id", "=", False),
            ],
            order="company_id desc, sequence, id",
            limit=1,
        )

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _set_state(self, state, extra_vals=None):
        self.ensure_one()
        values=dict(extra_vals or {}); values["state"]=state
        stage=self._find_stage(state, self.company_id.id)
        if stage: values["stage_id"]=stage.id
        self._internal_write(values)
        return True

    def _create_event(self, event_type, message, reason=None, line=None):
        self.ensure_one()
        return self.env["fleetone.violation.event"].sudo().with_context(**internal_context()).create({
            "violation_id": self.id,
            "line_id": line.id if line else False,
            "company_id": self.company_id.id,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "message": message,
            "reason": reason,
        })

    def _effective_event_window(self):
        self.ensure_one()
        if self.violation_datetime:
            dt=fields.Datetime.to_datetime(self.violation_datetime)
            return dt, dt
        date=fields.Date.to_date(self.violation_date)
        return datetime.combine(date, time.min), datetime.combine(date, time.max)

    def _resolve_context_candidates(self):
        """Resolve only unambiguous predecessor evidence; never guess among multiple matches."""
        self.ensure_one()
        start_at,end_at=self._effective_event_window()
        values={}
        Period=self.env["fleetone.driver.assignment"]
        period_domain=[
            ("company_id","=",self.company_id.id),
            ("driver_id","=",self.driver_id.id),
            ("start_datetime","<=",end_at),
            "|", ("stop_datetime","=",False), ("stop_datetime",">=",start_at),
        ]
        if self.vehicle_id: period_domain.append(("vehicle_id","=",self.vehicle_id.id))
        periods=Period.search(period_domain, order="start_datetime desc,id desc", limit=2)
        if len(periods)==1:
            period=periods[0]
            values.update({
                "driver_assignment_id": period.id,
                "vehicle_id": self.vehicle_id.id if self.vehicle_id else period.vehicle_id.id,
                "assignment_id": period.assignment_id.id if period.assignment_id else False,
                "assignment_line_id": period.assignment_line_id.id if period.assignment_line_id else False,
            })

        Trip=self.env["fleetone.trip"]
        trip_domain=[
            ("company_id","=",self.company_id.id),
            ("driver_id","=",self.driver_id.id),
            ("state","in",("en_route","completed")),
            ("actual_start","!=",False),
            ("actual_start","<=",end_at),
            "|", ("actual_end","=",False), ("actual_end",">=",start_at),
        ]
        target_vehicle=self.vehicle_id.id or values.get("vehicle_id")
        if target_vehicle: trip_domain.append(("vehicle_id","=",target_vehicle))
        trips=Trip.search(trip_domain, order="actual_start desc,id desc", limit=2)
        if len(trips)==1:
            trip=trips[0]
            values.update({
                "trip_id": trip.id,
                "vehicle_id": target_vehicle or trip.vehicle_id.id,
                "assignment_id": trip.assignment_id.id if trip.assignment_id else values.get("assignment_id",False),
                "assignment_line_id": trip.assignment_line_id.id if trip.assignment_line_id else values.get("assignment_line_id",False),
                "driver_assignment_id": trip.driver_assignment_id.id if trip.driver_assignment_id else values.get("driver_assignment_id",False),
                "tracker_unit_id": trip.tracker_unit_id.id if trip.tracker_unit_id else False,
            })
        if not values.get("tracker_unit_id") and target_vehicle:
            tracker=self.env["fleetone.tracker.unit"].search([("vehicle_id","=",target_vehicle)],limit=1)
            if tracker:
                values["tracker_unit_id"]=tracker.id
                values["tracker_location_id"]=tracker.current_location_id.id if tracker.current_location_id else False
        return values

    def _validate_before_review(self):
        for record in self:
            record._check_company_consistency()
            if not record.line_ids:
                raise ValidationError(_("Add at least one Violation Detail before review or confirmation."))
            if any(not line.violation_code_id for line in record.line_ids):
                raise ValidationError(_("Every Violation Detail requires a Violation Code."))
        return True

    def _apply_default_deadlines(self):
        self.ensure_one()
        due_days=max(self.line_ids.mapped("violation_code_id.default_due_days") or [0])
        appeal_days=max(self.line_ids.mapped("violation_code_id.appeal_days") or [0])
        values={}
        if not self.fine_due_date and due_days:
            values["fine_due_date"]=fields.Date.add(self.violation_date, days=due_days)
        if not self.appeal_deadline and appeal_days and any(self.line_ids.mapped("violation_code_id.appeal_allowed")):
            values["appeal_deadline"]=fields.Date.add(self.violation_date, days=appeal_days)
        if values: self._internal_write(values)

    def _post_assessment_points(self):
        self.ensure_one()
        Ledger=self.env["fleetone.violation.point.ledger"].sudo()
        for line in self.line_ids:
            if line.points <= 0:
                continue
            source_key=f"ASSESS:{line.id}"
            if Ledger.search_count([("source_key","=",source_key)]):
                continue
            Ledger.with_context(**internal_context()).create({
                "name": self.name,
                "source_key": source_key,
                "company_id": self.company_id.id,
                "driver_id": self.driver_id.id,
                "violation_id": self.id,
                "line_id": line.id,
                "entry_date": self.violation_date,
                "signed_points": line.points,
                "entry_type": "assessment",
                "note": _("Points assessed when Violation was confirmed."),
            })
        return True

    def _reverse_active_points(self, reason, key_prefix):
        self.ensure_one()
        Ledger=self.env["fleetone.violation.point.ledger"].sudo()
        # Reverse every still-effective non-reversal source entry, not only the
        # original positive assessments. This also neutralizes earlier Appeal
        # reductions if a Manager later cancels the whole case, guaranteeing
        # the final point impact returns to zero instead of becoming negative.
        assessments=self.point_ledger_ids.filtered(
            lambda entry: entry.entry_type != "reversal" and not entry.reversal_entry_id and abs(entry.signed_points) > 0.00001
        )
        for entry in assessments:
            source_key=f"{key_prefix}:{entry.id}"
            if Ledger.search_count([("source_key","=",source_key)]):
                continue
            reversal=Ledger.with_context(**internal_context()).create({
                "name": self.name,
                "source_key": source_key,
                "company_id": self.company_id.id,
                "driver_id": self.driver_id.id,
                "violation_id": self.id,
                "line_id": entry.line_id.id if entry.line_id else False,
                "entry_date": fields.Date.context_today(self),
                "signed_points": -entry.signed_points,
                "entry_type": "reversal",
                "reversed_entry_id": entry.id,
                "note": reason,
            })
            entry.with_context(**internal_context()).write({"reversal_entry_id": reversal.id})
        return True

    def _post_point_adjustment(self, points_reduction, reason, source_key):
        self.ensure_one()
        if points_reduction <= 0:
            return False
        current=max(self.effective_points,0.0)
        reduction=min(points_reduction,current)
        if not reduction:
            return False
        Ledger=self.env["fleetone.violation.point.ledger"].sudo()
        if Ledger.search_count([("source_key","=",source_key)]):
            return False
        return Ledger.with_context(**internal_context()).create({
            "name": self.name,
            "source_key": source_key,
            "company_id": self.company_id.id,
            "driver_id": self.driver_id.id,
            "violation_id": self.id,
            "entry_date": fields.Date.context_today(self),
            "signed_points": -reduction,
            "entry_type": "appeal_adjustment",
            "note": reason,
        })

    def _post_fine_waiver(self, amount, reason, reference):
        """Apply an operational waiver across outstanding detail lines; no accounting entry is created."""
        self.ensure_one()
        remaining=min(max(amount,0.0),self.balance_amount)
        if not remaining:
            return True
        Settlement=self.env["fleetone.violation.settlement"].sudo()
        for line in self.line_ids.filtered(lambda item: item.outstanding_amount > 0):
            if remaining <= 0: break
            applied=min(remaining,line.outstanding_amount)
            settlement=Settlement.with_context(**internal_context()).create({
                "violation_id": self.id,
                "violation_line_id": line.id,
                "company_id": self.company_id.id,
                "settlement_date": fields.Date.context_today(self),
                "method": "waived",
                "amount": applied,
                "reference": reference,
                "note": reason,
            })
            settlement.with_context(**internal_context())._post_internal()
            remaining-=applied
        return True

    # ------------------------------------------------------------------
    # Workflow actions. Original public action names are preserved.
    # ------------------------------------------------------------------
    def action_submit_review(self):
        require_violation_user(self.env)
        for record in self:
            if record.state != "draft":
                raise UserError(_("Only Draft Violations can be submitted for review."))
            record._validate_before_review()
            record._set_state("review", {"review_user_id": self.env.user.id, "review_datetime": fields.Datetime.now()})
            record._create_event("submitted", _("Violation submitted for review."))
        return True

    def action_confirm(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state not in ("draft","review"):
                raise UserError(_("Only Draft or Under Review Violations can be confirmed."))
            record._validate_before_review()
            if any(record.line_ids.mapped("violation_code_id.requires_manager_review")):
                require_violation_manager(self.env)
            record._apply_default_deadlines()
            record._post_assessment_points()
            record._set_state("confirmed", {"confirmed_user_id": self.env.user.id, "confirmed_datetime": fields.Datetime.now()})
            record._create_event("confirmed", _("Violation confirmed and point assessment posted."))
            record.message_post(body=_("Violation confirmed. Fine and point evidence are now controlled."))
        return True

    def action_mark_paid(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state not in ("confirmed","settled"):
                raise UserError(_("Only Confirmed or Settled Violations can be marked Paid."))
            if record.balance_amount > 0.00001:
                raise ValidationError(_("Outstanding Fine must be zero before the Violation can be marked Paid."))
            if record.appeal_ids.filtered(lambda appeal: appeal.state in ("submitted","under_review")):
                raise ValidationError(_("Resolve the open Appeal before marking the Violation Paid."))
            record._set_state("paid")
            record._create_event("paid", _("Violation fully settled and marked Paid."))
        return True

    def action_close(self):
        require_violation_officer(self.env)
        for record in self:
            if record.state not in ("confirmed","settled","paid"):
                raise UserError(_("Only Confirmed, Settled, or Paid Violations can be closed."))
            if record.balance_amount > 0.00001:
                raise ValidationError(_("Outstanding Fine must be zero before closing this Violation."))
            if record.appeal_ids.filtered(lambda appeal: appeal.state in ("submitted","under_review")):
                raise ValidationError(_("Resolve the open Appeal before closing this Violation."))
            record._set_state("closed", {"closed_user_id": self.env.user.id, "closed_datetime": fields.Datetime.now()})
            record._create_event("closed", _("Violation case closed."))
        return True

    def action_cancel(self):
        require_violation_manager(self.env)
        for record in self:
            if record.state == "closed":
                raise ValidationError(_("You cannot cancel a closed violation event."))
            if record.settlement_ids.filtered(lambda item: item.state == "posted"):
                raise UserError(_("A Violation with posted settlement evidence cannot be cancelled. Close it with an auditable settlement instead."))
            record._reverse_active_points(_("Points reversed because the Violation was cancelled."), "CANCEL")
            record._set_state("cancelled", {"cancel_reason": _("Cancelled by %s") % self.env.user.display_name})
            record._create_event("cancelled", _("Violation cancelled."), reason=record.cancel_reason)
        return True

    def action_reset_to_draft(self):
        require_violation_manager(self.env)
        for record in self:
            if record.state in ("closed","cancelled"):
                raise UserError(_("Closed or Cancelled Violations cannot be reset to Draft."))
            if record.settlement_ids.filtered(lambda item: item.state == "posted"):
                raise UserError(_("Posted settlement evidence prevents Reset to Draft."))
            if record.appeal_ids:
                raise UserError(_("A Violation with Appeal evidence cannot be reset to Draft."))
            record._reverse_active_points(_("Points reversed when Violation returned to Draft."), "RESET")
            record._set_state("draft", {
                "review_user_id": False, "review_datetime": False,
                "confirmed_user_id": False, "confirmed_datetime": False,
            })
            record._create_event("reset", _("Violation returned to Draft."))
        return True

    # ------------------------------------------------------------------
    # Body buttons / wizards / operational context.
    # ------------------------------------------------------------------
    def action_resolve_operational_context(self):
        self.ensure_one(); require_violation_user(self.env)
        if self.state not in ("draft","review"):
            raise UserError(_("Operational provenance can only be resolved before confirmation."))
        values=self._resolve_context_candidates()
        if not values:
            raise UserError(_("No unique Trip or Unit–Driver period matched this Driver/Unit and event time."))
        self.with_context(**internal_context()).write(values)
        self._create_event("context_resolved", _("Operational Trip/Assignment/Tracker context resolved from predecessor evidence."))
        return True

    def _open_wizard(self, model, title, defaults=None):
        self.ensure_one()
        context={"default_violation_id":self.id}; context.update(defaults or {})
        return {"type":"ir.actions.act_window","name":title,"res_model":model,"view_mode":"form","target":"new","context":context}

    def action_open_appeal_wizard(self):
        self.ensure_one(); require_violation_user(self.env)
        if self.state not in ("confirmed","settled","paid"):
            raise UserError(_("An Appeal can only be submitted for a confirmed case."))
        if self.appeal_deadline and self.appeal_deadline < fields.Date.context_today(self):
            raise UserError(_("The Appeal deadline has passed. A Manager must document any exceptional handling manually."))
        if not any(self.line_ids.mapped("violation_code_id.appeal_allowed")):
            raise UserError(_("The selected Violation Codes do not allow an Appeal."))
        return self._open_wizard("fleetone.violation.appeal.wizard", _("Submit Violation Appeal"))

    def action_open_settle_wizard(self):
        self.ensure_one(); require_violation_officer(self.env)
        if self.state not in ("confirmed","appealed","settled"):
            raise UserError(_("Settlement evidence is only available for Confirmed/Appealed/Settled Violations."))
        if self.balance_amount <= 0:
            raise UserError(_("This Violation has no outstanding Fine."))
        outstanding=self.line_ids.filtered(lambda line: line.outstanding_amount > 0)
        return self._open_wizard(
            "fleetone.violation.settle.wizard", _("Record Violation Settlement"),
            {"default_violation_line_id": outstanding[:1].id if outstanding else False},
        )

    def action_open_reassign_wizard(self):
        self.ensure_one(); require_violation_manager(self.env)
        if self.state in ("closed","cancelled"):
            raise UserError(_("A terminal Violation cannot be reassigned."))
        return self._open_wizard("fleetone.violation.reassign.wizard", _("Reassign Violation Responsibility"), {
            "default_responsible_user_id": self.responsible_user_id.id,
            "default_driver_id": self.driver_id.id,
            "default_vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
        })

    # ------------------------------------------------------------------
    # Smart navigation.
    # ------------------------------------------------------------------
    def _action_related(self, name, model, domain, view_mode="list,form"):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":name,"res_model":model,"view_mode":view_mode,"domain":domain}

    def action_view_details(self):
        return self._action_related(_("Violation Details"),"fleetone.driver.violation.line",[("violation_id","=",self.id)])
    def action_view_appeals(self):
        return self._action_related(_("Appeals"),"fleetone.violation.appeal",[("violation_id","=",self.id)])
    def action_view_settlements(self):
        return self._action_related(_("Settlements"),"fleetone.violation.settlement",[("violation_id","=",self.id)])
    def action_view_points(self):
        return self._action_related(_("Point Ledger"),"fleetone.violation.point.ledger",[("violation_id","=",self.id)])
    def action_view_events(self):
        return self._action_related(_("Violation Events"),"fleetone.violation.event",[("violation_id","=",self.id)])

    def action_open_driver(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Driver"),"res_model":"fleetone.driver","res_id":self.driver_id.id,"view_mode":"form","target":"current"}
    def action_open_vehicle(self):
        self.ensure_one(); require_violation_viewer(self.env)
        if not self.vehicle_id: return False
        return {"type":"ir.actions.act_window","name":_("Unit"),"res_model":"fleet.vehicle","res_id":self.vehicle_id.id,"view_mode":"form","target":"current"}
    def action_open_trip(self):
        self.ensure_one(); require_violation_viewer(self.env)
        if not self.trip_id: return False
        return {"type":"ir.actions.act_window","name":_("Trip"),"res_model":"fleetone.trip","res_id":self.trip_id.id,"view_mode":"form","target":"current"}
    def action_open_assignment(self):
        self.ensure_one(); require_violation_viewer(self.env)
        if not self.assignment_id: return False
        return {"type":"ir.actions.act_window","name":_("Assignment"),"res_model":"fleetone.assignment","res_id":self.assignment_id.id,"view_mode":"form","target":"current"}
    def action_open_tracker(self):
        self.ensure_one(); require_violation_viewer(self.env)
        if not self.tracker_unit_id: return False
        return {"type":"ir.actions.act_window","name":_("Tracker Unit"),"res_model":"fleetone.tracker.unit","res_id":self.tracker_unit_id.id,"view_mode":"form","target":"current"}

    def action_print_notice(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return self.env.ref("fleetone_violation.action_report_violation_notice").report_action(self)
    def action_print_case_file(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return self.env.ref("fleetone_violation.action_report_violation_case_file").report_action(self)

    # ------------------------------------------------------------------
    # Scheduled follow-up.
    # ------------------------------------------------------------------
    @api.model
    def _cron_violation_follow_up(self):
        activity_type=self.env.ref("fleetone_violation.mail_activity_type_violation_followup",raise_if_not_found=False)
        if not activity_type: return True
        today=fields.Date.context_today(self)
        cases=self.search([
            ("state","not in",("paid","closed","cancelled")),
            ("fine_due_date","!=",False),
            ("fine_due_date","<=",today),
        ])
        Activity=self.env["mail.activity"]
        model_id=self.env["ir.model"]._get_id(self._name)
        for case in cases.filtered(lambda record: record.balance_amount>0):
            if Activity.search_count([
                ("res_model_id","=",model_id),("res_id","=",case.id),
                ("activity_type_id","=",activity_type.id),("user_id","=",case.responsible_user_id.id),
            ]):
                continue
            case.activity_schedule(
                activity_type_id=activity_type.id,
                user_id=case.responsible_user_id.id,
                summary=_("Violation fine / appeal follow-up"),
                note=_("This Violation has an outstanding fine at or beyond its follow-up date."),
            )
        return True


class FleetOneDriverViolationLine(models.Model):
    _name = "fleetone.driver.violation.line"
    _description = "Driver Traffic Violation Detail"
    _order = "sequence, id"
    _check_company_auto = True

    # Original Driver #7 public contract — preserved exactly by name.
    violation_id = fields.Many2one("fleetone.driver.violation", string="Violation Event", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="violation_id.company_id", store=True, readonly=True)
    currency_id = fields.Many2one(related="violation_id.currency_id", store=True, readonly=True)
    driver_id = fields.Many2one(related="violation_id.driver_id", store=True, readonly=True)
    violation_code_id = fields.Many2one(
        "fleetone.violation.code", string="Violation Code", required=True, index=True, ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    cost = fields.Monetary(string="Cost", currency_field="currency_id", default=0.0)
    note = fields.Text(string="Notes")
    is_payroll_deduct = fields.Boolean(
        string="Payroll Deduct Reference",
        default=False,
        help="Requests operational payroll-deduction handling only. No salary, accounting, or journal posting occurs in this addon.",
    )
    is_paid = fields.Boolean(string="Fully Settled", default=False, readonly=True, copy=False)
    active = fields.Boolean(default=True)

    # Additive enterprise detail snapshot.
    sequence = fields.Integer(default=10)
    description = fields.Char()
    severity = fields.Selection(
        [("minor","Minor"),("moderate","Moderate"),("major","Major"),("critical","Critical")],
        default="moderate", required=True, index=True,
    )
    points = fields.Float(default=0.0)
    fine_due_date = fields.Date(index=True)
    payroll_deduction_allowed = fields.Boolean(related="violation_code_id.payroll_deduction_allowed", readonly=True)
    settlement_ids = fields.One2many("fleetone.violation.settlement","violation_line_id",readonly=True,copy=False)
    settled_amount = fields.Monetary(currency_field="currency_id",compute="_compute_settlement",store=True)
    outstanding_amount = fields.Monetary(currency_field="currency_id",compute="_compute_settlement",store=True)
    point_ledger_ids = fields.One2many("fleetone.violation.point.ledger","line_id",readonly=True,copy=False)

    @api.depends("settlement_ids.amount","settlement_ids.state","cost")
    def _compute_settlement(self):
        for line in self:
            posted=line.settlement_ids.filtered(lambda item:item.state=="posted")
            line.settled_amount=sum(posted.mapped("amount"))
            line.outstanding_amount=max(line.cost-line.settled_amount,0.0)

    @api.onchange("violation_code_id")
    def _onchange_violation_code_id(self):
        for line in self:
            code=line.violation_code_id
            if not code: continue
            line.description=code.name
            line.cost=code.default_fine
            line.points=code.default_points
            line.severity=code.severity
            if line.violation_id and not line.fine_due_date and code.default_due_days:
                line.fine_due_date=fields.Date.add(line.violation_id.violation_date,days=code.default_due_days)
            if line.is_payroll_deduct and not code.payroll_deduction_allowed:
                line.is_payroll_deduct=False

    # Original method name preserved.
    @api.constrains("cost","points")
    def _check_cost(self):
        for line in self:
            if line.cost is not None and line.cost<0:
                raise ValidationError(_("Violation cost cannot be negative."))
            if line.points<0:
                raise ValidationError(_("Violation points cannot be negative."))

    # Original method name preserved.
    @api.constrains("violation_code_id","company_id")
    def _check_company_consistency(self):
        for line in self:
            code=line.violation_code_id
            if code and code.company_id and code.company_id!=line.company_id:
                raise ValidationError(_("Violation Code company must match the Violation Event company."))
            if line.is_payroll_deduct and code and not code.payroll_deduction_allowed:
                raise ValidationError(_("This Violation Code is not configured for payroll-deduction reference handling."))

    @api.model_create_multi
    def create(self, vals_list):
        require_violation_user(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            violation=self.env["fleetone.driver.violation"].browse(vals.get("violation_id"))
            if not violation:
                raise ValidationError(_("Violation Event is required."))
            if violation.state not in ("draft","review"):
                raise UserError(_("Violation Details can only be added before confirmation."))
            code=self.env["fleetone.violation.code"].browse(vals.get("violation_code_id"))
            if code:
                vals.setdefault("description",code.name)
                vals.setdefault("cost",code.default_fine)
                vals.setdefault("points",code.default_points)
                vals.setdefault("severity",code.severity)
                if code.default_due_days and not vals.get("fine_due_date"):
                    vals["fine_due_date"]=fields.Date.add(violation.violation_date,days=code.default_due_days)
            prepared.append(vals)
        records=super().create(prepared)
        records._check_company_consistency()
        for line in records:
            line.violation_id._create_event("detail_added",_("Violation Detail added: %s") % line.violation_code_id.display_name,line=line)
        return records

    def write(self, vals):
        vals=dict(vals); internal=is_internal_violation_operation(self.env)
        if not internal:
            require_violation_user(self.env)
            if "is_paid" in vals:
                raise AccessError(_("Settlement status is maintained only by posted Settlement evidence."))
            if any(line.violation_id.state not in ("draft","review") for line in self):
                allowed={"note","active"}
                if set(vals)-allowed:
                    raise AccessError(_("Confirmed Violation Details are evidence and cannot be edited directly."))
        result=super().write(vals); self._check_company_consistency(); return result

    def unlink(self):
        require_violation_user(self.env)
        for line in self:
            if line.violation_id.state not in ("draft","review"):
                raise UserError(_("Confirmed Violation Details cannot be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def action_open_violation(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Violation"),"res_model":"fleetone.driver.violation","res_id":self.violation_id.id,"view_mode":"form","target":"current"}

    def action_open_code(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Violation Code"),"res_model":"fleetone.violation.code","res_id":self.violation_code_id.id,"view_mode":"form","target":"current"}

    def action_open_settlement_wizard(self):
        self.ensure_one(); require_violation_officer(self.env)
        if self.outstanding_amount<=0:
            raise UserError(_("This Violation Detail is already fully settled."))
        return {
            "type":"ir.actions.act_window","name":_("Record Settlement"),
            "res_model":"fleetone.violation.settle.wizard","view_mode":"form","target":"new",
            "context":{"default_violation_id":self.violation_id.id,"default_violation_line_id":self.id},
        }
