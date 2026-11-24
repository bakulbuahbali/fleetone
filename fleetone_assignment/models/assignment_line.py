
# -*- coding: utf-8 -*-
"""Unit–Driver lines and operational readiness checks."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_assignment_operation, require_assignment_user, require_assignment_viewer


class FleetOneAssignmentLine(models.Model):
    _name = "fleetone.assignment.line"
    _description = "FleetOne Assignment Line"
    _order = "sequence, id"

    assignment_id = fields.Many2one(
        "fleetone.assignment",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        related="assignment_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    sequence = fields.Integer(default=10)

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
    )
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver",
        required=True,
        ondelete="restrict",
        index=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('operational_eligible', '=', True)]",
    )
    employee_id = fields.Many2one(
        "hr.employee",
        related="driver_id.employee_id",
        store=True,
        readonly=True,
        string="HR Employee",
    )
    driver_partner_id = fields.Many2one(
        "res.partner",
        related="driver_id.partner_id",
        store=True,
        readonly=True,
        string="Driver Contact",
    )
    department_id = fields.Many2one(
        "fleetone.department",
        string="Department",
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    location_id = fields.Many2one(
        "fleetone.location",
        string="Location",
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    role = fields.Selection(
        [
            ("primary_driver", "Primary Driver"),
            ("relief_driver", "Relief Driver"),
            ("operator", "Operator"),
            ("support", "Support"),
        ],
        default="primary_driver",
        required=True,
    )

    planned_start = fields.Datetime(
        string="Line Planned Start",
        required=True,
        index=True,
    )
    planned_end = fields.Datetime(
        string="Line Planned End",
        index=True,
    )
    effective_start = fields.Datetime(readonly=True, copy=False, index=True)
    effective_end = fields.Datetime(readonly=True, copy=False, index=True)

    state = fields.Selection(
        [
            ("planned", "Planned"),
            ("active", "Active"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        default="planned",
        required=True,
        readonly=True,
        copy=False,
        index=True,
    )
    completion_reason = fields.Text(readonly=True, copy=False)

    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )
    operational_rate = fields.Monetary(
        currency_field="currency_id",
        string="Operational Rate / Hour",
        help="Analysis-only snapshot; no accounting or payroll posting is performed.",
    )
    estimated_hours = fields.Float(compute="_compute_estimate", store=True)
    estimated_amount = fields.Monetary(
        currency_field="currency_id",
        compute="_compute_estimate",
        store=True,
    )
    note = fields.Text()

    tracker_unit_id = fields.Many2one(
        "fleetone.tracker.unit",
        string="Tracker Unit",
        compute="_compute_tracker_snapshot",
    )
    tracker_current_location = fields.Char(
        string="Tracker Current Location",
        compute="_compute_tracker_snapshot",
    )

    driver_assignment_id = fields.Many2one(
        "fleetone.driver.assignment",
        string="Unit / Driver Period",
        readonly=True,
        copy=False,
        ondelete="set null",
    )


    @api.depends("planned_start", "planned_end", "operational_rate")
    def _compute_estimate(self):
        for line in self:
            hours = 0.0
            if line.planned_start and line.planned_end:
                hours = max((line.planned_end - line.planned_start).total_seconds() / 3600.0, 0.0)
            line.estimated_hours = hours
            line.estimated_amount = hours * line.operational_rate

    @api.depends("vehicle_id")
    def _compute_tracker_snapshot(self):
        Tracker = self.env["fleetone.tracker.unit"]
        for line in self:
            if not line.vehicle_id:
                line.tracker_unit_id = False
                line.tracker_current_location = False
                continue
            tracker = Tracker.search([("vehicle_id", "=", line.vehicle_id.id)], limit=1)
            line.tracker_unit_id = tracker
            line.tracker_current_location = (
                tracker.current_location_name
                or tracker.current_location_id.display_name
                if tracker
                else False
            )

    @api.onchange("assignment_id")
    def _onchange_assignment_defaults(self):
        for line in self:
            assignment = line.assignment_id
            if not assignment:
                continue
            line.planned_start = line.planned_start or assignment.planned_start
            line.planned_end = line.planned_end or assignment.planned_end
            line.department_id = line.department_id or assignment.department_id
            line.location_id = line.location_id or assignment.location_id

    @api.onchange("driver_id")
    def _onchange_driver_rate(self):
        for line in self:
            if line.driver_id and not line.operational_rate:
                line.operational_rate = line.driver_id.ro_billing_rate

    @api.constrains("planned_start", "planned_end")
    def _check_dates(self):
        for line in self:
            if line.planned_start and line.planned_end and line.planned_end <= line.planned_start:
                raise ValidationError(_("Line Planned End must be later than Line Planned Start."))

    @api.constrains("operational_rate")
    def _check_rate(self):
        for line in self:
            if line.operational_rate < 0:
                raise ValidationError(_("Operational Rate cannot be negative."))

    @api.model_create_multi
    def create(self, vals_list):
        require_assignment_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            assignment = self.env["fleetone.assignment"].browse(vals.get("assignment_id"))
            if not assignment:
                raise ValidationError(_("Assignment is required."))
            if assignment.state in ("done", "cancelled"):
                raise UserError(_("Lines cannot be added to a terminal Assignment."))
            if vals.get("state", "planned") != "planned":
                raise AccessError(_("Assignment Lines must be created in Planned status."))
            vals.setdefault("planned_start", assignment.planned_start)
            vals.setdefault("planned_end", assignment.planned_end)
            vals.setdefault("department_id", assignment.department_id.id if assignment.department_id else False)
            vals.setdefault("location_id", assignment.location_id.id if assignment.location_id else False)
            prepared.append(vals)

        records = super().create(prepared)
        for line in records:
            line._validate_company_scope()
            line.assignment_id._create_history(
                "line_added",
                _("Unit / Driver line added."),
                line=line,
                to_vehicle=line.vehicle_id,
                to_driver=line.driver_id,
            )
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_assignment_operation(self.env)
        if not internal:
            require_assignment_user(self.env)
            if {"state", "effective_start", "effective_end", "completion_reason", "driver_assignment_id"}.intersection(vals):
                raise AccessError(_("Line lifecycle/evidence fields can only be changed through Assignment workflow actions."))
            identity = {"assignment_id", "vehicle_id", "driver_id", "company_id"}
            if identity.intersection(vals) and any(line.state != "planned" for line in self):
                raise AccessError(_("Active or terminal Assignment Line identity cannot be changed directly."))
            if any(line.assignment_id.state in ("done", "cancelled") for line in self):
                raise AccessError(_("Lines on terminal Assignments are locked."))

        result = super().write(vals)
        self._validate_company_scope()
        return result

    def unlink(self):
        require_assignment_user(self.env)
        for line in self:
            if line.state != "planned" or line.assignment_id.state not in ("draft", "approved"):
                raise UserError(_("Only Planned lines on Draft/Approved Assignments may be removed."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _validate_company_scope(self):
        for line in self:
            assignment = line.assignment_id
            if line.vehicle_id and line.vehicle_id.company_id != assignment.company_id:
                raise ValidationError(_("Unit and Assignment must belong to the same company."))
            if line.driver_id and line.driver_id.company_id != assignment.company_id:
                raise ValidationError(_("Driver and Assignment must belong to the same company."))
            for related, label in (
                (line.department_id, _("Department")),
                (line.location_id, _("Location")),
            ):
                if related and related.company_id and related.company_id != assignment.company_id:
                    raise ValidationError(
                        _("%(label)s must be shared or belong to the Assignment company.", label=label)
                    )
        return True

    def _overlap_domain(self, field_name, record_id):
        self.ensure_one()
        start = self.planned_start or self.assignment_id.planned_start
        end = self.planned_end or self.assignment_id.planned_end
        domain = [
            ("id", "!=", self.id or 0),
            (field_name, "=", record_id),
            ("state", "in", ("planned", "active")),
            "|",
            ("assignment_id", "=", self.assignment_id.id),
            ("assignment_id.state", "in", ("approved", "active", "on_hold")),
        ]
        if end:
            domain.append(("planned_start", "<", end))
        if start:
            domain.extend(["|", ("planned_end", "=", False), ("planned_end", ">", start)])
        return domain

    def _validate_operational_readiness(self):
        for line in self:
            assignment = line.assignment_id
            policy = assignment.policy_id
            line._validate_company_scope()

            if not line.vehicle_id or not line.vehicle_id.fleetone_unit_id:
                raise ValidationError(_("Every Assignment Line requires a FleetOne-managed Unit."))
            if not line.driver_id:
                raise ValidationError(_("Every Assignment Line requires a Driver."))

            if policy.require_vehicle_in_service:
                lifecycle = line.vehicle_id.fleetone_vehicle_lifecycle_state
                if lifecycle != "active":
                    raise ValidationError(
                        _(
                            "Unit %(unit)s is not In Service and cannot be activated under this policy.",
                            unit=line.vehicle_id.display_name,
                        )
                    )

            if policy.require_operational_driver and not line.driver_id.operational_eligible:
                raise ValidationError(
                    _("Driver %s is not operationally eligible.") % line.driver_id.display_name
                )

            if policy.require_license_compliance and not line.driver_id.license_cert_operationally_compliant:
                raise ValidationError(
                    _(
                        "Driver %(driver)s is not operationally compliant for License / Certification.",
                        driver=line.driver_id.display_name,
                    )
                )

            if (
                policy.require_driver_department_match
                and assignment.department_id
                and line.driver_id.department_id != assignment.department_id
            ):
                raise ValidationError(
                    _("Driver Department must match the Assignment Department under the selected policy.")
                )

            if (
                policy.require_driver_location_match
                and assignment.location_id
                and line.driver_id.home_location_id != assignment.location_id
            ):
                raise ValidationError(
                    _("Driver Home Location must match the Assignment Location under the selected policy.")
                )

            if policy.prevent_vehicle_overlap:
                conflict = self.search(self._overlap_domain("vehicle_id", line.vehicle_id.id), limit=1)
                if conflict:
                    raise ValidationError(
                        _(
                            "Unit %(unit)s overlaps Assignment %(assignment)s.",
                            unit=line.vehicle_id.display_name,
                            assignment=conflict.assignment_id.display_name,
                        )
                    )

            if policy.prevent_driver_overlap:
                conflict = self.search(self._overlap_domain("driver_id", line.driver_id.id), limit=1)
                if conflict:
                    raise ValidationError(
                        _(
                            "Driver %(driver)s overlaps Assignment %(assignment)s.",
                            driver=line.driver_id.display_name,
                            assignment=conflict.assignment_id.display_name,
                        )
                    )

            # Driver #7 already owns the current-driver bridge and may have
            # opened a compatibility Unit–Driver period before this full
            # Assignment engine existed. Reuse the same Unit+Driver period,
            # but fail closed if either resource is currently paired elsewhere.
            Period = self.env["fleetone.driver.assignment"].sudo()
            open_vehicle_period = Period.search(
                [("vehicle_id", "=", line.vehicle_id.id), ("stop_datetime", "=", False)],
                order="start_datetime desc, id desc",
                limit=1,
            )
            if open_vehicle_period and open_vehicle_period.driver_id != line.driver_id:
                raise ValidationError(
                    _(
                        "Unit %(unit)s already has an open Driver period with %(driver)s. Close or reassign that period first.",
                        unit=line.vehicle_id.display_name,
                        driver=open_vehicle_period.driver_id.display_name,
                    )
                )

            open_driver_period = Period.search(
                [("driver_id", "=", line.driver_id.id), ("stop_datetime", "=", False)],
                order="start_datetime desc, id desc",
                limit=1,
            )
            if open_driver_period and open_driver_period.vehicle_id != line.vehicle_id:
                raise ValidationError(
                    _(
                        "Driver %(driver)s already has an open Unit period on %(unit)s. Close or reassign that period first.",
                        driver=line.driver_id.display_name,
                        unit=open_driver_period.vehicle_id.display_name,
                    )
                )
        return True

    def _attach_or_create_driver_period(self, start_at):
        self.ensure_one()
        if not self.vehicle_id or not self.driver_id:
            return False

        Period = self.env["fleetone.driver.assignment"].sudo()
        period = Period.search(
            [
                ("vehicle_id", "=", self.vehicle_id.id),
                ("driver_id", "=", self.driver_id.id),
                ("stop_datetime", "=", False),
            ],
            order="start_datetime desc, id desc",
            limit=1,
        )
        values = {
            "assignment_id": self.assignment_id.id,
            "assignment_line_id": self.id,
            "source": "assignment",
        }
        if period:
            period.with_context(**internal_context()).write(values)
        else:
            period = Period.with_context(**internal_context()).create(
                {
                    "driver_id": self.driver_id.id,
                    "vehicle_id": self.vehicle_id.id,
                    "employee_id": self.driver_id.employee_id.id if self.driver_id.employee_id else False,
                    "company_id": self.company_id.id,
                    "assignment_id": self.assignment_id.id,
                    "assignment_line_id": self.id,
                    "start_datetime": start_at,
                    "start_location_id": self.location_id.id if self.location_id else False,
                    "source": "assignment",
                }
            )
        self._internal_write({"driver_assignment_id": period.id})
        return period

    def _activate(self, start_at):
        for line in self:
            if line.state != "planned":
                continue
            line._validate_operational_readiness()
            line.assignment_id._sync_unit_current_driver(line)
            period = line._attach_or_create_driver_period(start_at)
            line._internal_write(
                {
                    "state": "active",
                    "effective_start": start_at,
                    "driver_assignment_id": period.id if period else False,
                }
            )
            line.assignment_id._create_history(
                "line_started",
                _("Unit / Driver line activated."),
                line=line,
                to_vehicle=line.vehicle_id,
                to_driver=line.driver_id,
            )
        return True

    def _complete(self, end_at, reason, clear_current_driver=True):
        for line in self:
            if line.state == "planned":
                line._internal_write(
                    {
                        "state": "cancelled",
                        "effective_end": end_at,
                        "completion_reason": reason,
                    }
                )
                line.assignment_id._create_history(
                    "line_cancelled",
                    _("Planned Unit / Driver line closed without activation."),
                    line=line,
                    from_vehicle=line.vehicle_id,
                    from_driver=line.driver_id,
                    reason=reason,
                )
                continue

            if line.state != "active":
                continue

            if line.driver_assignment_id:
                line.driver_assignment_id.sudo().with_context(**internal_context())._internal_close(
                    end_at,
                    reason,
                    stop_location=line.location_id,
                )
            if clear_current_driver:
                line.assignment_id._clear_unit_current_driver(line)

            line._internal_write(
                {
                    "state": "done",
                    "effective_end": end_at,
                    "completion_reason": reason,
                }
            )
            line.assignment_id._create_history(
                "line_completed",
                _("Unit / Driver line completed."),
                line=line,
                from_vehicle=line.vehicle_id,
                from_driver=line.driver_id,
                reason=reason,
            )
        return True

    def _cancel(self, end_at, reason, clear_current_driver=True):
        for line in self:
            if line.state == "active" and line.driver_assignment_id:
                line.driver_assignment_id.sudo().with_context(**internal_context())._internal_close(
                    end_at,
                    reason,
                    stop_location=line.location_id,
                    cancelled=True,
                )
            if line.state == "active" and clear_current_driver:
                line.assignment_id._clear_unit_current_driver(line)
            if line.state in ("planned", "active"):
                line._internal_write(
                    {
                        "state": "cancelled",
                        "effective_end": end_at,
                        "completion_reason": reason,
                    }
                )
                line.assignment_id._create_history(
                    "line_cancelled",
                    _("Unit / Driver line cancelled."),
                    line=line,
                    from_vehicle=line.vehicle_id,
                    from_driver=line.driver_id,
                    reason=reason,
                )
        return True

    def action_open_vehicle(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Unit"),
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
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_tracker(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        if not self.tracker_unit_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Unit"),
            "res_model": "fleetone.tracker.unit",
            "res_id": self.tracker_unit_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_driver_period(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        if not self.driver_assignment_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit / Driver Period"),
            "res_model": "fleetone.driver.assignment",
            "res_id": self.driver_assignment_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_reassign(self):
        self.ensure_one()
        if self.state != "active":
            raise UserError(_("Only an Active Assignment Line can be reassigned."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Reassign Unit / Driver"),
            "res_model": "fleetone.assignment.reassign.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_assignment_id": self.assignment_id.id,
                "default_line_id": self.id,
                "default_effective_datetime": fields.Datetime.now(),
            },
        }

