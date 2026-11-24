



# -*- coding: utf-8 -*-
"""FleetOne Trip header, dispatch lifecycle, operational snapshots, and KPI evidence."""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_trip_operation,
    require_trip_manager,
    require_trip_user,
    require_trip_viewer,
)


class FleetOneTrip(models.Model):
    _name = "fleetone.trip"
    _description = "FleetOne Trip"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "planned_start desc, id desc"
    _rec_name = "name"

    # Identity / ownership
    name = fields.Char(string="Trip No.", required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    title = fields.Char(required=True, tracking=True, index=True)
    external_reference = fields.Char(index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    responsible_user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="restrict", tracking=True, domain="[('share', '=', False)]", string='Trip Owner')
    active = fields.Boolean(default=True, tracking=True)
    priority = fields.Selection([("0", "Normal"), ("1", "Important"), ("2", "Urgent"), ("3", "Critical")], default="0", tracking=True)
    tag_ids = fields.Many2many(
        "fleetone.trip.tag",
        "fleetone_trip_tag_rel",
        "trip_id",
        "tag_id",
        string="Tags",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )

    _uniq_trip_name_company = models.Constraint(
        "UNIQUE(name, company_id)",
        "Trip Number must be unique per company.",
    )

    # Route / assignment / canonical resources
    route_id = fields.Many2one(
        "fleetone.trip.route",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    assignment_id = fields.Many2one(
        "fleetone.assignment",
        string="Assignment",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('approved', 'active', 'on_hold'))]",
    )
    assignment_line_id = fields.Many2one(
        "fleetone.assignment.line",
        string="Assignment Line",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('assignment_id', '=', assignment_id)]",
    )
    driver_assignment_id = fields.Many2one(
        "fleetone.driver.assignment",
        string="Unit / Driver Period",
        ondelete="restrict",
        readonly=True,
        copy=False,
        index=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
    )
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('operational_eligible', '=', True)]",
    )
    employee_id = fields.Many2one("hr.employee", related="driver_id.employee_id", store=True, readonly=True)
    partner_id = fields.Many2one("res.partner", string="Customer / Consignee", ondelete="restrict", index=True, tracking=True)
    department_id = fields.Many2one("fleetone.department", ondelete="restrict", tracking=True, domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    origin_location_id = fields.Many2one("fleetone.location", string="Origin", ondelete="restrict", tracking=True, domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    destination_location_id = fields.Many2one("fleetone.location", string="Destination", ondelete="restrict", tracking=True, domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    # Planning / execution
    planned_start = fields.Datetime(required=True, default=fields.Datetime.now, tracking=True, index=True)
    planned_end = fields.Datetime(tracking=True, index=True)
    actual_start = fields.Datetime(readonly=True, copy=False, tracking=True, index=True)
    actual_end = fields.Datetime(readonly=True, copy=False, tracking=True, index=True)
    planned_distance = fields.Float(digits=(16, 3), tracking=True)
    start_odometer = fields.Float(digits=(16, 3), readonly=True, copy=False, tracking=True)
    end_odometer = fields.Float(digits=(16, 3), readonly=True, copy=False, tracking=True)
    start_hour_meter = fields.Float(digits=(16, 3), readonly=True, copy=False, tracking=True)
    end_hour_meter = fields.Float(digits=(16, 3), readonly=True, copy=False, tracking=True)
    actual_distance = fields.Float(compute="_compute_kpis", store=True, digits=(16, 3))
    planned_duration_hours = fields.Float(compute="_compute_kpis", store=True)
    actual_duration_hours = fields.Float(compute="_compute_live_kpis")
    average_speed = fields.Float(compute="_compute_live_kpis")
    distance_variance = fields.Float(compute="_compute_live_kpis")
    delay_minutes = fields.Float(compute="_compute_live_kpis")
    on_time = fields.Boolean(compute="_compute_live_kpis")
    late_tolerance_minutes = fields.Integer(default=15, tracking=True)
    require_pretrip_inspection = fields.Boolean(default=True, tracking=True)
    require_posttrip_inspection = fields.Boolean(default=False, tracking=True)

    # Tracker snapshots: read-only evidence; Trip never owns Tracker current-location lifecycle.
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", readonly=True, copy=False, ondelete="set null")
    tracker_start_location_id = fields.Many2one("fleetone.tracker.location", readonly=True, copy=False, ondelete="set null")
    tracker_start_location_code = fields.Char(readonly=True, copy=False)
    tracker_start_location_name = fields.Char(readonly=True, copy=False)
    tracker_end_location_id = fields.Many2one("fleetone.tracker.location", readonly=True, copy=False, ondelete="set null")
    tracker_end_location_code = fields.Char(readonly=True, copy=False)
    tracker_end_location_name = fields.Char(readonly=True, copy=False)

    # Content / evidence
    instructions = fields.Text()
    completion_notes = fields.Text(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)
    stop_ids = fields.One2many("fleetone.trip.stop", "trip_id", string="Stops", copy=True)
    line_ids = fields.One2many("fleetone.trip.line", "trip_id", string="Manifest", copy=True)
    expense_ids = fields.One2many("fleetone.trip.expense", "trip_id", string="Expenses", copy=False)
    inspection_ids = fields.One2many("fleetone.trip.inspection", "trip_id", string="Inspections", copy=False)
    event_ids = fields.One2many("fleetone.trip.event", "trip_id", string="Event History", readonly=True, copy=False)

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("planned", "Planned"),
            ("en_route", "En Route"),
            ("completed", "Completed"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    planned_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    planned_at = fields.Datetime(readonly=True, copy=False)
    started_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    completed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    cancelled_by_id = fields.Many2one("res.users", readonly=True, copy=False)

    # Dashboard/smart metrics
    stop_count = fields.Integer(compute="_compute_counts")
    completed_stop_count = fields.Integer(compute="_compute_counts")
    inspection_count = fields.Integer(compute="_compute_counts")
    failed_inspection_count = fields.Integer(compute="_compute_counts")
    expense_count = fields.Integer(compute="_compute_counts")
    approved_expense_total = fields.Monetary(currency_field="currency_id", compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    manifest_count = fields.Integer(compute="_compute_counts")
    delivered_manifest_count = fields.Integer(compute="_compute_counts")
    tickler_count = fields.Integer(compute="_compute_counts")
    currency_id = fields.Many2one(related="company_id.currency_id", store=True, readonly=True)
    stop_completion_percent = fields.Float(compute="_compute_counts")
    manifest_completion_percent = fields.Float(compute="_compute_counts")
    is_overdue = fields.Boolean(compute="_compute_live_status")

    @api.depends("planned_start", "planned_end", "start_odometer", "end_odometer")
    def _compute_kpis(self):
        for trip in self:
            trip.planned_duration_hours = max((trip.planned_end - trip.planned_start).total_seconds() / 3600.0, 0.0) if trip.planned_start and trip.planned_end else 0.0
            trip.actual_distance = max(trip.end_odometer - trip.start_odometer, 0.0) if trip.end_odometer and trip.end_odometer >= trip.start_odometer else 0.0

    @api.depends("actual_start", "actual_end", "actual_distance", "planned_distance", "planned_end", "late_tolerance_minutes")
    def _compute_live_kpis(self):
        now = fields.Datetime.now()
        for trip in self:
            if trip.actual_start:
                actual_end = trip.actual_end or now
                trip.actual_duration_hours = max((actual_end - trip.actual_start).total_seconds() / 3600.0, 0.0)
            else:
                trip.actual_duration_hours = 0.0
            trip.average_speed = trip.actual_distance / trip.actual_duration_hours if trip.actual_distance and trip.actual_duration_hours > 0 else 0.0
            trip.distance_variance = trip.actual_distance - trip.planned_distance if trip.planned_distance else 0.0
            if trip.planned_end and trip.actual_end:
                trip.delay_minutes = max((trip.actual_end - trip.planned_end).total_seconds() / 60.0, 0.0)
                trip.on_time = trip.delay_minutes <= trip.late_tolerance_minutes
            else:
                trip.delay_minutes = 0.0
                trip.on_time = False

    @api.depends("stop_ids.state", "inspection_ids.passed", "inspection_ids.state", "expense_ids.state", "expense_ids.amount", "event_ids", "line_ids.state", "inspection_ids.line_ids.tickler_id")
    def _compute_counts(self):
        for trip in self:
            trip.stop_count = len(trip.stop_ids)
            trip.completed_stop_count = len(trip.stop_ids.filtered(lambda stop: stop.state in ("departed", "skipped")))
            trip.inspection_count = len(trip.inspection_ids)
            trip.failed_inspection_count = len(trip.inspection_ids.filtered(lambda inspection: inspection.state == "posted" and not inspection.passed))
            trip.expense_count = len(trip.expense_ids)
            trip.approved_expense_total = sum(trip.expense_ids.filtered(lambda expense: expense.state == "approved").mapped("amount"))
            trip.event_count = len(trip.event_ids)
            trip.manifest_count = len(trip.line_ids)
            trip.delivered_manifest_count = len(trip.line_ids.filtered(lambda line: line.state == "delivered"))
            trip.tickler_count = len(trip.inspection_ids.mapped("line_ids.tickler_id"))
            trip.stop_completion_percent = (trip.completed_stop_count * 100.0 / trip.stop_count) if trip.stop_count else 0.0
            trip.manifest_completion_percent = (trip.delivered_manifest_count * 100.0 / trip.manifest_count) if trip.manifest_count else 0.0

    @api.depends("state", "planned_start", "planned_end")
    def _compute_live_status(self):
        now = fields.Datetime.now()
        for trip in self:
            if trip.state == "planned":
                trip.is_overdue = bool(trip.planned_start and now > trip.planned_start)
            elif trip.state == "en_route":
                trip.is_overdue = bool(trip.planned_end and now > trip.planned_end)
            else:
                trip.is_overdue = False

    @api.onchange("route_id")
    def _onchange_route_defaults(self):
        for trip in self:
            route = trip.route_id
            if not route:
                continue
            trip.origin_location_id = route.origin_location_id
            trip.destination_location_id = route.destination_location_id
            trip.planned_distance = route.planned_distance
            trip.require_pretrip_inspection = route.default_pretrip_required
            trip.require_posttrip_inspection = route.default_posttrip_required
            trip.late_tolerance_minutes = route.late_tolerance_minutes
            if trip.planned_start and route.planned_duration_hours and not trip.planned_end:
                trip.planned_end = trip.planned_start + timedelta(hours=route.planned_duration_hours)

    @api.onchange("assignment_line_id")
    def _onchange_assignment_line(self):
        for trip in self:
            line = trip.assignment_line_id
            if not line:
                continue
            trip.assignment_id = line.assignment_id
            trip.vehicle_id = line.vehicle_id
            trip.driver_id = line.driver_id
            trip.department_id = line.department_id or line.assignment_id.department_id
            trip.origin_location_id = line.location_id or line.assignment_id.location_id

    @api.constrains("planned_start", "planned_end", "actual_start", "actual_end")
    def _check_dates(self):
        for trip in self:
            if trip.planned_start and trip.planned_end and trip.planned_end <= trip.planned_start:
                raise ValidationError(_("Planned End must be later than Planned Start."))
            if trip.actual_start and trip.actual_end and trip.actual_end < trip.actual_start:
                raise ValidationError(_("Actual End cannot be earlier than Actual Start."))

    @api.constrains("start_odometer", "end_odometer", "start_hour_meter", "end_hour_meter", "planned_distance", "late_tolerance_minutes")
    def _check_meter_values(self):
        for trip in self:
            if min(trip.start_odometer, trip.end_odometer, trip.start_hour_meter, trip.end_hour_meter, trip.planned_distance, float(trip.late_tolerance_minutes)) < 0:
                raise ValidationError(_("Trip meter, distance, and tolerance values cannot be negative."))
            if trip.start_odometer and trip.end_odometer and trip.end_odometer < trip.start_odometer:
                raise ValidationError(_("End Odometer cannot be lower than Start Odometer."))
            if trip.start_hour_meter and trip.end_hour_meter and trip.end_hour_meter < trip.start_hour_meter:
                raise ValidationError(_("End Hour Meter cannot be lower than Start Hour Meter."))

    @api.constrains("company_id", "route_id", "vehicle_id", "driver_id", "assignment_id", "assignment_line_id", "partner_id", "department_id", "origin_location_id", "destination_location_id", "tag_ids")
    def _check_company_scope(self):
        for trip in self:
            if trip.route_id and trip.route_id.company_id and trip.route_id.company_id != trip.company_id:
                raise ValidationError(_("Route must be shared or belong to the Trip company."))
            if trip.partner_id and trip.partner_id.company_id and trip.partner_id.company_id != trip.company_id:
                raise ValidationError(_("Customer / Consignee must be shared or belong to the Trip company."))
            invalid_tags = trip.tag_ids.filtered(lambda tag: tag.company_id and tag.company_id != trip.company_id)
            if invalid_tags:
                raise ValidationError(_("All Trip Tags must be shared or belong to the Trip company."))
            if trip.vehicle_id and trip.vehicle_id.company_id != trip.company_id:
                raise ValidationError(_("Unit and Trip must belong to the same company."))
            if trip.driver_id and trip.driver_id.company_id != trip.company_id:
                raise ValidationError(_("Driver and Trip must belong to the same company."))
            if trip.assignment_id and trip.assignment_id.company_id != trip.company_id:
                raise ValidationError(_("Assignment and Trip must belong to the same company."))
            if trip.assignment_line_id and trip.assignment_line_id.assignment_id != trip.assignment_id:
                raise ValidationError(_("Assignment Line must belong to the selected Assignment."))
            if trip.assignment_line_id and (trip.assignment_line_id.vehicle_id != trip.vehicle_id or trip.assignment_line_id.driver_id != trip.driver_id):
                raise ValidationError(_("Trip Unit/Driver must match the selected Assignment Line."))
            for related, label in ((trip.department_id, _("Department")), (trip.origin_location_id, _("Origin")), (trip.destination_location_id, _("Destination"))):
                if related and related.company_id and related.company_id != trip.company_id:
                    raise ValidationError(_("%(label)s must be shared or belong to the Trip company.", label=label))

    @api.model_create_multi
    def create(self, vals_list):
        require_trip_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Trips must be created in Draft."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.trip") or "New"
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company_scope()
        for record in records:
            record._create_event("created", _("Trip created."))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_trip_operation(self.env)
        if not internal:
            require_trip_user(self.env)
            protected = {
                "state", "actual_start", "actual_end", "start_odometer", "end_odometer",
                "start_hour_meter", "end_hour_meter", "driver_assignment_id",
                "tracker_unit_id", "tracker_start_location_id", "tracker_start_location_code",
                "tracker_start_location_name", "tracker_end_location_id", "tracker_end_location_code",
                "tracker_end_location_name", "planned_by_id", "planned_at", "started_by_id",
                "completed_by_id", "cancelled_by_id", "completion_notes", "cancel_reason",
            }
            if protected.intersection(vals):
                raise AccessError(_("Trip lifecycle/evidence fields can only be changed through workflow actions."))
            identity = {"company_id", "vehicle_id", "driver_id", "assignment_id", "assignment_line_id", "route_id", "planned_start"}
            if identity.intersection(vals) and any(trip.state not in ("draft", "planned") for trip in self):
                raise AccessError(_("Trip resource identity is locked after the Trip starts."))
            if any(trip.state in ("completed", "cancelled") for trip in self):
                allowed = {"active"}
                if set(vals) - allowed:
                    raise AccessError(_("Completed/Cancelled Trips are operationally locked."))
        result = super().write(vals)
        self._check_company_scope()
        if not internal and vals:
            for trip in self:
                trip._create_event("updated", _("Trip details updated: %s") % ", ".join(sorted(vals)))
        return result

    def unlink(self):
        require_trip_manager(self.env)
        for trip in self:
            if trip.state != "draft":
                raise UserError(_("Only Draft Trips may be deleted."))
            lifecycle = trip.event_ids.filtered(lambda event: event.event_type not in ("created", "updated"))
            if lifecycle or trip.inspection_ids or trip.expense_ids:
                raise UserError(_("Trips with operational evidence cannot be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _create_event(self, event_type, message, *, reason=None, stop=None, inspection=None, expense=None, line=None):
        self.ensure_one()
        return self.env["fleetone.trip.event"].sudo().with_context(**internal_context()).create({
            "trip_id": self.id,
            "company_id": self.company_id.id,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "message": message,
            "reason": reason,
            "stop_id": stop.id if stop else False,
            "inspection_id": inspection.id if inspection else False,
            "expense_id": expense.id if expense else False,
            "line_id": line.id if line else False,
        })

    def _validate_assignment_contract(self):
        for trip in self:
            if trip.assignment_line_id:
                line = trip.assignment_line_id
                if line.state != "active" or line.assignment_id.state not in ("active", "on_hold"):
                    raise ValidationError(_("The selected Assignment Line must be Active before the Trip can start."))
                if line.vehicle_id != trip.vehicle_id or line.driver_id != trip.driver_id:
                    raise ValidationError(_("Trip resources must match the active Assignment Line."))
                trip._internal_write({"driver_assignment_id": line.driver_assignment_id.id if line.driver_assignment_id else False})
            elif trip.assignment_id:
                matches = trip.assignment_id.line_ids.filtered(lambda line: line.state == "active" and line.vehicle_id == trip.vehicle_id and line.driver_id == trip.driver_id)
                if not matches:
                    raise ValidationError(_("The selected Assignment does not have an Active line for this Unit/Driver."))
                chosen = matches[:1]
                trip._internal_write({
                    "assignment_line_id": chosen.id,
                    "driver_assignment_id": chosen.driver_assignment_id.id if chosen.driver_assignment_id else False,
                })
            else:
                active_assignment_lines = self.env["fleetone.assignment.line"].search([
                    ("vehicle_id", "=", trip.vehicle_id.id),
                    ("state", "=", "active"),
                    ("assignment_id.state", "in", ("active", "on_hold")),
                ])
                conflicting = active_assignment_lines.filtered(lambda line: line.driver_id != trip.driver_id)
                if conflicting:
                    raise ValidationError(_("This Unit is controlled by an active Assignment for another Driver."))
                period = self.env["fleetone.driver.assignment"].search([
                    ("vehicle_id", "=", trip.vehicle_id.id),
                    ("driver_id", "=", trip.driver_id.id),
                    ("stop_datetime", "=", False),
                ], order="start_datetime desc, id desc", limit=1)
                if period:
                    trip._internal_write({"driver_assignment_id": period.id})
        return True

    def _validate_operational_readiness(self):
        for trip in self:
            if not trip.vehicle_id.fleetone_unit_id:
                raise ValidationError(_("Trip requires a FleetOne-managed Unit."))
            if trip.vehicle_id.fleetone_vehicle_lifecycle_state != "active":
                raise ValidationError(_("Trip Unit must be In Service."))
            if not trip.driver_id.operational_eligible:
                raise ValidationError(_("Trip Driver is not operationally eligible."))
            if not trip.driver_id.license_cert_operationally_compliant:
                raise ValidationError(_("Trip Driver is not operationally compliant for License / Certification."))
            trip._validate_assignment_contract()
        return True

    def _latest_posted_inspection(self, inspection_type):
        self.ensure_one()
        return self.inspection_ids.filtered(lambda inspection: inspection.inspection_type == inspection_type and inspection.state == "posted").sorted(key=lambda inspection: inspection.inspection_datetime, reverse=True)[:1]

    def _capture_tracker_snapshot(self, prefix):
        self.ensure_one()
        tracker = self.env["fleetone.tracker.unit"].search([("vehicle_id", "=", self.vehicle_id.id)], limit=1)
        values = {"tracker_unit_id": tracker.id if tracker else False}
        if tracker:
            values.update({
                f"tracker_{prefix}_location_id": tracker.current_location_id.id if tracker.current_location_id else False,
                f"tracker_{prefix}_location_code": tracker.current_location_code,
                f"tracker_{prefix}_location_name": tracker.current_location_name,
            })
        self._internal_write(values)
        return tracker

    def _load_route_stops(self, replace=False):
        self.ensure_one()
        require_trip_user(self.env)
        if self.state not in ("draft", "planned"):
            raise UserError(_("Route stops can be loaded only before the Trip starts."))
        if not self.route_id:
            raise ValidationError(_("Select a Route first."))
        if self.stop_ids and not replace:
            raise UserError(_("This Trip already has stops. Use the form to adjust them or explicitly replace them."))
        if replace:
            self.stop_ids.unlink()
        commands = []
        for route_stop in self.route_id.stop_ids:
            arrival = self.planned_start + timedelta(hours=route_stop.planned_offset_hours) if self.planned_start else False
            departure = arrival + timedelta(minutes=route_stop.service_duration_minutes) if arrival else False
            commands.append((0, 0, {
                "route_stop_id": route_stop.id,
                "sequence": route_stop.sequence,
                "stop_type": route_stop.stop_type,
                "name": route_stop.name,
                "location_id": route_stop.location_id.id if route_stop.location_id else False,
                "partner_id": route_stop.partner_id.id if route_stop.partner_id else False,
                "latitude": route_stop.latitude,
                "longitude": route_stop.longitude,
                "planned_arrival": arrival,
                "planned_departure": departure,
                "instructions": route_stop.instructions,
            }))
        self.with_context(**internal_context()).write({"stop_ids": commands})
        return True

    def action_load_route_stops(self):
        self.ensure_one()
        return self._load_route_stops(replace=False)

    def action_plan(self):
        require_trip_user(self.env)
        for trip in self:
            if trip.state != "draft":
                raise UserError(_("Only Draft Trips can be Planned."))
            trip._validate_operational_readiness()
            if trip.route_id and not trip.stop_ids:
                trip._load_route_stops(replace=False)
            if not trip.stop_ids:
                raise ValidationError(_("Add at least one Trip Stop before planning."))
            trip._internal_write({"state": "planned", "planned_by_id": self.env.user.id, "planned_at": fields.Datetime.now()})
            trip._create_event("planned", _("Trip planned / dispatched."))
        return True

    def action_back_to_draft(self):
        require_trip_manager(self.env)
        for trip in self:
            if trip.state != "planned":
                raise UserError(_("Only Planned Trips can return to Draft."))
            if trip.inspection_ids.filtered(lambda inspection: inspection.state == "posted"):
                raise UserError(_("A Trip with posted inspection evidence cannot return to Draft."))
            trip._internal_write({"state": "draft", "planned_by_id": False, "planned_at": False})
            trip._create_event("updated", _("Trip returned to Draft."))
        return True

    def action_open_start_wizard(self):
        self.ensure_one()
        require_trip_user(self.env)
        if self.state != "planned":
            raise UserError(_("Only a Planned Trip can be started."))
        inspection = self._latest_posted_inspection("pretrip")
        return {
            "type": "ir.actions.act_window",
            "name": _("Start Trip"),
            "res_model": "fleetone.trip.start.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_trip_id": self.id, "default_inspection_id": inspection.id if inspection else False},
        }

    def _start_trip(self, *, start_datetime, odometer, hour_meter, inspection=None, note=None):
        self.ensure_one()
        require_trip_user(self.env)
        if self.state != "planned":
            raise UserError(_("Only a Planned Trip can be started."))
        self._validate_operational_readiness()
        if self.require_pretrip_inspection:
            inspection = inspection or self._latest_posted_inspection("pretrip")
            if not inspection or inspection.state != "posted" or inspection.inspection_type != "pretrip":
                raise ValidationError(_("A posted Pre-Trip Inspection is required before departure."))
            if not inspection._di_is_departure_clear():
                raise ValidationError(_("The latest posted Pre-Trip Inspection failed. Resolve the findings before starting the Trip."))
        self._capture_tracker_snapshot("start")
        self._internal_write({
            "state": "en_route",
            "actual_start": start_datetime,
            "start_odometer": odometer,
            "start_hour_meter": hour_meter,
            "started_by_id": self.env.user.id,
        })
        self._create_event("started", _("Trip started."), reason=note)
        return True

    def action_open_end_wizard(self):
        self.ensure_one()
        require_trip_user(self.env)
        if self.state != "en_route":
            raise UserError(_("Only an En Route Trip can be completed."))
        inspection = self._latest_posted_inspection("posttrip")
        return {
            "type": "ir.actions.act_window",
            "name": _("Complete Trip"),
            "res_model": "fleetone.trip.end.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_trip_id": self.id, "default_inspection_id": inspection.id if inspection else False, "default_end_odometer": self.start_odometer, "default_end_hour_meter": self.start_hour_meter},
        }

    def _complete_trip(self, *, end_datetime, end_odometer, end_hour_meter, inspection=None, notes=None):
        self.ensure_one()
        require_trip_user(self.env)
        if self.state != "en_route":
            raise UserError(_("Only an En Route Trip can be completed."))
        if end_datetime < self.actual_start:
            raise ValidationError(_("Trip End cannot be earlier than Trip Start."))
        if end_odometer < self.start_odometer or end_hour_meter < self.start_hour_meter:
            raise ValidationError(_("End meter values cannot be lower than start values."))
        if self.require_posttrip_inspection:
            inspection = inspection or self._latest_posted_inspection("posttrip")
            if not inspection or inspection.state != "posted" or inspection.inspection_type != "posttrip":
                raise ValidationError(_("A posted Post-Trip Inspection is required before completion."))
        pending_manifest = self.line_ids.filtered(lambda line: line.state not in ("delivered", "cancelled"))
        if pending_manifest:
            raise ValidationError(_("Complete or cancel all manifest items before completing the Trip."))
        open_stops = self.stop_ids.filtered(lambda stop: stop.state not in ("departed", "skipped"))
        if open_stops:
            raise ValidationError(_("Depart or skip all Trip Stops before completion."))
        self._capture_tracker_snapshot("end")
        self._internal_write({
            "state": "completed",
            "actual_end": end_datetime,
            "end_odometer": end_odometer,
            "end_hour_meter": end_hour_meter,
            "completion_notes": notes,
            "completed_by_id": self.env.user.id,
        })
        self._create_event("completed", _("Trip completed."), reason=notes)
        return True

    def action_open_cancel_wizard(self):
        self.ensure_one()
        require_trip_manager(self.env)
        if self.state in ("completed", "cancelled"):
            raise UserError(_("A terminal Trip cannot be cancelled again."))
        return {"type": "ir.actions.act_window", "name": _("Cancel Trip"), "res_model": "fleetone.trip.cancel.wizard", "view_mode": "form", "target": "new", "context": {"default_trip_id": self.id}}

    def _cancel_trip(self, reason):
        self.ensure_one()
        require_trip_manager(self.env)
        if self.state in ("completed", "cancelled"):
            raise UserError(_("A terminal Trip cannot be cancelled."))
        if not reason or not reason.strip():
            raise ValidationError(_("A cancellation reason is required."))
        if self.state == "en_route":
            raise ValidationError(_("An En Route Trip must be operationally completed; it cannot be silently cancelled after departure."))
        self.stop_ids.filtered(lambda stop: stop.state == "planned").with_context(**internal_context()).write({"state": "skipped", "skip_reason": reason.strip()})
        self.line_ids.filtered(lambda line: line.state == "planned").with_context(**internal_context()).write({"state": "cancelled"})
        self._internal_write({"state": "cancelled", "cancel_reason": reason.strip(), "cancelled_by_id": self.env.user.id})
        self._create_event("cancelled", _("Trip cancelled."), reason=reason.strip())
        return True

    def action_create_pretrip_inspection(self):
        self.ensure_one()
        require_trip_user(self.env)
        inspection = self.env["fleetone.trip.inspection"].create({"trip_id": self.id, "inspection_type": "pretrip", "odometer": self.start_odometer})
        return {"type": "ir.actions.act_window", "name": _("Pre-Trip Inspection"), "res_model": "fleetone.trip.inspection", "res_id": inspection.id, "view_mode": "form", "target": "current"}

    def action_create_posttrip_inspection(self):
        self.ensure_one()
        require_trip_user(self.env)
        if self.state not in ("en_route", "completed"):
            raise UserError(_("Post-Trip Inspection is available for En Route or Completed Trips."))
        inspection = self.env["fleetone.trip.inspection"].create({"trip_id": self.id, "inspection_type": "posttrip", "odometer": self.end_odometer or self.start_odometer})
        return {"type": "ir.actions.act_window", "name": _("Post-Trip Inspection"), "res_model": "fleetone.trip.inspection", "res_id": inspection.id, "view_mode": "form", "target": "current"}

    # Smart/body navigation
    def action_view_stops(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip Stops"), "res_model": "fleetone.trip.stop", "view_mode": "list,form", "domain": [("trip_id", "=", self.id)], "context": {"default_trip_id": self.id}}

    def action_view_inspections(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip Inspections"), "res_model": "fleetone.trip.inspection", "view_mode": "list,form", "domain": [("trip_id", "=", self.id)], "context": {"default_trip_id": self.id}}

    def action_view_expenses(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip Expenses"), "res_model": "fleetone.trip.expense", "view_mode": "list,form,pivot,graph", "domain": [("trip_id", "=", self.id)], "context": {"default_trip_id": self.id}}

    def action_view_events(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip Events"), "res_model": "fleetone.trip.event", "view_mode": "list,form", "domain": [("trip_id", "=", self.id)]}

    def action_view_manifest(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip Manifest"), "res_model": "fleetone.trip.line", "view_mode": "list,form,pivot,graph", "domain": [("trip_id", "=", self.id)], "context": {"default_trip_id": self.id}}

    def action_view_ticklers(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip Inspection Ticklers"), "res_model": "fleetone.vehicle.tickler", "view_mode": "list,form", "domain": [("trip_id", "=", self.id)]}

    def action_open_assignment(self):
        self.ensure_one(); require_trip_viewer(self.env)
        if not self.assignment_id: return False
        return {"type": "ir.actions.act_window", "name": _("Assignment"), "res_model": "fleetone.assignment", "res_id": self.assignment_id.id, "view_mode": "form", "target": "current"}

    def action_open_vehicle(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Unit"), "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form", "target": "current"}

    def action_open_driver(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Driver"), "res_model": "fleetone.driver", "res_id": self.driver_id.id, "view_mode": "form", "target": "current"}

    def action_open_tracker(self):
        self.ensure_one(); require_trip_viewer(self.env)
        tracker = self.tracker_unit_id or self.env["fleetone.tracker.unit"].search([("vehicle_id", "=", self.vehicle_id.id)], limit=1)
        if not tracker: return False
        return {"type": "ir.actions.act_window", "name": _("Tracker Unit"), "res_model": "fleetone.tracker.unit", "res_id": tracker.id, "view_mode": "form", "target": "current"}

    def action_open_meter_readings(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Unit Meter Readings"), "res_model": "fleetone.vehicle.meter.line", "view_mode": "list,form", "domain": [("vehicle_id", "=", self.vehicle_id.id)]}

    def action_open_fuel_window(self):
        self.ensure_one(); require_trip_viewer(self.env)
        domain = [("vehicle_id", "=", self.vehicle_id.id)]
        start = self.actual_start or self.planned_start
        end = self.actual_end or self.planned_end
        if start: domain.append(("transaction_date", ">=", start))
        if end: domain.append(("transaction_date", "<=", end))
        return {"type": "ir.actions.act_window", "name": _("Fuel Tickets in Trip Window"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": domain}

    def action_print_trip_sheet(self):
        self.ensure_one(); require_trip_viewer(self.env)
        return self.env.ref("fleetone_trip.action_report_trip_sheet").report_action(self)

    def action_print_trip_completion(self):
        self.ensure_one(); require_trip_viewer(self.env)
        if self.state != "completed":
            raise UserError(_("Trip Completion report is available only after completion."))
        return self.env.ref("fleetone_trip.action_report_trip_completion").report_action(self)

    @api.model
    def _cron_review_trip_deadlines(self):
        now = fields.Datetime.now()
        trips = self.search([
            ("state", "in", ("planned", "en_route")),
            ("actual_end", "=", False),
            "|", "&", ("state", "=", "planned"), ("planned_start", "<", now),
                 "&", ("state", "=", "en_route"), ("planned_end", "<", now),
        ], limit=300)
        activity_type = self.env.ref("fleetone_trip.mail_activity_type_trip_review", raise_if_not_found=False)
        if not activity_type:
            return True
        Activity = self.env["mail.activity"]
        model_id = self.env["ir.model"]._get_id(self._name)
        for trip in trips:
            if Activity.search_count([("res_model_id", "=", model_id), ("res_id", "=", trip.id), ("activity_type_id", "=", activity_type.id), ("user_id", "=", trip.responsible_user_id.id)]):
                continue
            trip.activity_schedule(activity_type_id=activity_type.id, user_id=trip.responsible_user_id.id, summary=_("Trip schedule review"), note=_("This Trip is past its planned dispatch/completion time and requires review."))
        return True




