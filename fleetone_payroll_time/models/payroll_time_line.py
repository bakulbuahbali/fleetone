# -*- coding: utf-8 -*-
"""Payroll-period line: entered payroll hours and optional operational provenance."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import has_internal_token, require_payroll_manager, require_payroll_user


class FleetOnePayrollTimeLine(models.Model):
    _name = "fleetone.payroll.time.line"
    _description = "FleetOne Payroll Time Line"
    _order = "work_date desc, driver_id, id"

    name = fields.Char(string="Line Reference", required=True, default="New", copy=False, readonly=True, index=True)
    period_id = fields.Many2one("fleetone.payroll.period", required=True, ondelete="cascade", index=True, check_company=True)
    company_id = fields.Many2one(related="period_id.company_id", store=True, readonly=True, index=True)
    currency_id = fields.Many2one(related="period_id.currency_id", store=True, readonly=True)
    work_date = fields.Date(required=True, default=fields.Date.context_today, index=True)
    driver_id = fields.Many2one("fleetone.driver", required=True, ondelete="restrict", index=True, check_company=True, domain="[('active','=',True)]")
    employee_id = fields.Many2one(related="driver_id.employee_id", store=True, readonly=True, index=True)
    is_mechanic = fields.Boolean(related="driver_id.is_mechanic", store=True, readonly=True, index=True)

    regular_hours = fields.Float(default=0.0, required=True, digits=(16, 2))
    overtime_hours = fields.Float(default=0.0, required=True, digits=(16, 2))
    overtime_multiplier = fields.Float(default=1.5, required=True, digits=(16, 2))
    total_hours = fields.Float(compute="_compute_amounts", store=True, digits=(16, 2), index=True)
    cost_rate = fields.Monetary(string="Payroll Cost Rate", currency_field="currency_id", default=0.0, required=True, help="Estimated internal payroll cost rate. This is not the Repair Order billing rate and does not post accounting entries.")
    regular_cost = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    overtime_cost = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")
    total_cost = fields.Monetary(compute="_compute_amounts", store=True, currency_field="currency_id")

    source = fields.Selection(
        [("manual", "Manual"), ("import", "Import"), ("repair", "Repair Context"), ("workshop", "Workshop Context"), ("trip", "Trip Context"), ("assignment", "Assignment Context")],
        required=True,
        default="manual",
        index=True,
    )
    source_reference = fields.Char(index=True, help="External payroll/timesheet row reference. When provided it is unique inside one Payroll Period.")
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="restrict", index=True, check_company=True, domain="[('fleetone_unit_id','!=',False)]")
    repair_order_id = fields.Many2one("fleetone.repair.order", ondelete="restrict", index=True, check_company=True)
    repair_job_id = fields.Many2one("fleetone.repair.job", ondelete="restrict", index=True, domain="[('repair_order_id','=',repair_order_id)]")
    workshop_time_entry_id = fields.Many2one("fleetone.workshop.time.entry", ondelete="restrict", index=True)
    trip_id = fields.Many2one("fleetone.trip", ondelete="restrict", index=True, check_company=True)
    assignment_id = fields.Many2one("fleetone.assignment", ondelete="restrict", index=True, check_company=True)
    assignment_line_id = fields.Many2one("fleetone.assignment.line", ondelete="restrict", index=True, domain="[('assignment_id','=',assignment_id)]")
    note = fields.Text()

    _line_name_company_uniq = models.Constraint(
        "UNIQUE(company_id, name)",
        "Payroll Time line reference must be unique per company.",
    )
    _line_source_ref_period_uniq = models.Constraint(
        "UNIQUE(period_id, source_reference)",
        "External payroll/time source reference must be unique inside a Payroll Period.",
    )

    @api.depends("regular_hours", "overtime_hours", "overtime_multiplier", "cost_rate")
    def _compute_amounts(self):
        for rec in self:
            rec.total_hours = rec.regular_hours + rec.overtime_hours
            rec.regular_cost = rec.regular_hours * rec.cost_rate
            rec.overtime_cost = rec.overtime_hours * rec.cost_rate * rec.overtime_multiplier
            rec.total_cost = rec.regular_cost + rec.overtime_cost

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for rec in self:
            if rec.driver_id:
                rec.vehicle_id = False

    @api.constrains("period_id", "work_date", "driver_id", "regular_hours", "overtime_hours", "overtime_multiplier", "cost_rate")
    def _check_business_values(self):
        for rec in self:
            if rec.driver_id.company_id != rec.company_id:
                raise ValidationError(_("Payroll Time line and Driver must belong to the same company."))
            if not (rec.period_id.date_start <= rec.work_date <= rec.period_id.date_end):
                raise ValidationError(_("Payroll Time line date must fall inside the Payroll Period."))
            if rec.regular_hours < 0 or rec.overtime_hours < 0 or rec.total_hours <= 0:
                raise ValidationError(_("Payroll Time hours cannot be negative and Total Hours must be greater than zero."))
            if rec.overtime_multiplier < 1.0:
                raise ValidationError(_("Overtime Multiplier cannot be lower than 1.0."))
            if rec.cost_rate < 0:
                raise ValidationError(_("Payroll Cost Rate cannot be negative."))
            for candidate in (rec.vehicle_id, rec.repair_order_id, rec.trip_id, rec.assignment_id):
                if candidate and getattr(candidate, "company_id", False) and candidate.company_id != rec.company_id:
                    raise ValidationError(_("Operational context records must belong to the same company as the Payroll Period."))
            if rec.repair_job_id and rec.repair_job_id.repair_order_id != rec.repair_order_id:
                raise ValidationError(_("Repair Job must belong to the selected Repair Order."))
            if rec.assignment_line_id and rec.assignment_line_id.assignment_id != rec.assignment_id:
                raise ValidationError(_("Assignment Line must belong to the selected Assignment."))

    @api.model_create_multi
    def create(self, vals_list):
        if not has_internal_token(self.env):
            require_payroll_user(self.env)
        Seq = self.env["ir.sequence"]
        Period = self.env["fleetone.payroll.period"]
        prepared=[]
        for raw in vals_list:
            vals=dict(raw)
            period=Period.browse(vals.get("period_id"))
            if not period or period.state != "draft":
                raise AccessError(_("Payroll Time lines can only be created in a Draft Payroll Period."))
            vals.setdefault("name", Seq.with_company(period.company_id).next_by_code("fleetone.payroll.time.line") or "New")
            prepared.append(vals)
        records=super().create(prepared)
        records._check_business_values()
        return records

    def write(self, vals):
        if not has_internal_token(self.env):
            require_payroll_user(self.env)
            if any(rec.period_id.state != "draft" for rec in self):
                raise AccessError(_("Payroll Time lines are locked after the period leaves Draft."))
            if "period_id" in vals:
                raise AccessError(_("Move payroll lines between periods by deleting/recreating them in Draft, not by changing Period directly."))
        result=super().write(vals)
        self._check_business_values()
        return result

    def unlink(self):
        require_payroll_manager(self.env)
        if any(rec.period_id.state != "draft" for rec in self):
            raise AccessError(_("Only lines in a Draft Payroll Period can be deleted."))
        return super().unlink()

    def action_open_driver(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","res_model":"fleetone.driver","res_id":self.driver_id.id,"view_mode":"form"}
    def action_open_vehicle(self):
        self.ensure_one(); return self.vehicle_id and {"type":"ir.actions.act_window","res_model":"fleet.vehicle","res_id":self.vehicle_id.id,"view_mode":"form"} or False
    def action_open_repair_order(self):
        self.ensure_one(); return self.repair_order_id and {"type":"ir.actions.act_window","res_model":"fleetone.repair.order","res_id":self.repair_order_id.id,"view_mode":"form"} or False
    def action_open_trip(self):
        self.ensure_one(); return self.trip_id and {"type":"ir.actions.act_window","res_model":"fleetone.trip","res_id":self.trip_id.id,"view_mode":"form"} or False
    def action_open_assignment(self):
        self.ensure_one(); return self.assignment_id and {"type":"ir.actions.act_window","res_model":"fleetone.assignment","res_id":self.assignment_id.id,"view_mode":"form"} or False

