
# -*- coding: utf-8 -*-
"""FleetOne Assignment header and controlled lifecycle."""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    _ASSIGNMENT_INTERNAL_TOKEN,
    _INTERNAL_CONTEXT_KEY,
    internal_context,
    is_internal_assignment_operation,
    require_assignment_manager,
    require_assignment_user,
    require_assignment_viewer,
)


class FleetOneAssignment(models.Model):
    _name = "fleetone.assignment"
    _description = "FleetOne Assignment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "planned_start desc, id desc"
    _rec_name = "name"

    # -------------------------------------------------------------------------
    # Identity and ownership
    # -------------------------------------------------------------------------
    name = fields.Char(
        string="Assignment No.",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    title = fields.Char(
        string="Assignment Title",
        required=True,
        tracking=True,
        index=True,
        help="Short operational purpose, project, route, customer, or duty label.",
    )
    external_reference = fields.Char(
        string="External Reference",
        tracking=True,
        index=True,
        help="Optional dispatch, customer, contract, work-ticket, or other external reference.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    active = fields.Boolean(default=True, tracking=True)

    _uniq_assignment_name_company = models.Constraint(
        "UNIQUE(name, company_id)",
        "Assignment Number must be unique per company.",
    )

    # -------------------------------------------------------------------------
    # Classification / organization
    # -------------------------------------------------------------------------
    assignment_type_id = fields.Many2one(
        "fleetone.assignment.type",
        string="Assignment Type",
        required=True,
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    policy_id = fields.Many2one(
        "fleetone.assignment.policy",
        string="Policy",
        required=True,
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    selection_rule_id = fields.Many2one(
        "fleetone.assignment.rule",
        string="Selection Rule",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
        help="Optional deterministic rule used by dispatchers to preview candidate Drivers.",
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Customer / Operational Partner",
        tracking=True,
        index=True,
        ondelete="restrict",
        help="Optional customer, project partner, consignee, or other operational counterpart.",
    )
    department_id = fields.Many2one(
        "fleetone.department",
        string="Department",
        tracking=True,
        index=True,
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    location_id = fields.Many2one(
        "fleetone.location",
        string="Operational Location",
        tracking=True,
        index=True,
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Assignment Owner",
        required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
        tracking=True,
        domain="[('share', '=', False)]",
    )
    priority = fields.Selection(
        [
            ("0", "Normal"),
            ("1", "Important"),
            ("2", "Urgent"),
            ("3", "Critical"),
        ],
        default="0",
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # Schedule / SLA
    # -------------------------------------------------------------------------
    planned_start = fields.Datetime(
        string="Planned Start",
        required=True,
        default=fields.Datetime.now,
        tracking=True,
        index=True,
    )
    planned_end = fields.Datetime(
        string="Planned End",
        tracking=True,
        index=True,
    )
    actual_start = fields.Datetime(
        string="Actual Start",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    actual_end = fields.Datetime(
        string="Actual End",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    sla_hours = fields.Float(
        string="SLA Hours",
        default=24.0,
        tracking=True,
        help="Operational SLA duration used for monitoring; it does not post accounting or payroll.",
    )
    sla_deadline = fields.Datetime(
        string="SLA Deadline",
        compute="_compute_schedule_metrics",
        store=True,
        index=True,
    )
    planned_duration_hours = fields.Float(
        string="Planned Hours",
        compute="_compute_schedule_metrics",
        store=True,
    )
    actual_duration_hours = fields.Float(
        string="Actual Hours",
        compute="_compute_actual_duration_hours",
    )
    is_overdue = fields.Boolean(
        string="Overdue",
        compute="_compute_live_status",
    )
    remaining_hours = fields.Float(
        string="Remaining SLA Hours",
        compute="_compute_live_status",
    )

    # -------------------------------------------------------------------------
    # Optional operational billing reference
    # -------------------------------------------------------------------------
    billing_enabled = fields.Boolean(
        string="Billing Reference Enabled",
        default=False,
        tracking=True,
        help=(
            "Stores an operational rate reference for analysis only. "
            "It does not create invoices, journal entries, or accounting moves."
        ),
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )
    billing_rate = fields.Monetary(
        string="Operational Rate / Hour",
        currency_field="currency_id",
        tracking=True,
    )
    estimated_amount = fields.Monetary(
        string="Estimated Amount",
        currency_field="currency_id",
        compute="_compute_estimated_amount",
    )

    # -------------------------------------------------------------------------
    # Workflow
    # -------------------------------------------------------------------------
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("approved", "Approved"),
            ("active", "Active"),
            ("on_hold", "On Hold"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        required=True,
        default="draft",
        readonly=True,
        copy=False,
        tracking=True,
        index=True,
    )
    stage_id = fields.Many2one(
        "fleetone.assignment.stage",
        string="Stage",
        readonly=True,
        copy=False,
        index=True,
        help="Display/configuration stage synchronized with the protected Status field.",
    )
    approval_user_id = fields.Many2one("res.users", readonly=True, copy=False)
    approval_datetime = fields.Datetime(readonly=True, copy=False)
    close_user_id = fields.Many2one("res.users", readonly=True, copy=False)
    close_reason = fields.Text(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    # -------------------------------------------------------------------------
    # Operational content / evidence
    # -------------------------------------------------------------------------
    instructions = fields.Text(
        string="Instructions",
        help="Dispatch, customer, route, site, safety, handover, or other operational instructions.",
    )
    notes = fields.Text(string="Internal Notes")
    line_ids = fields.One2many(
        "fleetone.assignment.line",
        "assignment_id",
        string="Unit / Driver Lines",
        copy=True,
    )
    history_ids = fields.One2many(
        "fleetone.assignment.history",
        "assignment_id",
        string="Assignment History",
        readonly=True,
        copy=False,
    )
    driver_assignment_ids = fields.One2many(
        "fleetone.driver.assignment",
        "assignment_id",
        string="Unit / Driver Periods",
        readonly=True,
        copy=False,
    )

    line_count = fields.Integer(compute="_compute_counts")
    unit_count = fields.Integer(compute="_compute_counts")
    driver_count = fields.Integer(compute="_compute_counts")
    history_count = fields.Integer(compute="_compute_counts")
    driver_assignment_count = fields.Integer(compute="_compute_counts")
    active_line_count = fields.Integer(compute="_compute_counts")
    completion_percent = fields.Float(compute="_compute_counts")

    # -------------------------------------------------------------------------
    # Computes / constraints
    # -------------------------------------------------------------------------
    @api.depends("planned_start", "planned_end", "actual_start", "actual_end", "sla_hours")
    def _compute_schedule_metrics(self):
        for record in self:
            start = record.planned_start
            end = record.planned_end
            record.planned_duration_hours = (
                max((end - start).total_seconds() / 3600.0, 0.0)
                if start and end
                else 0.0
            )

            base = record.actual_start or record.planned_start
            record.sla_deadline = (
                base + timedelta(hours=record.sla_hours)
                if base and record.sla_hours > 0
                else False
            )

    @api.depends("actual_start", "actual_end")
    def _compute_actual_duration_hours(self):
        now = fields.Datetime.now()
        for record in self:
            if record.actual_start:
                actual_end = record.actual_end or now
                record.actual_duration_hours = max(
                    (actual_end - record.actual_start).total_seconds() / 3600.0,
                    0.0,
                )
            else:
                record.actual_duration_hours = 0.0


    @api.depends("sla_deadline", "state")
    def _compute_live_status(self):
        now = fields.Datetime.now()
        for record in self:
            if record.state not in ("approved", "active", "on_hold") or not record.sla_deadline:
                record.is_overdue = False
                record.remaining_hours = 0.0
                continue
            seconds = (record.sla_deadline - now).total_seconds()
            record.remaining_hours = seconds / 3600.0
            record.is_overdue = seconds < 0

    @api.depends("billing_enabled", "billing_rate", "planned_duration_hours")
    def _compute_estimated_amount(self):
        for record in self:
            record.estimated_amount = (
                record.billing_rate * record.planned_duration_hours
                if record.billing_enabled
                else 0.0
            )

    @api.depends(
        "line_ids",
        "line_ids.vehicle_id",
        "line_ids.driver_id",
        "line_ids.state",
        "history_ids",
        "driver_assignment_ids",
    )
    def _compute_counts(self):
        for record in self:
            lines = record.line_ids
            record.line_count = len(lines)
            record.unit_count = len(lines.mapped("vehicle_id"))
            record.driver_count = len(lines.mapped("driver_id"))
            record.history_count = len(record.history_ids)
            record.driver_assignment_count = len(record.driver_assignment_ids)
            record.active_line_count = len(lines.filtered(lambda line: line.state == "active"))
            terminal = len(lines.filtered(lambda line: line.state in ("done", "cancelled")))
            record.completion_percent = (terminal * 100.0 / len(lines)) if lines else 0.0

    @api.constrains("planned_start", "planned_end")
    def _check_planned_dates(self):
        for record in self:
            if record.planned_start and record.planned_end and record.planned_end <= record.planned_start:
                raise ValidationError(_("Planned End must be later than Planned Start."))

    @api.constrains("actual_start", "actual_end")
    def _check_actual_dates(self):
        for record in self:
            if record.actual_start and record.actual_end and record.actual_end < record.actual_start:
                raise ValidationError(_("Actual End cannot be earlier than Actual Start."))

    @api.constrains("sla_hours", "billing_rate")
    def _check_nonnegative_values(self):
        for record in self:
            if record.sla_hours < 0:
                raise ValidationError(_("SLA Hours cannot be negative."))
            if record.billing_rate < 0:
                raise ValidationError(_("Operational Rate cannot be negative."))

    @api.constrains(
        "company_id",
        "assignment_type_id",
        "policy_id",
        "selection_rule_id",
        "department_id",
        "location_id",
        "partner_id",
    )
    def _check_company_scope(self):
        for record in self:
            for field_name, label in (
                ("assignment_type_id", _("Assignment Type")),
                ("policy_id", _("Assignment Policy")),
                ("selection_rule_id", _("Selection Rule")),
                ("department_id", _("Department")),
                ("location_id", _("Location")),
            ):
                related = record[field_name]
                if related and "company_id" in related._fields and related.company_id and related.company_id != record.company_id:
                    raise ValidationError(
                        _("%(label)s must be shared or belong to the Assignment company.", label=label)
                    )
            if record.partner_id.company_id and record.partner_id.company_id != record.company_id:
                raise ValidationError(
                    _("Customer / Operational Partner must be shared or belong to the Assignment company.")
                )

    # -------------------------------------------------------------------------
    # CRUD protection
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        require_assignment_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Assignments must be created in Draft."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.assignment") or "New"

            if vals.get("assignment_type_id") and "sla_hours" not in vals:
                assignment_type = self.env["fleetone.assignment.type"].browse(vals["assignment_type_id"])
                vals["sla_hours"] = assignment_type.default_sla_hours

            if not vals.get("stage_id"):
                stage = self._find_stage("draft", vals.get("company_id") or self.env.company.id)
                if stage:
                    vals["stage_id"] = stage.id
            prepared.append(vals)

        records = super().create(prepared)
        records._check_company_scope()
        for record in records:
            record._create_history(
                "created",
                _("Assignment created."),
            )
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_assignment_operation(self.env)

        if not internal:
            require_assignment_user(self.env)
            protected = {
                "state",
                "stage_id",
                "actual_start",
                "actual_end",
                "approval_user_id",
                "approval_datetime",
                "close_user_id",
                "close_reason",
                "cancel_reason",
            }
            if protected.intersection(vals):
                raise AccessError(_("Assignment lifecycle/evidence fields can only be changed through workflow actions."))

            locked_identity = {
                "name",
                "company_id",
                "assignment_type_id",
                "policy_id",
                "planned_start",
            }
            if locked_identity.intersection(vals) and any(
                record.state not in ("draft", "approved") for record in self
            ):
                raise AccessError(_("Assignment identity and policy are locked after activation."))

            if any(record.state in ("done", "cancelled") for record in self):
                allowed = {"notes", "active"}
                if set(vals) - allowed:
                    raise AccessError(_("Done or Cancelled Assignments are operationally locked."))

        result = super().write(vals)
        self._check_company_scope()
        if not internal and vals:
            for record in self:
                record._create_history(
                    "updated",
                    _("Assignment details updated: %s") % ", ".join(sorted(vals)),
                )
        return result

    def unlink(self):
        require_assignment_manager(self.env)
        for record in self:
            if record.state != "draft":
                raise UserError(_("Only Draft Assignments may be deleted."))
            lifecycle_history = record.history_ids.filtered(
                lambda event: event.event_type not in ("created", "updated")
            )
            if lifecycle_history or record.driver_assignment_ids:
                raise UserError(_("Assignments with operational lifecycle evidence cannot be deleted."))
        return super().unlink()

    # -------------------------------------------------------------------------
    # Internal helpers
    # -------------------------------------------------------------------------
    @api.model
    def _find_stage(self, state_key, company_id):
        domain = [
            ("state_key", "=", state_key),
            ("active", "=", True),
            "|",
            ("company_id", "=", company_id),
            ("company_id", "=", False),
        ]
        return self.env["fleetone.assignment.stage"].search(
            domain,
            order="company_id desc, sequence, id",
            limit=1,
        )

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _set_state(self, new_state, extra_vals=None):
        values = dict(extra_vals or {})
        values["state"] = new_state
        stage = self._find_stage(new_state, self.company_id.id)
        if stage:
            values["stage_id"] = stage.id
        self._internal_write(values)
        return True

    def _create_history(
        self,
        event_type,
        message,
        *,
        line=None,
        from_vehicle=None,
        to_vehicle=None,
        from_driver=None,
        to_driver=None,
        reason=None,
    ):
        self.ensure_one()
        values = {
            "assignment_id": self.id,
            "line_id": line.id if line else False,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "company_id": self.company_id.id,
            "message": message,
            "reason": reason,
            "from_vehicle_id": from_vehicle.id if from_vehicle else False,
            "to_vehicle_id": to_vehicle.id if to_vehicle else False,
            "from_driver_id": from_driver.id if from_driver else False,
            "to_driver_id": to_driver.id if to_driver else False,
        }
        return self.env["fleetone.assignment.history"].sudo().with_context(
            **internal_context()
        ).create(values)

    def _validate_header_policy(self):
        """Fail closed on policy/header prerequisites before approval or start."""
        for record in self:
            policy = record.policy_id
            assignment_type = record.assignment_type_id

            if policy.require_department and not record.department_id:
                raise ValidationError(_("Assignment Policy requires a Department."))
            if policy.require_location and not record.location_id:
                raise ValidationError(_("Assignment Policy requires an Operational Location."))
            if not policy.allow_unplanned_end and not record.planned_end:
                raise ValidationError(_("Assignment Policy requires a Planned End."))
            if not policy.allow_future_start and record.planned_start and record.planned_start > fields.Datetime.now():
                raise ValidationError(_("Assignment Policy does not allow a future Planned Start."))

            if (
                policy.max_assignment_hours
                and record.planned_duration_hours
                and record.planned_duration_hours > policy.max_assignment_hours
            ):
                raise ValidationError(
                    _(
                        "Planned duration (%(hours).2f h) exceeds policy maximum (%(max).2f h).",
                        hours=record.planned_duration_hours,
                        max=policy.max_assignment_hours,
                    )
                )

            if not record.line_ids:
                raise ValidationError(_("Add at least one Unit / Driver line before approval."))

            if assignment_type.require_vehicle and any(not line.vehicle_id for line in record.line_ids):
                raise ValidationError(_("Assignment Type requires a Unit on every line."))
            if assignment_type.require_driver and any(not line.driver_id for line in record.line_ids):
                raise ValidationError(_("Assignment Type requires a Driver on every line."))
            if not assignment_type.allow_multiple_units and len(record.line_ids.mapped("vehicle_id")) > 1:
                raise ValidationError(_("This Assignment Type allows only one Unit."))

            record.line_ids._validate_operational_readiness()
        return True

    def _sync_unit_current_driver(self, line):
        """Synchronize only the canonical current-driver bridge.

        Driver addon #7 protects the inverse with Driver Manager authorization.
        Assignment needs a controlled cross-domain bridge, so this method uses a
        narrowly bounded superuser write *after* validating company, Unit and
        Driver. No arbitrary model/field can be passed into this helper.
        """
        self.ensure_one()
        line.ensure_one()
        vehicle = line.vehicle_id
        driver = line.driver_id
        if not vehicle or not driver:
            return False

        if vehicle.company_id != self.company_id or driver.company_id != self.company_id:
            raise ValidationError(_("Unit, Driver and Assignment must belong to the same company."))
        if not driver.operational_eligible:
            raise ValidationError(_("The selected Driver is not operationally eligible."))

        # The driver addon's inverse validates the FleetOne Driver and updates
        # Odoo Fleet's canonical `driver_id` Contact. The elevated scope is one
        # known record and one known bridge field.
        vehicle.sudo().write({"fleetone_driver_id": driver.id})
        return True

    def _clear_unit_current_driver(self, line):
        self.ensure_one()
        line.ensure_one()
        vehicle = line.vehicle_id
        driver = line.driver_id
        if not vehicle or not driver:
            return False

        if vehicle.fleetone_driver_id == driver:
            vehicle.sudo().write({"fleetone_driver_id": False})
        return True

    def _open_wizard(self, res_model, title, defaults=None):
        self.ensure_one()
        context = {"default_assignment_id": self.id}
        context.update(defaults or {})
        return {
            "type": "ir.actions.act_window",
            "name": title,
            "res_model": res_model,
            "view_mode": "form",
            "target": "new",
            "context": context,
        }

    # -------------------------------------------------------------------------
    # Workflow actions
    # -------------------------------------------------------------------------
    def action_approve(self):
        require_assignment_manager(self.env)
        for record in self:
            if record.state != "draft":
                raise UserError(_("Only Draft Assignments can be approved."))
            record._validate_header_policy()
            record._set_state(
                "approved",
                {
                    "approval_user_id": self.env.user.id,
                    "approval_datetime": fields.Datetime.now(),
                },
            )
            record._create_history("approved", _("Assignment approved."))
        return True

    def action_back_to_draft(self):
        require_assignment_manager(self.env)
        for record in self:
            if record.state != "approved":
                raise UserError(_("Only Approved Assignments can return to Draft."))
            if record.driver_assignment_ids:
                raise UserError(_("An Assignment with Unit–Driver period evidence cannot return to Draft."))
            record._set_state(
                "draft",
                {
                    "approval_user_id": False,
                    "approval_datetime": False,
                },
            )
            record._create_history("reopened", _("Assignment returned to Draft."))
        return True

    def action_start(self):
        require_assignment_user(self.env)
        for record in self:
            if record.state != "approved":
                raise UserError(_("Only Approved Assignments can be started."))
            record._validate_header_policy()
            start_at = fields.Datetime.now()

            for line in record.line_ids.filtered(lambda item: item.state == "planned"):
                line._activate(start_at)

            record._set_state("active", {"actual_start": start_at})
            record._create_history("started", _("Assignment started."))
        return True

    def action_hold(self):
        require_assignment_user(self.env)
        for record in self:
            if record.state != "active":
                raise UserError(_("Only Active Assignments can be placed On Hold."))
            record._set_state("on_hold")
            record._create_history("held", _("Assignment placed On Hold."))
        return True

    def action_resume(self):
        require_assignment_user(self.env)
        for record in self:
            if record.state != "on_hold":
                raise UserError(_("Only On Hold Assignments can be resumed."))
            record._validate_header_policy()
            record._set_state("active")
            record._create_history("resumed", _("Assignment resumed."))
        return True

    def action_open_quick_assign_wizard(self):
        self.ensure_one()
        require_assignment_user(self.env)
        if self.state not in ("draft", "approved", "active", "on_hold"):
            raise UserError(_("New Unit / Driver lines cannot be added to a terminal Assignment."))
        return self._open_wizard(
            "fleetone.assignment.quick.assign.wizard",
            _("Quick Assign Unit / Driver"),
            {
                "default_effective_start": fields.Datetime.now()
                if self.state in ("active", "on_hold")
                else self.planned_start,
                "default_effective_end": self.planned_end,
            },
        )

    def action_open_reassign_wizard(self):
        self.ensure_one()
        require_assignment_manager(self.env)
        if self.state not in ("active", "on_hold"):
            raise UserError(_("Reassignment is only available while the Assignment is Active or On Hold."))
        active_lines = self.line_ids.filtered(lambda line: line.state == "active")
        return self._open_wizard(
            "fleetone.assignment.reassign.wizard",
            _("Reassign Unit / Driver"),
            {
                "default_line_id": active_lines[:1].id if active_lines else False,
                "default_effective_datetime": fields.Datetime.now(),
            },
        )

    def action_open_close_wizard(self):
        self.ensure_one()
        require_assignment_manager(self.env)
        if self.state not in ("active", "on_hold", "approved"):
            raise UserError(_("Only Approved, Active, or On Hold Assignments can be closed."))
        return self._open_wizard(
            "fleetone.assignment.close.wizard",
            _("Close / Cancel Assignment"),
            {"default_close_datetime": fields.Datetime.now()},
        )

    def _close_assignment(self, close_datetime, reason, clear_current_driver=True):
        self.ensure_one()
        require_assignment_manager(self.env)
        if self.state not in ("active", "on_hold", "approved"):
            raise UserError(_("This Assignment cannot be completed from its current state."))
        if not reason or not reason.strip():
            raise ValidationError(_("A closing / handover reason is required."))

        for line in self.line_ids.filtered(lambda item: item.state in ("planned", "active")):
            line._complete(close_datetime, reason, clear_current_driver=clear_current_driver)

        self._set_state(
            "done",
            {
                "actual_end": close_datetime,
                "close_user_id": self.env.user.id,
                "close_reason": reason.strip(),
            },
        )
        self._create_history("closed", _("Assignment completed / handed over."), reason=reason.strip())
        return True

    def _cancel_assignment(self, close_datetime, reason, clear_current_driver=True):
        self.ensure_one()
        require_assignment_manager(self.env)
        if self.state in ("done", "cancelled"):
            raise UserError(_("A terminal Assignment cannot be cancelled again."))
        if not reason or not reason.strip():
            raise ValidationError(_("A cancellation reason is required."))

        for line in self.line_ids.filtered(lambda item: item.state in ("planned", "active")):
            line._cancel(close_datetime, reason, clear_current_driver=clear_current_driver)

        self._set_state(
            "cancelled",
            {
                "actual_end": close_datetime if self.actual_start else False,
                "close_user_id": self.env.user.id,
                "cancel_reason": reason.strip(),
            },
        )
        self._create_history("cancelled", _("Assignment cancelled."), reason=reason.strip())
        return True

    # -------------------------------------------------------------------------
    # Smart/body navigation
    # -------------------------------------------------------------------------
    def action_view_lines(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment Lines"),
            "res_model": "fleetone.assignment.line",
            "view_mode": "list,form,pivot,graph",
            "domain": [("assignment_id", "=", self.id)],
            "context": {"default_assignment_id": self.id},
        }

    def action_view_units(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assigned Units"),
            "res_model": "fleet.vehicle",
            "view_mode": "kanban,list,form",
            "domain": [("id", "in", self.line_ids.mapped("vehicle_id").ids)],
        }

    def action_view_drivers(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assigned Drivers"),
            "res_model": "fleetone.driver",
            "view_mode": "list,form",
            "domain": [("id", "in", self.line_ids.mapped("driver_id").ids)],
        }

    def action_view_history(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment History"),
            "res_model": "fleetone.assignment.history",
            "view_mode": "list,form",
            "domain": [("assignment_id", "=", self.id)],
        }

    def action_view_driver_periods(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit / Driver Periods"),
            "res_model": "fleetone.driver.assignment",
            "view_mode": "list,form",
            "domain": [("assignment_id", "=", self.id)],
        }

    def action_preview_candidate_drivers(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        if not self.selection_rule_id:
            raise UserError(_("Select a Selection Rule first."))
        domain = self.selection_rule_id._driver_domain_for_assignment(self)
        return {
            "type": "ir.actions.act_window",
            "name": _("Candidate Drivers"),
            "res_model": "fleetone.driver",
            "view_mode": "list,form",
            "domain": domain,
        }

    def action_print_assignment(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        report_xmlid = (
            "fleetone_assignment.action_report_assignment_handover"
            if self.state in ("done", "cancelled")
            else "fleetone_assignment.action_report_assignment_order"
        )
        return self.env.ref(report_xmlid).report_action(self)

    def action_open_partner(self):
        self.ensure_one()
        require_assignment_viewer(self.env)
        if not self.partner_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Operational Partner"),
            "res_model": "res.partner",
            "res_id": self.partner_id.id,
            "view_mode": "form",
            "target": "current",
        }

    # -------------------------------------------------------------------------
    # Scheduler
    # -------------------------------------------------------------------------
    @api.model
    def _cron_review_assignment_sla(self):
        """Create one lightweight overdue review activity per owner/assignment."""
        overdue = self.search(
            [
                ("state", "in", ("approved", "active", "on_hold")),
                ("sla_deadline", "!=", False),
                ("sla_deadline", "<", fields.Datetime.now()),
            ]
        )
        activity_type = self.env.ref(
            "fleetone_assignment.mail_activity_type_assignment_review",
            raise_if_not_found=False,
        )
        if not activity_type:
            return True

        Activity = self.env["mail.activity"]
        model_id = self.env["ir.model"]._get_id(self._name)
        for assignment in overdue:
            existing = Activity.search_count(
                [
                    ("res_model_id", "=", model_id),
                    ("res_id", "=", assignment.id),
                    ("activity_type_id", "=", activity_type.id),
                    ("user_id", "=", assignment.responsible_user_id.id),
                ]
            )
            if existing:
                continue
            assignment.activity_schedule(
                activity_type_id=activity_type.id,
                user_id=assignment.responsible_user_id.id,
                summary=_("Assignment SLA review"),
                note=_("This Assignment is past its SLA deadline and requires review."),
            )
        return True

