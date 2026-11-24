# -*- coding: utf-8 -*-
"""Frozen-on-close productivity comparison rows for one mechanic/driver per period."""
from datetime import datetime, time, timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import has_internal_token


class FleetOnePayrollProductivity(models.Model):
    _name = "fleetone.payroll.productivity"
    _description = "FleetOne Payroll Productivity Snapshot"
    _order = "period_id desc, productivity_percent desc, driver_id"

    period_id = fields.Many2one("fleetone.payroll.period", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="period_id.company_id", store=True, readonly=True, index=True)
    currency_id = fields.Many2one(related="period_id.currency_id", store=True, readonly=True)
    driver_id = fields.Many2one("fleetone.driver", required=True, ondelete="restrict", index=True)
    employee_id = fields.Many2one(related="driver_id.employee_id", store=True, readonly=True, index=True)
    is_mechanic = fields.Boolean(related="driver_id.is_mechanic", store=True, readonly=True, index=True)
    payroll_regular_hours = fields.Float(readonly=True, digits=(16, 2))
    payroll_overtime_hours = fields.Float(readonly=True, digits=(16, 2))
    payroll_hours = fields.Float(readonly=True, digits=(16, 2), index=True)
    payroll_cost = fields.Monetary(readonly=True, currency_field="currency_id")
    repair_hours = fields.Float(readonly=True, digits=(16, 2), help="Completed employee/mechanic labor from Closed Repair Orders only; excludes draft, cancelled and reopened orders.")
    repair_labor_amount = fields.Monetary(readonly=True, currency_field="currency_id")
    non_repair_hours = fields.Float(readonly=True, digits=(16, 2), help="Approved Time Tracker hours such as training, vacation, sick, admin, or other.")
    accounted_hours = fields.Float(readonly=True, digits=(16, 2), help="Repair hours plus approved non-repair Time Tracker hours. Trip/Assignment context is intentionally not double-counted.")
    unaccounted_hours = fields.Float(readonly=True, digits=(16, 2), index=True)
    productivity_percent = fields.Float(readonly=True, digits=(16, 2), index=True, help="Repair hours / payroll hours × 100.")
    coverage_percent = fields.Float(readonly=True, digits=(16, 2), help="(Repair + approved non-repair) / payroll hours × 100.")
    workshop_hours = fields.Float(readonly=True, digits=(16, 2), help="Approved Workshop time shown for reconciliation only. It is not added to Repair Hours because approved Workshop time creates canonical Repair Labor.")
    trip_hours = fields.Float(readonly=True, digits=(16, 2), help="Completed Trip duration overlapping the period; informational operating context, not payroll authority.")
    assignment_hours = fields.Float(readonly=True, digits=(16, 2), help="Driver Assignment duration overlapping the period; informational availability context.")
    refreshed_at = fields.Datetime(readonly=True)
    refreshed_by_id = fields.Many2one("res.users", readonly=True)

    _productivity_period_driver_uniq = models.Constraint(
        "UNIQUE(period_id, driver_id)",
        "Only one productivity snapshot is allowed per Driver and Payroll Period.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not has_internal_token(self.env):
            raise AccessError(_("Productivity snapshots are created only by the Payroll Time calculation engine."))
        return super().create(vals_list)

    def write(self, vals):
        if not has_internal_token(self.env):
            raise AccessError(_("Productivity snapshots are workflow-controlled and cannot be edited directly."))
        return super().write(vals)

    def unlink(self):
        if not has_internal_token(self.env):
            raise AccessError(_("Productivity snapshots are workflow-controlled and cannot be deleted directly."))
        return super().unlink()

    def action_open_driver(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","res_model":"fleetone.driver","res_id":self.driver_id.id,"view_mode":"form"}

    def action_view_payroll_entries(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Entries"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form,pivot,graph","domain":[("period_id","=",self.period_id.id),("driver_id","=",self.driver_id.id)]}

    def action_view_non_repair_time(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Approved Non-Repair Time"),"res_model":"fleetone.driver.time","view_mode":"list,form,calendar,pivot,graph","domain":[("company_id","=",self.company_id.id),("driver_id","=",self.driver_id.id),("date",">=",self.period_id.date_start),("date","<=",self.period_id.date_end),("state","=","approved")]}

    def action_view_repair_labor(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Repair Labor"),"res_model":"fleetone.repair.labor","view_mode":"list,form","domain":[("company_id","=",self.company_id.id),("mechanic_id","=",self.driver_id.id),("work_type","=","employee"),("repair_order_id.state","=","closed"),("job_id.completed","=",True),("work_date",">=",self.period_id.date_start),("work_date","<=",self.period_id.date_end)]}

    def action_view_trips(self):
        self.ensure_one()
        start_dt = datetime.combine(self.period_id.date_start, time.min)
        end_dt = datetime.combine(self.period_id.date_end + timedelta(days=1), time.min)
        return {"type":"ir.actions.act_window","name":_("Completed Trips"),"res_model":"fleetone.trip","view_mode":"list,form,calendar","domain":[("company_id","=",self.company_id.id),("driver_id","=",self.driver_id.id),("state","=","completed"),("actual_start","<",end_dt),("actual_end",">",start_dt)]}

