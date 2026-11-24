
# -*- coding: utf-8 -*-
"""Canonical time-bounded Unit–Driver assignment history.

The model identity is a published handoff from ``fleetone_driver`` #7.  Addon
#26 therefore keeps that predecessor API intact and adds Assignment provenance
without replacing the original contract.  The operational Assignment engine
uses the same rows rather than creating a second driver-history model.
"""

from datetime import datetime

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_assignment_operation, require_assignment_viewer


class FleetOneDriverAssignment(models.Model):
    _name = "fleetone.driver.assignment"
    _description = "Driver Assignment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start_datetime desc, id desc"
    _check_company_auto = True

    # -------------------------------------------------------------------------
    # Predecessor contract — preserved from FleetOne Driver #7
    # -------------------------------------------------------------------------
    name = fields.Char(
        string="Assignment Reference",
        required=True,
        default="/",
        copy=False,
        tracking=True,
        help="Stable reference for this Unit–Driver assignment period.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
    )
    active = fields.Boolean(
        default=True,
        help="Archived periods remain available as historical evidence.",
    )
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver",
        required=True,
        index=True,
        ondelete="restrict",
        tracking=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        index=True,
        ondelete="restrict",
        tracking=True,
    )
    employee_id = fields.Many2one(
        "hr.employee",
        string="Employee",
        index=True,
        ondelete="set null",
        tracking=True,
    )
    start_datetime = fields.Datetime(
        string="Start",
        required=True,
        default=fields.Datetime.now,
        index=True,
        tracking=True,
    )
    stop_datetime = fields.Datetime(
        string="Stop",
        index=True,
        tracking=True,
        help="Empty means that this is the current Unit–Driver period.",
    )
    is_current = fields.Boolean(
        string="Current",
        compute="_compute_is_current",
        store=True,
        index=True,
        help="True while Stop is empty.",
    )
    state = fields.Selection(
        [
            ("active", "Active"),
            ("closed", "Closed"),
        ],
        string="Status",
        compute="_compute_state",
        store=True,
        tracking=True,
        help="Technical status derived from the Stop timestamp.",
    )
    start_odometer = fields.Float(
        string="Start Odometer",
        tracking=True,
        help="Odometer snapshot at assignment start.",
    )
    stop_odometer = fields.Float(
        string="Stop Odometer",
        tracking=True,
        help="Odometer snapshot at assignment close.",
    )
    start_hour_meter = fields.Float(
        string="Start Hour Meter",
        tracking=True,
        help="Hour-meter snapshot at assignment start.",
    )
    stop_hour_meter = fields.Float(
        string="Stop Hour Meter",
        tracking=True,
        help="Hour-meter snapshot at assignment close.",
    )
    notes = fields.Text(string="Notes")

    # -------------------------------------------------------------------------
    # Addon #26 provenance — additive, never a replacement for the handoff
    # -------------------------------------------------------------------------
    assignment_id = fields.Many2one(
        "fleetone.assignment",
        string="Controlled Assignment",
        ondelete="set null",
        index=True,
        readonly=True,
        copy=False,
    )
    assignment_line_id = fields.Many2one(
        "fleetone.assignment.line",
        string="Assignment Line",
        ondelete="set null",
        index=True,
        readonly=True,
        copy=False,
    )
    start_location_id = fields.Many2one(
        "fleetone.location",
        string="Start Location",
        ondelete="set null",
        readonly=True,
        copy=False,
    )
    stop_location_id = fields.Many2one(
        "fleetone.location",
        string="Stop Location",
        ondelete="set null",
        readonly=True,
        copy=False,
    )
    source = fields.Selection(
        [
            ("assignment", "FleetOne Assignment"),
            ("driver_bridge", "Driver Current-Unit Bridge"),
        ],
        string="Source",
        default="driver_bridge",
        required=True,
        index=True,
        readonly=True,
        copy=False,
    )
    close_reason = fields.Text(string="Close Reason", readonly=True, copy=False)

    # -------------------------------------------------------------------------
    # Computed predecessor fields
    # -------------------------------------------------------------------------
    @api.depends("stop_datetime")
    def _compute_is_current(self):
        for record in self:
            record.is_current = not bool(record.stop_datetime)

    @api.depends("stop_datetime")
    def _compute_state(self):
        for record in self:
            record.state = "closed" if record.stop_datetime else "active"

    # -------------------------------------------------------------------------
    # Integrity
    # -------------------------------------------------------------------------
    @api.constrains("start_datetime", "stop_datetime")
    def _check_dates(self):
        for record in self:
            if (
                record.start_datetime
                and record.stop_datetime
                and record.stop_datetime < record.start_datetime
            ):
                raise ValidationError(_("Stop Datetime cannot precede Start Datetime."))

    @api.constrains(
        "driver_id",
        "vehicle_id",
        "start_datetime",
        "stop_datetime",
        "company_id",
    )
    def _check_overlaps(self):
        """One Driver and one Unit may each occupy only one period at a time."""
        max_dt = datetime.max
        for record in self:
            if not record.start_datetime or not record.company_id:
                continue
            others = self.search(
                [
                    ("id", "!=", record.id),
                    ("company_id", "=", record.company_id.id),
                    "|",
                    ("driver_id", "=", record.driver_id.id),
                    ("vehicle_id", "=", record.vehicle_id.id),
                ]
            )
            record_end = record.stop_datetime or max_dt
            for other in others:
                other_end = other.stop_datetime or max_dt
                if record.start_datetime < other_end and other.start_datetime < record_end:
                    resource = (
                        _("Driver %s") % record.driver_id.display_name
                        if other.driver_id == record.driver_id
                        else _("Unit %s") % record.vehicle_id.display_name
                    )
                    raise ValidationError(
                        _(
                            "%(resource)s has an overlapping Unit–Driver period (%(reference)s).",
                            resource=resource,
                            reference=other.display_name,
                        )
                    )

    # -------------------------------------------------------------------------
    # Authorization / bridge helpers
    # -------------------------------------------------------------------------
    def _user_can_manage_periods(self):
        user = self.env.user
        return bool(
            self.env.is_superuser()
            or user.has_group("fleetone_assignment.group_fleetone_assignment_manager")
            or user.has_group("fleetone_driver.group_driver_manager")
        )

    @api.model
    def _meter_snapshot_values(self, vehicle, prefix):
        values = {}
        if "odometer" in vehicle._fields:
            values[f"{prefix}_odometer"] = float(vehicle.odometer or 0.0)
        if "fleetone_hour_meter" in vehicle._fields:
            values[f"{prefix}_hour_meter"] = float(vehicle.fleetone_hour_meter or 0.0)
        return values

    @api.model
    def _open_conflicts_for_values(self, vals):
        company_id = vals.get("company_id")
        driver_id = vals.get("driver_id")
        vehicle_id = vals.get("vehicle_id")
        if not company_id or not driver_id or not vehicle_id:
            return self.browse()
        return self.search(
            [
                ("company_id", "=", company_id),
                ("stop_datetime", "=", False),
                "|",
                ("driver_id", "=", driver_id),
                ("vehicle_id", "=", vehicle_id),
            ],
            order="start_datetime desc, id desc",
        )

    def _assert_bridge_conflict_can_auto_close(self, stop_at):
        for conflict in self:
            line = conflict.assignment_line_id
            controlled_live = bool(
                conflict.assignment_id
                and conflict.assignment_id.state in ("active", "on_hold")
                and line
                and line.state == "active"
            )
            if controlled_live:
                raise ValidationError(
                    _(
                        "Unit–Driver period %(period)s belongs to active Assignment %(assignment)s. "
                        "Use the controlled Reassign/Close workflow instead of changing the current Driver directly.",
                        period=conflict.display_name,
                        assignment=conflict.assignment_id.display_name,
                    )
                )
            if conflict.start_datetime and stop_at < conflict.start_datetime:
                raise ValidationError(
                    _(
                        "Cannot back-date a new Unit–Driver period before open period %(period)s. "
                        "Close the existing period explicitly first.",
                        period=conflict.display_name,
                    )
                )
        return True

    @api.model
    def _close_bridge_conflicts_before_create(self, vals):
        conflicts = self._open_conflicts_for_values(vals)
        if not conflicts:
            return True

        start_at = vals.get("start_datetime") or fields.Datetime.now()
        conflicts._assert_bridge_conflict_can_auto_close(start_at)
        for conflict in conflicts:
            conflict._internal_close(
                start_at,
                _("Automatically closed when the current Unit/Driver bridge changed."),
            )
        return True

    # -------------------------------------------------------------------------
    # CRUD — predecessor-compatible, enterprise-hardened
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        internal = is_internal_assignment_operation(self.env)
        if not internal and not self._user_can_manage_periods():
            raise AccessError(
                _("Unit–Driver periods are created only by Driver or Assignment management workflows.")
            )

        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)

            company = self.env["res.company"].browse(vals.get("company_id"))
            driver = self.env["fleetone.driver"].browse(vals.get("driver_id"))
            vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id"))
            if not company:
                company = self.env.company
                vals["company_id"] = company.id
            if not driver or not vehicle:
                raise ValidationError(_("Driver and Unit are required for a Unit–Driver period."))
            if driver.company_id != company or vehicle.company_id != company:
                raise ValidationError(_("Driver, Unit and Unit–Driver period must belong to the same company."))
            if not driver.operational_eligible:
                raise ValidationError(_("Only an operationally eligible Driver can open a Unit–Driver period."))

            vals.setdefault("start_datetime", fields.Datetime.now())
            vals.setdefault("employee_id", driver.employee_id.id if driver.employee_id else False)
            if vals.get("name") in (False, "/", None):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fleetone.driver.assignment"
                ) or "/"
            for key, value in self._meter_snapshot_values(vehicle, "start").items():
                vals.setdefault(key, value)

            if not internal:
                # Compatibility path consumed by Driver #7.  Client input can
                # never forge provenance into the controlled Assignment engine.
                vals.pop("assignment_id", None)
                vals.pop("assignment_line_id", None)
                vals.pop("stop_location_id", None)
                vals.pop("close_reason", None)
                vals["source"] = "driver_bridge"
                vals["stop_datetime"] = False
                vals["stop_odometer"] = 0.0
                vals["stop_hour_meter"] = 0.0
                self._close_bridge_conflicts_before_create(vals)
            else:
                conflicts = self._open_conflicts_for_values(vals)
                if conflicts:
                    raise ValidationError(
                        _(
                            "A controlled Assignment cannot create a new Unit–Driver period while "
                            "the Driver or Unit already has an open period."
                        )
                    )

            prepared.append(vals)

        records = super().create(prepared)
        # Retained predecessor method contract.  Normally idempotent because
        # bridge conflicts are already closed before the constrained create.
        if not internal:
            records._auto_close_previous_open_assignments()
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_assignment_operation(self.env)
        if internal:
            protected_identity = {"driver_id", "vehicle_id", "company_id", "start_datetime"}
            if protected_identity.intersection(vals):
                raise AccessError(_("Unit–Driver period identity is immutable after creation."))
            return super().write(vals)

        if not self._user_can_manage_periods():
            raise AccessError(_("Driver or Assignment Manager access is required."))

        # Notes/archive remain human-editable for the published predecessor
        # contract.  Lifecycle, meter evidence and provenance use actions only.
        allowed = {"notes", "active"}
        forbidden = set(vals) - allowed
        if forbidden:
            raise AccessError(
                _(
                    "Use Close/Reopen or the controlled Assignment workflow for period lifecycle fields: %s",
                    ", ".join(sorted(forbidden)),
                )
            )

        if vals.get("active") is False:
            controlled_live = self.filtered(
                lambda period: period.assignment_id
                and period.assignment_id.state in ("active", "on_hold")
                and period.assignment_line_id
                and period.assignment_line_id.state == "active"
            )
            if controlled_live:
                raise UserError(
                    _(
                        "An active controlled Assignment period cannot be archived independently. "
                        "Close or reassign the parent Assignment first."
                    )
                )
        return super().write(vals)

    def unlink(self):
        raise AccessError(_("Unit–Driver period history is retained as operational evidence."))

    # -------------------------------------------------------------------------
    # Published predecessor API
    # -------------------------------------------------------------------------
    def _auto_close_previous_open_assignments(self):
        """Close older open periods sharing this Driver or Unit.

        This preserves Driver #7's handoff intent for direct current-driver
        changes, but never silently breaks a live controlled Assignment.
        """
        for record in self:
            conflicts = self.search(
                [
                    ("id", "!=", record.id),
                    ("company_id", "=", record.company_id.id),
                    ("stop_datetime", "=", False),
                    "|",
                    ("driver_id", "=", record.driver_id.id),
                    ("vehicle_id", "=", record.vehicle_id.id),
                ]
            )
            if not conflicts:
                continue
            conflicts._assert_bridge_conflict_can_auto_close(record.start_datetime)
            for conflict in conflicts:
                conflict._internal_close(
                    record.start_datetime,
                    _("Automatically closed by a newer Unit–Driver assignment period."),
                )
        return True

    def action_close(self):
        if not self._user_can_manage_periods():
            raise AccessError(_("Driver or Assignment Manager access is required to close a period."))
        now = fields.Datetime.now()
        for record in self:
            if record.stop_datetime:
                continue

            controlled_live = bool(
                record.assignment_id
                and record.assignment_id.state in ("active", "on_hold")
                and record.assignment_line_id
                and record.assignment_line_id.state == "active"
            )
            if controlled_live:
                raise UserError(
                    _(
                        "Period %(period)s belongs to active Assignment %(assignment)s. "
                        "Use the controlled Reassign/Close workflow instead.",
                        period=record.display_name,
                        assignment=record.assignment_id.display_name,
                    )
                )

            record._internal_close(now, _("Closed manually by %s.") % self.env.user.display_name)

            # A bridge period represents the current Driver contract from
            # fleetone_driver. Closing it manually must not leave the Unit
            # pointing at a Driver whose published period is already closed.
            if (
                record.source == "driver_bridge"
                and record.vehicle_id.fleetone_driver_id == record.driver_id
            ):
                record.vehicle_id.write({"fleetone_driver_id": False})
        return True

    def action_reopen(self):
        if not self._user_can_manage_periods():
            raise AccessError(_("Driver or Assignment Manager access is required to reopen a period."))
        for record in self:
            if not record.stop_datetime:
                continue
            if record.assignment_id or record.source == "assignment":
                raise UserError(
                    _("A period owned by a controlled Assignment cannot be reopened independently.")
                )
            conflicts = self.search(
                [
                    ("id", "!=", record.id),
                    ("company_id", "=", record.company_id.id),
                    ("stop_datetime", "=", False),
                    "|",
                    ("driver_id", "=", record.driver_id.id),
                    ("vehicle_id", "=", record.vehicle_id.id),
                ],
                limit=1,
            )
            if conflicts:
                raise ValidationError(
                    _("Close the current conflicting Unit–Driver period before reopening this one.")
                )
            record.with_context(**internal_context()).write(
                {
                    "stop_datetime": False,
                    "stop_odometer": 0.0,
                    "stop_hour_meter": 0.0,
                    "stop_location_id": False,
                    "close_reason": False,
                }
            )

            # Reopening a predecessor bridge period re-establishes the same
            # current Driver on the Unit. The Driver hook sees this open row
            # and therefore does not create a duplicate period.
            if record.vehicle_id.fleetone_driver_id != record.driver_id:
                record.vehicle_id.write({"fleetone_driver_id": record.driver_id.id})
        return True

    # -------------------------------------------------------------------------
    # Addon #26 controlled lifecycle/navigation
    # -------------------------------------------------------------------------
    def _internal_close(self, stop_at, reason, stop_location=None, cancelled=False):
        """Close a period with immutable stop evidence.

        ``cancelled`` is kept as an internal compatibility argument for the
        Assignment-line cancellation path.  The predecessor's public state
        contract remains strictly ``active``/``closed`` and is derived from
        ``stop_datetime``.
        """
        for period in self:
            if period.stop_datetime:
                continue
            if stop_at < period.start_datetime:
                raise ValidationError(_("Stop Datetime cannot precede Start Datetime."))
            values = {
                "stop_datetime": stop_at,
                "close_reason": reason,
                "stop_location_id": stop_location.id if stop_location else False,
            }
            for key, value in self._meter_snapshot_values(period.vehicle_id, "stop").items():
                values[key] = value
            period.with_context(**internal_context()).write(values)
        return True

    def action_open_assignment(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        if not self.assignment_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment"),
            "res_model": "fleetone.assignment",
            "res_id": self.assignment_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_vehicle(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit"),
            "res_model": "fleet.vehicle",
            "res_id": self.vehicle_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_driver(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

