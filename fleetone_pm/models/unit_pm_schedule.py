# -*- coding: utf-8 -*-
"""FleetWise-style Unit PM Schedule owned by FleetOne PM (#20)."""

import math
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.tools.float_utils import float_compare
from odoo.exceptions import AccessError, UserError, ValidationError

from .service_policy_math import next_calendar_date
from .common import _PM_INTERNAL_TOKEN, _PM_OWNER_TOKEN, require_pm_manager, require_pm_user, require_pm_viewer


class FleetOneVehiclePMSchedule(models.Model):
    _name = "fleetone.vehicle.pm.schedule"
    _description = "FleetOne Unit PM Schedule"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "vehicle_id, service_level, repair_code, id"
    _rec_name = "name"

    _vehicle_repair_code_unique = models.Constraint(
        "UNIQUE (vehicle_id, repair_code)",
        "A Unit may have only one PM Schedule for the same Repair Code.",
    )

    # ------------------------------------------------------------------
    # Identity and lifecycle
    # ------------------------------------------------------------------
    active = fields.Boolean(default=True, tracking=True, index=True)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    name = fields.Char(compute="_compute_name", store=True, index=True)
    # Odoo 19 view safety: selector domains avoid group-hidden company fields.
    # check_company, _check_scope(), and record rules remain the company boundary.
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit / Vehicle",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
        domain="[('fleetone_unit_id', '!=', False)]",
    )
    pm_group_id = fields.Many2one(
        "fleetone.pm.group",
        string="PM Group",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('active', '=', True)]",
    )
    group_line_id = fields.Many2one(
        "fleetone.pm.group.line",
        string="Template Line",
        ondelete="set null",
        index=True,
        copy=False,
        readonly=True,
    )
    repair_code_id = fields.Many2one(
        "fleetone.pm.repair.code",
        string="Repair Code",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('active', '=', True)]",
    )
    # Original vehicle-era contract preserved as a stable business-code snapshot.
    repair_code = fields.Char(required=True, index=True, tracking=True, string='Repair Code Text')
    state = fields.Selection(
        [
            ("active", "Active"),
            ("suspended", "Suspended"),
            ("completed", "Completed"),
            ("cancelled", "Cancelled"),
        ],
        default="active",
        required=True,
        copy=False,
        index=True,
        tracking=True,
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="PM Owner",
        default=lambda self: self.env.user if self.env.user.has_group("fleetone_pm.group_fleetone_pm_viewer") else False,
        domain="[('share', '=', False)]",
        tracking=True,
        help="Optional owner for PM due activities. The selected user must have FleetOne PM Viewer access.",
    )
    notes = fields.Text(string="Notes", tracking=True)

    # ------------------------------------------------------------------
    # FleetWise schedule rule
    # ------------------------------------------------------------------
    frequency = fields.Selection(
        [("each", "EACH — Recurring"), ("at", "AT — One Time")],
        required=True,
        default="each",
        tracking=True,
        index=True,
    )
    schedule_type = fields.Selection(
        [("floating", "FLOATING"), ("regular", "REGULAR")],
        required=True,
        default="floating",
        tracking=True,
    )
    service_level = fields.Integer(default=1, required=True, tracking=True, index=True)
    include_in_service_package = fields.Boolean(default=True, tracking=True)
    interval_days = fields.Integer(string="Service Days", default=0, tracking=True)
    interval_miles = fields.Float(string="Service Miles / Km", digits=(16, 2), default=0.0, tracking=True)
    interval_hours = fields.Float(string="Service Hours", digits=(16, 2), default=0.0, tracking=True)
    interval_fuel = fields.Float(string="Service Fuel", digits=(16, 2), default=0.0, tracking=True)
    interval_other = fields.Float(string="Service Other Meter", digits=(16, 2), default=0.0, tracking=True)
    fuel_uom_id = fields.Many2one("uom.uom", string="Fuel UoM", ondelete="restrict")
    other_meter_name = fields.Char(string="Other Meter Name")
    other_meter_id = fields.Many2one(
        "fleetone.vehicle.meter",
        string="Other Meter",
        ondelete="restrict",
        domain="[('vehicle_id', '=', vehicle_id), ('meter_type', 'in', ['cycles', 'other']), ('state', '=', 'active'), ('active', '=', True)]",
        tracking=True,
    )
    uom_other = fields.Char(
        string="Other UoM",
        compute="_compute_other_uom",
        help="Compatibility label retained from the original Unit PM schedule contract.",
    )

    # ------------------------------------------------------------------
    # Baseline and actual service evidence
    # ------------------------------------------------------------------
    schedule_start_date = fields.Date(default=fields.Date.context_today, required=True, tracking=True)
    schedule_start_miles = fields.Float(digits=(16, 2), default=0.0, copy=False)
    schedule_start_hours = fields.Float(digits=(16, 2), default=0.0, copy=False)
    schedule_start_fuel = fields.Float(digits=(16, 2), default=0.0, copy=False)
    schedule_start_other = fields.Float(digits=(16, 2), default=0.0, copy=False)
    history_confirmed = fields.Boolean(
        string="Last Service Confirmed",
        default=False,
        copy=False,
        tracking=True,
        help="FleetWise expects the actual last service to be entered after template synchronization.",
    )

    last_service_date = fields.Date(copy=False, tracking=True)
    last_service_miles = fields.Float(digits=(16, 2), default=0.0, copy=False)
    last_service_hours = fields.Float(digits=(16, 2), default=0.0, copy=False)
    last_service_fuel = fields.Float(digits=(16, 2), default=0.0, copy=False)
    last_service_other = fields.Float(digits=(16, 2), default=0.0, copy=False)

    # Last scheduled threshold at which service was completed. REGULAR schedules
    # advance from these values; FLOATING schedules advance from actual service.
    last_due_date = fields.Date(copy=False, readonly=True)
    last_due_miles = fields.Float(digits=(16, 2), default=0.0, copy=False, readonly=True)
    last_due_hours = fields.Float(digits=(16, 2), default=0.0, copy=False, readonly=True)
    last_due_fuel = fields.Float(digits=(16, 2), default=0.0, copy=False, readonly=True)
    last_due_other = fields.Float(digits=(16, 2), default=0.0, copy=False, readonly=True)

    next_due_date = fields.Date(compute="_compute_next_due")
    next_due_miles = fields.Float(digits=(16, 2), compute="_compute_next_due")
    next_due_hours = fields.Float(digits=(16, 2), compute="_compute_next_due")
    next_due_fuel = fields.Float(digits=(16, 2), compute="_compute_next_due")
    next_due_other = fields.Float(digits=(16, 2), compute="_compute_next_due")

    # Live current snapshots from authoritative predecessor engines.
    current_date = fields.Date(compute="_compute_current_snap")
    current_miles = fields.Float(digits=(16, 2), compute="_compute_current_snap")
    current_hours = fields.Float(digits=(16, 2), compute="_compute_current_snap")
    current_fuel = fields.Float(digits=(16, 2), compute="_compute_current_snap")
    current_other = fields.Float(digits=(16, 2), compute="_compute_current_snap")
    due_status = fields.Selection(
        [
            ("inactive", "Inactive"),
            ("not_due", "Not Due"),
            ("due_soon", "Due Soon"),
            ("due", "Due"),
            ("overdue", "Overdue"),
        ],
        compute="_compute_due_status",
        search="_search_due_status",
    )
    data_quality_state = fields.Selection(
        [("ok", "Ready"), ("attention", "Needs Attention")],
        compute="_compute_data_quality",
        search="_search_data_quality_state",
    )
    data_quality_note = fields.Text(compute="_compute_data_quality")

    completion_ids = fields.One2many("fleetone.pm.completion", "schedule_id", string="PM Completion History", readonly=True)
    completion_count = fields.Integer(compute="_compute_completion_count")

    # ------------------------------------------------------------------
    # Internal authorization helpers
    # ------------------------------------------------------------------
    def _is_internal(self):
        return self.env.context.get("_fleetone_pm_internal_token") is _PM_INTERNAL_TOKEN

    def _internal_write(self, values):
        return self.with_context(_fleetone_pm_internal_token=_PM_INTERNAL_TOKEN).write(values)

    @api.model
    def _create_from_template(self, values):
        # This private method is only called by the PM template synchronizer.
        # FleetWise auto-generates Unit PM schedules when a Unit is assigned a
        # PM Group, so the system-owned create must not require the Unit creator
        # to also hold a PM role. Business scope is still validated by create().
        return self.sudo().with_context(_fleetone_pm_internal_token=_PM_INTERNAL_TOKEN).create(values)

    def _template_sync_write(self, values):
        allowed = {
            "pm_group_id", "group_line_id", "frequency", "schedule_type", "service_level",
            "include_in_service_package", "interval_days", "interval_months", "interval_miles", "interval_hours",
            "interval_fuel", "interval_other", "fuel_uom_id", "other_meter_name", "notes",
        }
        allowed.update({'expected_service_quantity', 'service_medium', 'due_soon_hours', 'operating_policy', 'quantity_tolerance_percent', 'service_product_id', 'upcoming_days', 'service_policy_enabled', 'upcoming_hours', 'interval_months', 'service_kind', 'due_soon_days', 'service_uom_id', 'upcoming_distance', 'due_soon_distance'})
        allowed.update({'aux_product_id', 'aux_uom_id', 'aux_expected_quantity'})
        clean = {key: value for key, value in values.items() if key in allowed}
        return self.with_context(_fleetone_pm_internal_token=_PM_INTERNAL_TOKEN).write(clean)

    # ------------------------------------------------------------------
    # Create / write / integrity
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.context.get("_fleetone_pm_internal_token") is _PM_INTERNAL_TOKEN:
            require_pm_user(self.env)
        cleaned = []
        for source in vals_list:
            vals = dict(source)
            vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id")).exists()
            if not vehicle:
                raise ValidationError(_("A valid FleetOne Unit is required."))
            if not vehicle.fleetone_unit_id:
                raise ValidationError(_("PM Schedules require a FleetOne-managed Unit."))
            vals["company_id"] = vehicle.company_id.id
            repair = self.env["fleetone.pm.repair.code"].browse(vals.get("repair_code_id")).exists()
            if repair:
                vals["repair_code"] = repair.code
            vals["repair_code"] = (vals.get("repair_code") or "").strip().upper()
            if not vals["repair_code"]:
                raise ValidationError(_("Repair Code is required."))
            vals["state"] = "active"
            cleaned.append(vals)
        records = super().create(cleaned)
        for record in records:
            record._capture_schedule_start_baseline()
        return records

    def write(self, vals):
        values = dict(vals)
        internal = self._is_internal()
        if not internal:
            require_pm_user(self.env)
            protected_identity = {"vehicle_id", "repair_code", "repair_code_id", "company_id"}
            if protected_identity.intersection(values):
                raise UserError(_("FleetWise Unit ID and Repair Code identity cannot be changed after a Unit PM Schedule is created."))
            if "state" in values or "group_line_id" in values or any(key.startswith("last_due_") for key in values):
                raise AccessError(_("PM lifecycle/evidence fields may only be changed by controlled PM actions."))
        result = super().write(values)
        return result

    def unlink(self):
        require_pm_manager(self.env)
        for schedule in self:
            if schedule.completion_ids:
                raise UserError(_("PM Schedules with completion history cannot be deleted. Cancel or suspend them instead."))
            if schedule.state not in ("cancelled", "suspended"):
                raise UserError(_("Only Cancelled or Suspended PM Schedules without history may be deleted."))
        return super().unlink()

    @api.constrains("company_id", "vehicle_id", "pm_group_id", "repair_code_id", "group_line_id", "other_meter_id", "responsible_user_id")
    def _check_scope(self):
        for schedule in self:
            if not schedule.vehicle_id.fleetone_unit_id:
                raise ValidationError(_("PM Schedules require a FleetOne-managed Unit."))
            if schedule.vehicle_id.company_id != schedule.company_id:
                raise ValidationError(_("Unit and PM Schedule must belong to the same company."))
            if schedule.pm_group_id and schedule.pm_group_id.company_id and schedule.pm_group_id.company_id != schedule.company_id:
                raise ValidationError(_("PM Group must be shared or belong to the Unit company."))
            if schedule.repair_code_id and schedule.repair_code_id.company_id and schedule.repair_code_id.company_id != schedule.company_id:
                raise ValidationError(_("PM Repair Code must be shared or belong to the Unit company."))
            if schedule.group_line_id and schedule.group_line_id.pm_group_id != schedule.pm_group_id:
                raise ValidationError(_("Template Line must belong to the selected PM Group."))
            if schedule.other_meter_id and schedule.other_meter_id.vehicle_id != schedule.vehicle_id:
                raise ValidationError(_("Other Meter must belong to the same Unit."))
            if schedule.responsible_user_id and not schedule.responsible_user_id.has_group("fleetone_pm.group_fleetone_pm_viewer"):
                raise ValidationError(_("PM Owner must have FleetOne PM Viewer access."))

    @api.constrains("repair_code", "repair_code_id")
    def _check_repair_code_snapshot(self):
        for schedule in self:
            if schedule.repair_code_id and schedule.repair_code != schedule.repair_code_id.code:
                raise ValidationError(_("Repair Code snapshot must match the selected PM Repair Code."))

    @api.constrains(
        "service_level", "interval_days", "interval_months", "interval_miles", "interval_hours", "interval_fuel", "interval_other", "fuel_uom_id"
    )
    def _check_interval_nonzero(self):
        for schedule in self:
            if schedule.service_level <= 0:
                raise ValidationError(_("Service Level must be greater than zero."))
            values = [schedule.interval_months, schedule.interval_days, schedule.interval_miles, schedule.interval_hours, schedule.interval_fuel, schedule.interval_other]
            if any(value < 0 for value in values):
                raise ValidationError(_("PM service intervals cannot be negative."))
            if not any(value > 0 for value in values):
                raise ValidationError(_("At least one PM service interval must be greater than zero."))
            if schedule.interval_fuel > 0 and not schedule.fuel_uom_id:
                raise ValidationError(_("Fuel UoM is required when Fuel interval is used."))

    @api.constrains("frequency", "state", "completion_count")
    def _check_frequency_at(self):
        for schedule in self:
            if schedule.frequency == "at" and schedule.state == "active" and schedule.completion_count:
                raise ValidationError(_("An AT frequency PM cannot remain Active after it has been completed."))

    # ------------------------------------------------------------------
    # Compute helpers — predecessor-owned data stays authoritative
    # ------------------------------------------------------------------
    @api.depends("vehicle_id", "repair_code", "repair_code_id.name")
    def _compute_name(self):
        for schedule in self:
            unit = schedule.vehicle_id.display_name if schedule.vehicle_id else _("No Unit")
            code = schedule.repair_code or (schedule.repair_code_id.code if schedule.repair_code_id else _("No PM Code"))
            schedule.name = "%s — %s" % (unit, code)

    @api.depends("other_meter_id.uom", "other_meter_name")
    def _compute_other_uom(self):
        for schedule in self:
            schedule.uom_other = schedule.other_meter_id.uom if schedule.other_meter_id else (schedule.other_meter_name or False)

    def _find_current_meter(self, meter_type):
        self.ensure_one()
        return self.env["fleetone.vehicle.meter"].search([
            ("vehicle_id", "=", self.vehicle_id.id),
            ("meter_type", "=", meter_type),
            ("state", "=", "active"),
            ("active", "=", True),
        ], order="is_primary desc, sequence, id", limit=1)

    def _unit_distance_to_pm_value(self, value):
        self.ensure_one()
        meter = self._find_current_meter("odometer")
        if meter and meter.uom != self.vehicle_id.odometer_unit:
            return value / 1.609344 if meter.uom == "miles" else value * 1.609344
        return value

    def _get_vehicle_odometer_best_effort(self):
        self.ensure_one()
        meter = self._find_current_meter("odometer")
        return meter.current_effective_value if meter else 0.0

    def _get_vehicle_hourmeter_best_effort(self):
        self.ensure_one()
        meter = self._find_current_meter("hours")
        return meter.current_effective_value if meter else 0.0

    def _get_vehicle_other_best_effort(self):
        self.ensure_one()
        return self.other_meter_id.current_effective_value if self.other_meter_id else 0.0

    def _get_vehicle_fuel_best_effort(self):
        self.ensure_one()
        if not self.fuel_uom_id:
            return 0.0
        tickets = self.env["fleetone.fuel.ticket"].sudo().search([
            ("vehicle_id", "=", self.vehicle_id.id),
            ("state", "=", "posted"),
            ("uom_id", "=", self.fuel_uom_id.id),
        ])
        return sum(tickets.mapped("quantity"))

    @api.depends("vehicle_id", "fuel_uom_id", "other_meter_id", "history_confirmed", "completion_ids.policy_distance_uom")
    def _compute_current_snap(self):
        today = fields.Date.context_today(self)
        for schedule in self:
            schedule.current_date = today
            if not schedule.vehicle_id:
                schedule.current_miles = schedule.current_hours = schedule.current_fuel = schedule.current_other = 0.0
                continue
            schedule.current_miles = schedule._get_vehicle_odometer_best_effort()
            schedule.current_hours = schedule._get_vehicle_hourmeter_best_effort()
            schedule.current_fuel = schedule._get_vehicle_fuel_best_effort()
            schedule.current_other = schedule._get_vehicle_other_best_effort()

    @api.depends(
        "service_policy_enabled", "completion_ids.service_policy_snapshot", "completion_ids.completion_date",
        "completion_ids.policy_interval_months", "completion_ids.policy_interval_days",
        "completion_ids.policy_interval_miles", "completion_ids.policy_interval_hours",
        "completion_ids.policy_interval_fuel", "completion_ids.policy_interval_other",
        "schedule_type", "schedule_start_date", "schedule_start_miles", "schedule_start_hours", "schedule_start_fuel", "schedule_start_other",
        "history_confirmed", "last_service_date", "last_service_miles", "last_service_hours", "last_service_fuel", "last_service_other",
        "last_due_date", "last_due_miles", "last_due_hours", "last_due_fuel", "last_due_other",
        "interval_days", "interval_months", "interval_miles", "interval_hours", "interval_fuel", "interval_other",
    )
    def _compute_next_due(self):
        for schedule in self:
            intervals = schedule._service_interval_values()
            regular = schedule.schedule_type == "regular" and schedule.history_confirmed
            anchor_date = schedule.last_due_date if regular and schedule.last_due_date else (schedule.last_service_date if schedule.history_confirmed and schedule.last_service_date else schedule.schedule_start_date)
            anchor_miles = schedule.last_due_miles if regular and schedule.last_due_miles else (schedule.last_service_miles if schedule.history_confirmed else schedule.schedule_start_miles)
            anchor_hours = schedule.last_due_hours if regular and schedule.last_due_hours else (schedule.last_service_hours if schedule.history_confirmed else schedule.schedule_start_hours)
            anchor_fuel = schedule.last_due_fuel if regular and schedule.last_due_fuel else (schedule.last_service_fuel if schedule.history_confirmed else schedule.schedule_start_fuel)
            anchor_other = schedule.last_due_other if regular and schedule.last_due_other else (schedule.last_service_other if schedule.history_confirmed else schedule.schedule_start_other)

            schedule.next_due_date = next_calendar_date(anchor_date, intervals['months'], intervals['days']) or False
            schedule.next_due_miles = anchor_miles + intervals['miles'] if intervals['miles'] > 0 else 0.0
            schedule.next_due_hours = anchor_hours + intervals['hours'] if intervals['hours'] > 0 else 0.0
            schedule.next_due_fuel = anchor_fuel + intervals['fuel'] if intervals['fuel'] > 0 else 0.0
            schedule.next_due_other = anchor_other + intervals['other'] if intervals['other'] > 0 else 0.0

    def _pm_buffers(self):
        params = self.env["ir.config_parameter"].sudo()
        return {
            "days": int(float(params.get_param("fleetone_base.pm_buffer_days", 5) or 0)),
            "miles": float(params.get_param("fleetone_base.pm_buffer_miles", 500) or 0),
            "hours": float(params.get_param("fleetone_base.pm_buffer_hours", 20) or 0),
            "fuel": float(params.get_param("fleetone_pm.buffer_fuel", 0) or 0),
            "other": float(params.get_param("fleetone_pm.buffer_other", 0) or 0),
        }

    def _is_due_by_date(self, current, target, buffer_days=0):
        if not target:
            return None
        if current > target:
            return "overdue"
        if current == target:
            return "due"
        if buffer_days and current >= target - timedelta(days=buffer_days):
            return "due_soon"
        return "not_due"

    def _is_due_by_meter(self, current, target, buffer_value=0.0):
        if not target:
            return None
        if math.isclose(current, target, rel_tol=0, abs_tol=1e-6):
            return 'due'
        if current > target:
            return "overdue"
        if current == target:
            return "due"
        if buffer_value and current >= target - buffer_value:
            return "due_soon"
        return "not_due"

    @api.depends(
        "service_policy_enabled", "due_soon_distance", "due_soon_hours", "due_soon_days", "state", "active", "next_due_date", "next_due_miles", "next_due_hours", "next_due_fuel", "next_due_other",
        "vehicle_id", "fuel_uom_id", "other_meter_id",
    )
    def _compute_due_status(self):
        rank = {None: 0, "not_due": 1, "due_soon": 2, "due": 3, "overdue": 4}
        for schedule in self:
            buffers = schedule._pm_buffers()
            if not schedule.active or schedule.state != "active":
                schedule.due_status = "inactive"
                continue
            statuses = [
                schedule._is_due_by_date(schedule.current_date, schedule.next_due_date, buffers["days"]),
                schedule._is_due_by_meter(schedule.current_miles, schedule.next_due_miles, buffers["miles"]),
                schedule._is_due_by_meter(schedule.current_hours, schedule.next_due_hours, buffers["hours"]),
                schedule._is_due_by_meter(schedule.current_fuel, schedule.next_due_fuel, buffers["fuel"]),
                schedule._is_due_by_meter(schedule.current_other, schedule.next_due_other, buffers["other"]),
            ]
            usable = [status for status in statuses if status]
            schedule.due_status = max(usable, key=lambda status: rank[status]) if usable else "not_due"

    @api.model
    def _search_due_status(self, operator, value):
        supported = {"=", "!=", "in", "not in"}
        if operator not in supported:
            return NotImplemented
        wanted = set(value if operator in {"in", "not in"} else [value])
        candidates = self.search([])
        matching = candidates.filtered(lambda item: item.due_status in wanted).ids
        if operator in {"!=", "not in"}:
            return [("id", "not in", matching)]
        return [("id", "in", matching)]

    @api.depends("history_confirmed", "interval_miles", "interval_hours", "interval_fuel", "interval_other", "vehicle_id", "fuel_uom_id", "other_meter_id")
    def _compute_data_quality(self):
        for schedule in self:
            notes = []
            if not schedule.history_confirmed:
                notes.append(_("Last actual PM service has not yet been confirmed; schedule-start baseline is being used."))
            if schedule.interval_miles > 0 and not schedule._find_current_meter("odometer"):
                notes.append(_("No active Odometer Meter is available."))
            if schedule.interval_hours > 0 and not schedule._find_current_meter("hours"):
                notes.append(_("No active Hour Meter is available."))
            if schedule.interval_fuel > 0 and not schedule.fuel_uom_id:
                notes.append(_("Fuel UoM is missing."))
            if schedule.interval_other > 0 and not schedule.other_meter_id:
                notes.append(_("Other Meter is not selected."))
            schedule.data_quality_state = "attention" if notes else "ok"
            schedule.data_quality_note = "\n".join(notes) if notes else _("PM schedule has the required baseline and meter references.")

    @api.model
    def _search_data_quality_state(self, operator, value):
        if operator not in {"=", "!=", "in", "not in"}:
            return NotImplemented
        wanted = set(value if operator in {"in", "not in"} else [value])
        candidates = self.search([])
        matching = candidates.filtered(lambda item: item.data_quality_state in wanted).ids
        if operator in {"!=", "not in"}:
            return [("id", "not in", matching)]
        return [("id", "in", matching)]

    def _compute_completion_count(self):
        for schedule in self:
            schedule.completion_count = len(schedule.completion_ids)

    def _capture_schedule_start_baseline(self):
        for schedule in self:
            schedule._compute_current_snap()
            values = {
                "schedule_start_date": schedule.current_date or fields.Date.context_today(schedule),
                "schedule_start_miles": schedule.current_miles,
                "schedule_start_hours": schedule.current_hours,
                "schedule_start_fuel": schedule.current_fuel,
                "schedule_start_other": schedule.current_other,
            }
            schedule._internal_write(values)
        return True

    # ------------------------------------------------------------------
    # FleetWise lifecycle actions
    # ------------------------------------------------------------------
    def action_refresh_due(self):
        require_pm_viewer(self.env)
        self._compute_current_snap()
        self._compute_next_due()
        self._compute_due_status()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("PM Due Status Refreshed"),
                "message": _("Current PM due status was recalculated from authoritative Meter and Fuel evidence."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_open_complete_wizard(self):
        self.ensure_one()
        require_pm_user(self.env)
        if self.state != "active":
            raise UserError(_("Only an Active PM Schedule can be completed."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Complete Preventive Maintenance"),
            "res_model": "fleetone.pm.complete.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_schedule_id": self.id},
        }

    def action_suspend(self):
        require_pm_manager(self.env)
        self.filtered(lambda item: item.state == "active")._internal_write({"state": "suspended"})
        return True

    def action_resume(self):
        require_pm_manager(self.env)
        self.filtered(lambda item: item.state == "suspended")._internal_write({"state": "active"})
        return True

    def action_cancel(self):
        require_pm_manager(self.env)
        self.filtered(lambda item: item.state not in ("completed", "cancelled"))._internal_write({"state": "cancelled"})
        return True

    def action_reset_schedule_start(self):
        require_pm_manager(self.env)
        for schedule in self:
            if schedule.completion_ids:
                raise UserError(_("Schedule-start baseline cannot be reset after PM completion history exists."))
            schedule._capture_schedule_start_baseline()
        return True

    def mark_pm_done(self, service_date=None, miles=None, hours=None, fuel=None, other=None, note=None):
        """Preserved legacy method, now routed through immutable PM Completion evidence."""
        require_pm_user(self.env)
        results = self.env["fleetone.pm.completion"]
        for schedule in self:
            values = schedule._prepare_manual_completion_values(
                service_date=service_date, miles=miles, hours=hours, fuel=fuel, other=other, note=note
            )
            results |= schedule._complete_with_values(values, internal_owner=False)
        return results

    def complete_from_owner(self, values, token):
        """Stable future-owner API for e.g. Repair completion without a later dependency here."""
        self.ensure_one()
        if token is not _PM_OWNER_TOKEN:
            raise AccessError(_("Invalid PM owner capability."))
        return self._complete_with_values(dict(values or {}), internal_owner=True)

    def action_open_history_baseline_wizard(self):
        self.ensure_one()
        require_pm_user(self.env)
        if self.state != "active":
            raise UserError(_("Historical PM baseline can only be established on an Active schedule."))
        if self.history_confirmed or self.completion_ids:
            raise UserError(_("Last-service history is already established for this PM Schedule."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Establish Last Service Baseline"),
            "res_model": "fleetone.pm.history.baseline.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_schedule_id": self.id},
        }

    def _validate_completion_chronology(self, completion_date, actual_values, allow_pre_schedule=False):
        self.ensure_one()
        today = fields.Date.context_today(self)
        if completion_date > today:
            raise ValidationError(_("PM service evidence cannot be dated in the future."))
        if self.history_confirmed and self.last_service_date and completion_date < self.last_service_date:
            raise ValidationError(_("PM service evidence cannot be earlier than the existing Last Service Date."))
        if not allow_pre_schedule and not self.history_confirmed and self.schedule_start_date and completion_date < self.schedule_start_date:
            raise ValidationError(
                _("A normal PM completion cannot predate the schedule start. Use Establish Last Service Baseline for historical service evidence.")
            )
        for label, actual, previous in actual_values:
            if actual < 0:
                raise ValidationError(_("%s reading cannot be negative.") % label)
            if not allow_pre_schedule and actual < previous:
                raise ValidationError(_("%s completion reading cannot be lower than the prior PM baseline.") % label)

    def _initialize_history_with_values(self, values):
        """Establish the historical FleetWise Last Service baseline once.

        This is intentionally different from completing work due under the new
        schedule.  It lets an existing Unit enter its most recent service date
        and readings after Create/Update PM Schedule, exactly as FleetWise
        requires, while leaving immutable audit evidence.
        """
        self.ensure_one()
        require_pm_user(self.env)
        if self.state != "active":
            raise UserError(_("Historical PM baseline can only be established on an Active schedule."))
        if self.history_confirmed or self.completion_ids:
            raise UserError(_("Last-service history is already established for this PM Schedule."))

        values = dict(values or {})
        completion_date = fields.Date.to_date(values.get("completion_date") or fields.Date.context_today(self))
        actual_miles = float(values.get("actual_miles", self.current_miles) or 0.0)
        actual_hours = float(values.get("actual_hours", self.current_hours) or 0.0)
        actual_fuel = float(values.get("actual_fuel", self.current_fuel) or 0.0)
        actual_other = float(values.get("actual_other", self.current_other) or 0.0)
        self._validate_completion_chronology(
            completion_date,
            [
                (_("Miles/Km"), actual_miles, 0.0),
                (_("Hours"), actual_hours, 0.0),
                (_("Fuel"), actual_fuel, 0.0),
                (_("Other Meter"), actual_other, 0.0),
            ],
            allow_pre_schedule=True,
        )

        completion = self.env["fleetone.pm.completion"]._create_from_schedule({
            "schedule_id": self.id,
            "evidence_type": "baseline",
            "completion_date": completion_date,
            "actual_miles": actual_miles,
            "actual_hours": actual_hours,
            "actual_fuel": actual_fuel,
            "actual_other": actual_other,
            "due_date_snapshot": False,
            "due_miles_snapshot": 0.0,
            "due_hours_snapshot": 0.0,
            "due_fuel_snapshot": 0.0,
            "due_other_snapshot": 0.0,
            "source_model": values.get("source_model") or self._name,
            "source_res_id": int(values.get("source_res_id") or self.id),
            "source_reference": values.get("source_reference") or self.name,
            "note": values.get("note") or False,
        })
        lifecycle_values = {
            "history_confirmed": True,
            "last_service_date": completion_date,
            "last_service_miles": actual_miles,
            "last_service_hours": actual_hours,
            "last_service_fuel": actual_fuel,
            "last_service_other": actual_other,
            # With no earlier scheduled threshold to preserve, the historical
            # actual service becomes the initial REGULAR/FLOATING anchor.
            "last_due_date": completion_date,
            "last_due_miles": actual_miles,
            "last_due_hours": actual_hours,
            "last_due_fuel": actual_fuel,
            "last_due_other": actual_other,
        }
        if self.frequency == "at":
            lifecycle_values["state"] = "completed"
        self._internal_write(lifecycle_values)
        self.message_post(body=_("Historical PM baseline established at %s.") % fields.Date.to_string(completion_date))
        return completion

    def _prepare_manual_completion_values(self, service_date=None, miles=None, hours=None, fuel=None, other=None, note=None):
        self.ensure_one()
        self._compute_current_snap()
        return {
            "completion_date": service_date or self.current_date or fields.Date.context_today(self),
            "actual_miles": self.current_miles if miles is None else miles,
            "actual_hours": self.current_hours if hours is None else hours,
            "actual_fuel": self.current_fuel if fuel is None else fuel,
            "actual_other": self.current_other if other is None else other,
            "note": note or False,
            "source_model": self._name,
            "source_res_id": self.id,
            "source_reference": self.name,
        }

    def _complete_with_values(self, values, internal_owner=False):
        self.ensure_one()
        if not internal_owner:
            require_pm_user(self.env)
        values = dict(values or {})
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.pm.schedule", self.id))
        self.invalidate_recordset()
        # A Repair RO/job identity denotes one service. Manual PM completions
        # remain separate events; a new actual service needs a new source identity.
        if values.get("source_model") == "fleetone.repair.order" and values.get("source_res_id"):
            existing = self.env["fleetone.pm.completion"].sudo().search([
                ("schedule_id", "=", self.id), ("evidence_type", "=", "completion"),
                ("source_model", "=", values["source_model"]), ("source_res_id", "=", values["source_res_id"])], limit=1)
            if existing:
                for key in ("actual_miles", "actual_hours", "actual_fuel", "actual_other"):
                    if key in values and float_compare(float(values[key]), existing[key], precision_digits=2) != 0:
                        raise ValidationError(_("This Repair service was already completed with different meter values. Use a new correction/service identity."))
                return existing
        if self.state != "active":
            raise UserError(_("Only an Active PM Schedule can be completed."))
        completion_date = fields.Date.to_date(values.get("completion_date") or fields.Date.context_today(self))
        evidence_schedule = self.sudo() if internal_owner else self
        actual_miles = float(values.get("actual_miles") if "actual_miles" in values else evidence_schedule.current_miles or 0.0)
        actual_hours = float(values.get("actual_hours") if "actual_hours" in values else evidence_schedule.current_hours or 0.0)
        actual_fuel = float(values.get("actual_fuel") if "actual_fuel" in values else evidence_schedule.current_fuel or 0.0)
        actual_other = float(values.get("actual_other") if "actual_other" in values else evidence_schedule.current_other or 0.0)
        actual_values = [
            (_("Miles/Km"), actual_miles, self.last_service_miles if self.history_confirmed else self.schedule_start_miles),
            (_("Hours"), actual_hours, self.last_service_hours if self.history_confirmed else self.schedule_start_hours),
            (_("Fuel"), actual_fuel, self.last_service_fuel if self.history_confirmed else self.schedule_start_fuel),
            (_("Other Meter"), actual_other, self.last_service_other if self.history_confirmed else self.schedule_start_other),
        ]
        self._validate_completion_chronology(completion_date, actual_values, allow_pre_schedule=False)
        actor_user = self.env.user

        completion_values = {
            "schedule_id": self.id,
            "completion_date": completion_date,
            "actual_miles": actual_miles,
            "actual_hours": actual_hours,
            "actual_fuel": actual_fuel,
            "actual_other": actual_other,
            "due_date_snapshot": self.next_due_date,
            "due_miles_snapshot": self.next_due_miles,
            "due_hours_snapshot": self.next_due_hours,
            "due_fuel_snapshot": self.next_due_fuel,
            "due_other_snapshot": self.next_due_other,
            "source_model": values.get("source_model") or self._name,
            "source_res_id": int(values.get("source_res_id") or self.id),
            "source_reference": values.get("source_reference") or self.name,
            "note": values.get("note") or False,
            "evidence_type": "completion",
            "completed_by_id": actor_user.id,
        }
        completion_model = self.env["fleetone.pm.completion"].sudo() if internal_owner else self.env["fleetone.pm.completion"]
        completion = completion_model._create_from_schedule(completion_values)

        lifecycle_values = {
            "history_confirmed": True,
            "last_service_date": completion_date,
            "last_service_miles": actual_miles,
            "last_service_hours": actual_hours,
            "last_service_fuel": actual_fuel,
            "last_service_other": actual_other,
            "last_due_date": self.next_due_date,
            "last_due_miles": self.next_due_miles,
            "last_due_hours": self.next_due_hours,
            "last_due_fuel": self.next_due_fuel,
            "last_due_other": self.next_due_other,
        }
        if self.frequency == "at":
            lifecycle_values["state"] = "completed"
        schedule_for_write = self.sudo() if internal_owner else self
        schedule_for_write._internal_write(lifecycle_values)
        message_target = self.sudo() if internal_owner else self
        post_kwargs = {
            "body": _("PM %s completed on %s.") % (self.repair_code, fields.Date.to_string(completion_date)),
        }
        if internal_owner and actor_user.partner_id:
            post_kwargs["author_id"] = actor_user.partner_id.id
        message_target.message_post(**post_kwargs)
        return completion

    # ------------------------------------------------------------------
    # Service-level package contract for later Repair owner
    # ------------------------------------------------------------------
    def _service_level_companion_schedules(self):
        self.ensure_one()
        domain = [
            ("vehicle_id", "=", self.vehicle_id.id),
            ("state", "=", "active"),
            ("active", "=", True),
            ("service_level", ">=", self.service_level),
            ("include_in_service_package", "=", True),
        ]
        # FleetWise service levels describe work within the Unit's PM Group.
        # A manually-created schedule outside that group must not be pulled into
        # a group service package merely because its numeric level is higher.
        if self.pm_group_id:
            domain.append(("pm_group_id", "=", self.pm_group_id.id))
        return self.search(domain, order="service_level, repair_code, id")

    def get_service_package_payload(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        schedules = self._service_level_companion_schedules()
        return {
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id,
            "pm_group_id": self.pm_group_id.id if self.pm_group_id else False,
            "trigger_schedule_id": self.id,
            "trigger_service_level": self.service_level,
            "schedule_ids": schedules.ids,
            "tasks": [
                {
                    "schedule_id": item.id,
                    "repair_code_id": item.repair_code_id.id if item.repair_code_id else False,
                    "repair_code": item.repair_code,
                    "service_level": item.service_level,
                    "cost_code_id": item.repair_code_id.cost_code_id.id if item.repair_code_id and item.repair_code_id.cost_code_id else False,
                    "estimated_hours": item.repair_code_id.estimated_hours if item.repair_code_id else 0.0,
                }
                for item in schedules
            ],
        }

    def action_open_service_package(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("PM Service Package"),
            "res_model": "fleetone.pm.service.package.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_schedule_id": self.id},
        }

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    def action_open_vehicle(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form"}

    def action_open_pm_group(self):
        self.ensure_one(); require_pm_viewer(self.env)
        if not self.pm_group_id:
            raise UserError(_("This schedule is not linked to a PM Group."))
        return {"type": "ir.actions.act_window", "res_model": "fleetone.pm.group", "res_id": self.pm_group_id.id, "view_mode": "form"}

    def action_open_repair_code(self):
        self.ensure_one(); require_pm_viewer(self.env)
        if not self.repair_code_id:
            raise UserError(_("This schedule has no linked PM Repair Code master."))
        return {"type": "ir.actions.act_window", "res_model": "fleetone.pm.repair.code", "res_id": self.repair_code_id.id, "view_mode": "form"}

    def action_open_completions(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("PM History"), "res_model": "fleetone.pm.completion", "view_mode": "list,form,pivot,graph", "domain": [("schedule_id", "=", self.id)]}

    def action_open_meters(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Unit Meters"), "res_model": "fleetone.vehicle.meter", "view_mode": "list,form", "domain": [("vehicle_id", "=", self.vehicle_id.id)]}

    def action_open_fuel_history(self):
        self.ensure_one(); require_pm_viewer(self.env)
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_viewer"):
            raise AccessError(_("FleetOne Fuel Viewer access is required to open raw Fuel evidence."))
        return {"type": "ir.actions.act_window", "name": _("Posted Fuel Evidence"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("vehicle_id", "=", self.vehicle_id.id), ("state", "=", "posted")]}

    def action_print_schedule(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return self.env.ref("fleetone_pm.action_report_pm_schedule_card").report_action(self)

    @api.model
    def _cron_refresh_due_pm(self):
        """Idempotently create one To Do activity per active Due/Overdue schedule."""
        schedules = self.search([("state", "=", "active"), ("active", "=", True), ("due_status", "in", ["due", "overdue"])])
        activity_model = self.env["mail.activity"]
        activity_type = self.env.ref("mail.mail_activity_data_todo")
        model_id = self.env["ir.model"]._get_id(self._name)
        for schedule in schedules:
            user = schedule.responsible_user_id
            if not user:
                continue
            existing = activity_model.search_count([
                ("res_model_id", "=", model_id),
                ("res_id", "=", schedule.id),
                ("activity_type_id", "=", activity_type.id),
                ("user_id", "=", user.id),
            ])
            if existing:
                continue
            schedule.activity_schedule(
                "mail.mail_activity_data_todo",
                user_id=user.id,
                note=_("Preventive Maintenance %s is %s.") % (schedule.repair_code, schedule.due_status.replace("_", " ").title()),
            )
        return True
