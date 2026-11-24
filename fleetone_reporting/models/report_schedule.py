
# -*- coding: utf-8 -*-
from datetime import timedelta
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal


class FleetoneReportingSchedule(models.Model):
    _name = "fleetone.reporting.schedule"
    _description = "FleetOne Reporting Schedule"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "next_run_date, name, id"

    name = fields.Char(required=True, tracking=True, index=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    report_id = fields.Many2one("fleetone.reporting.report", required=True, ondelete="cascade", index=True, tracking=True)
    owner_user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, index=True)
    state = fields.Selection([("active", "Active"), ("paused", "Paused")], default="active", required=True, tracking=True, index=True)
    frequency = fields.Selection([("daily", "Daily"), ("weekly", "Weekly"), ("monthly", "Monthly")], default="monthly", required=True, tracking=True)
    range_days = fields.Integer(default=30, required=True)
    next_run_date = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    last_run_at = fields.Datetime(readonly=True, copy=False)
    vehicle_ids = fields.Many2many("fleet.vehicle", "f1_rpt_sched_vehicle_rel", "schedule_id", "vehicle_id", string="Units")
    driver_ids = fields.Many2many("fleetone.driver", "f1_rpt_sched_driver_rel", "schedule_id", "driver_id", string="Drivers")
    expiry_scope = fields.Selection([("date_range", "Expiry in Date Range"), ("all_expired", "All Expired as of End Date"), ("expiring", "Expiring after End Date"), ("attention", "All Expired + Expiring")], default="date_range", required=True)
    expiry_warning_days = fields.Integer(default=30, required=True)
    repair_date_basis = fields.Selection([("open_date", "RO Opening"), ("scheduled_date", "Scheduled Start"), ("close_date", "Actual Completion")], default="close_date", required=True)
    repair_state_scope = fields.Selection([("closed", "Closed Service Only"), ("active", "All except Cancelled")], default="closed", required=True)
    repair_code_ids = fields.Many2many("fleetone.pm.repair.code", "f1_rpt_sched_repair_rel", "scope_id", "code_id")
    assembly_code_ids = fields.Many2many("fleetone.assembly.code", "f1_rpt_sched_assembly_rel", "scope_id", "code_id")
    cost_code_ids = fields.Many2many("fleetone.cost.code", "f1_rpt_sched_cost_rel", "scope_id", "code_id")
    department_ids = fields.Many2many("fleetone.department", "f1_rpt_sched_department_rel", "scope_id", "master_id")
    location_ids = fields.Many2many("fleetone.location", "f1_rpt_sched_location_rel", "scope_id", "master_id")

    @api.constrains("expiry_warning_days", "company_id", "repair_code_ids", "assembly_code_ids", "cost_code_ids", "department_ids", "location_ids")
    def _check_batch_scope(self):
        for rec in self:
            if not 0 <= rec.expiry_warning_days <= 3650:
                raise ValidationError(_("Expiry warning days must be between 0 and 3650."))
            for links in (rec.repair_code_ids, rec.assembly_code_ids, rec.cost_code_ids, rec.department_ids, rec.location_ids):
                if any(x.company_id and x.company_id != rec.company_id for x in links):
                    raise ValidationError(_("Report filters must be shared or belong to the report company."))

    def _batch_filter_values(self):
        self.ensure_one()
        values = {name: self[name] for name in ("expiry_scope", "expiry_warning_days", "repair_date_basis", "repair_state_scope")}
        for name in ("repair_code_ids", "assembly_code_ids", "cost_code_ids", "department_ids", "location_ids"):
            values[name] = [(6, 0, self[name].ids)]
        return values

    only_exceptions = fields.Boolean()
    include_inactive = fields.Boolean()
    compare_previous = fields.Boolean()
    run_ids = fields.One2many("fleetone.reporting.run", "schedule_id", readonly=True)
    run_count = fields.Integer(compute="_compute_run_count")
    notes = fields.Text()

    _uniq_reporting_schedule_name_company = models.Constraint(
        "UNIQUE(name, company_id)",
        "Reporting schedule name must be unique per company.",
    )

    @api.depends("run_ids")
    def _compute_run_count(self):
        for record in self:
            record.run_count = len(record.run_ids)

    @api.constrains("range_days")
    def _check_range_days(self):
        for record in self:
            if not 1 <= record.range_days <= 3650:
                raise ValidationError(_("Schedule range days must be between 1 and 3650."))

    @api.constrains("report_id", "company_id")
    def _check_report_company(self):
        for record in self:
            if record.report_id.company_id and record.report_id.company_id != record.company_id:
                raise ValidationError(_("Scheduled report belongs to another company."))

    @api.constrains("company_id", "owner_user_id", "vehicle_ids", "driver_ids")
    def _check_related_company_scope(self):
        for record in self:
            if record.company_id not in record.owner_user_id.company_ids:
                raise ValidationError(_("Schedule owner must have access to the Schedule company."))
            if any(vehicle.company_id and vehicle.company_id != record.company_id for vehicle in record.vehicle_ids):
                raise ValidationError(_("Every selected Unit must belong to the Schedule company."))
            if any(driver.company_id and driver.company_id != record.company_id for driver in record.driver_ids):
                raise ValidationError(_("Every selected Driver must belong to the Schedule company."))

    def _require_manager(self):
        if self.env.su or is_internal(self.env):
            return
        if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
            raise AccessError(_("FleetOne Reporting Manager access is required for schedules."))

    def write(self, vals):
        if {"state", "last_run_at"}.intersection(vals) and not (self.env.su or is_internal(self.env)):
            raise AccessError(_("Schedule lifecycle/evidence fields can only be changed through governed actions."))
        return super().write(vals)

    def _advance_date(self, from_date=None):
        self.ensure_one()
        current = from_date or self.next_run_date or fields.Date.context_today(self)
        if self.frequency == "daily":
            return current + timedelta(days=1)
        if self.frequency == "weekly":
            return current + timedelta(days=7)
        return current + relativedelta(months=1)

    def _create_run(self, execution_date=None):
        self.ensure_one()
        execution_date = execution_date or fields.Date.context_today(self)
        return self.env["fleetone.reporting.run"].sudo().with_context(**internal_context()).create({
            "report_id": self.report_id.id,
            "company_id": self.company_id.id,
            "date_from": execution_date - timedelta(days=self.range_days - 1),
            "date_to": execution_date,
            "vehicle_ids": [(6, 0, self.vehicle_ids.ids)],
            "driver_ids": [(6, 0, self.driver_ids.ids)],
            "only_exceptions": self.only_exceptions,
            "include_inactive": self.include_inactive,
            "compare_previous": self.compare_previous,
            **self._batch_filter_values(),
            "schedule_id": self.id,
            "requested_by_id": self.owner_user_id.id,
        })

    def action_run_now(self):
        self._require_manager()
        self.ensure_one()
        if self.state != "active":
            raise UserError(_("Resume this schedule before running it."))
        run = self._create_run()
        run.sudo().with_context(**internal_context()).action_execute()
        self.sudo().with_context(**internal_context()).write({"last_run_at": fields.Datetime.now()})
        return {
            "type": "ir.actions.act_window", "name": run.display_name,
            "res_model": "fleetone.reporting.run", "res_id": run.id,
            "view_mode": "form", "target": "current",
        }

    def action_pause(self):
        self._require_manager()
        self.sudo().with_context(**internal_context()).write({"state": "paused"})
        return True

    def action_resume(self):
        self._require_manager()
        self.sudo().with_context(**internal_context()).write({"state": "active"})
        return True

    def action_view_runs(self):
        self.ensure_one()
        action = self.env.ref("fleetone_reporting.action_reporting_run").read()[0]
        action["domain"] = [("schedule_id", "=", self.id)]
        return action

    @api.model
    def _cron_run_due_schedules(self):
        enabled = str(self.env["ir.config_parameter"].sudo().get_param("fleetone_reporting.auto_schedule", "True")).strip().lower()
        if enabled not in {"1", "true", "yes", "on"}:
            return True
        today = fields.Date.context_today(self)
        schedules = self.sudo().search([("active", "=", True), ("state", "=", "active"), ("next_run_date", "<=", today)])
        for schedule in schedules:
            run = schedule.with_context(**internal_context())._create_run(schedule.next_run_date)
            run.sudo().with_context(**internal_context()).action_execute()
            schedule.with_context(**internal_context()).write({
                "last_run_at": fields.Datetime.now(),
                "next_run_date": schedule._advance_date(schedule.next_run_date),
            })
        return True


