# -*- coding: utf-8 -*-
"""Payroll period lifecycle and FleetWise mechanic-productivity reconciliation."""
from collections import defaultdict
from datetime import datetime, time, timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import has_internal_token, internal, require_payroll_manager, require_payroll_user


class FleetOnePayrollPeriod(models.Model):
    _name = "fleetone.payroll.period"
    _description = "FleetOne Payroll Time Period"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_start desc, id desc"

    name = fields.Char(string="Payroll Period", required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    currency_id = fields.Many2one(related="company_id.currency_id", store=True, readonly=True)
    date_start = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    date_end = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    responsible_user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="restrict", tracking=True, domain="[('share','=',False)]", string='Payroll Period Owner')
    state = fields.Selection([("draft","Draft"),("validated","Validated"),("closed","Closed")], required=True, default="draft", copy=False, index=True, tracking=True)
    note = fields.Text(string="Internal Notes")
    close_reason = fields.Text(readonly=True, copy=False)
    validated_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    validated_at = fields.Datetime(readonly=True, copy=False)
    closed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    closed_at = fields.Datetime(readonly=True, copy=False)

    line_ids = fields.One2many("fleetone.payroll.time.line", "period_id", string="Payroll Entries", copy=False)
    productivity_ids = fields.One2many("fleetone.payroll.productivity", "period_id", string="Productivity", readonly=True, copy=False)
    event_ids = fields.One2many("fleetone.payroll.event", "period_id", string="Audit Events", readonly=True, copy=False)

    line_count = fields.Integer(compute="_compute_totals")
    driver_count = fields.Integer(compute="_compute_totals")
    regular_hours = fields.Float(compute="_compute_totals", digits=(16, 2))
    overtime_hours = fields.Float(compute="_compute_totals", digits=(16, 2))
    payroll_hours = fields.Float(compute="_compute_totals", digits=(16, 2))
    payroll_cost = fields.Monetary(compute="_compute_totals", currency_field="currency_id")
    productivity_count = fields.Integer(compute="_compute_totals")
    average_productivity_percent = fields.Float(compute="_compute_totals", digits=(16, 2))
    unaccounted_hours = fields.Float(compute="_compute_totals", digits=(16, 2))
    time_tracker_count = fields.Integer(compute="_compute_operational_counts")
    repair_labor_count = fields.Integer(compute="_compute_operational_counts")
    trip_count = fields.Integer(compute="_compute_operational_counts")
    event_count = fields.Integer(compute="_compute_totals")

    _period_name_company_uniq = models.Constraint(
        "UNIQUE(company_id, name)",
        "Payroll Period reference must be unique per company.",
    )

    @api.constrains("date_start", "date_end")
    def _check_dates(self):
        for rec in self:
            if rec.date_start and rec.date_end and rec.date_end < rec.date_start:
                raise ValidationError(_("Payroll Period End Date cannot be earlier than Start Date."))

    @api.depends("line_ids.regular_hours", "line_ids.overtime_hours", "line_ids.total_hours", "line_ids.total_cost", "productivity_ids.productivity_percent", "productivity_ids.unaccounted_hours", "event_ids")
    def _compute_totals(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)
            rec.driver_count = len(rec.line_ids.mapped("driver_id"))
            rec.regular_hours = sum(rec.line_ids.mapped("regular_hours"))
            rec.overtime_hours = sum(rec.line_ids.mapped("overtime_hours"))
            rec.payroll_hours = sum(rec.line_ids.mapped("total_hours"))
            rec.payroll_cost = sum(rec.line_ids.mapped("total_cost"))
            rec.productivity_count = len(rec.productivity_ids)
            weighted = sum(row.productivity_percent * row.payroll_hours for row in rec.productivity_ids)
            denominator = sum(rec.productivity_ids.mapped("payroll_hours"))
            rec.average_productivity_percent = weighted / denominator if denominator else 0.0
            rec.unaccounted_hours = sum(rec.productivity_ids.mapped("unaccounted_hours"))
            rec.event_count = len(rec.event_ids)

    def _compute_operational_counts(self):
        Time = self.env["fleetone.driver.time"]
        Labor = self.env["fleetone.repair.labor"]
        Trip = self.env["fleetone.trip"]
        for rec in self:
            if not rec.date_start or not rec.date_end:
                rec.time_tracker_count = rec.repair_labor_count = rec.trip_count = 0
                continue
            base=[("company_id","=",rec.company_id.id)]
            rec.time_tracker_count = Time.search_count(base + [("date",">=",rec.date_start),("date","<=",rec.date_end)])
            rec.repair_labor_count = Labor.search_count(base + [("work_type","=","employee"),("repair_order_id.state","=","closed"),("job_id.completed","=",True),("work_date",">=",rec.date_start),("work_date","<=",rec.date_end)])
            start_dt=datetime.combine(rec.date_start, time.min); end_dt=datetime.combine(rec.date_end + timedelta(days=1), time.min)
            rec.trip_count = Trip.search_count(base + [("state","=","completed"),("actual_start","<",end_dt),("actual_end",">",start_dt)])

    @api.model_create_multi
    def create(self, vals_list):
        require_payroll_user(self.env)
        Seq=self.env["ir.sequence"]
        prepared=[]
        for raw in vals_list:
            vals=dict(raw)
            company=self.env["res.company"].browse(vals.get("company_id")) if vals.get("company_id") else self.env.company
            vals["company_id"]=company.id
            vals.setdefault("name", Seq.with_company(company).next_by_code("fleetone.payroll.period") or "New")
            prepared.append(vals)
        records=super().create(prepared)
        for rec in records:
            rec._log_event("created", _("Payroll Period created."))
        return records

    def write(self, vals):
        if not has_internal_token(self.env):
            require_payroll_user(self.env)
            if "state" in vals or {"validated_by_id","validated_at","closed_by_id","closed_at","close_reason"}.intersection(vals):
                raise AccessError(_("Payroll Period lifecycle/evidence fields are action-controlled."))
            if any(rec.state != "draft" for rec in self):
                raise AccessError(_("Validated or Closed Payroll Period headers are locked. Use workflow actions."))
        result=super().write(vals)
        self._check_dates()
        return result

    def unlink(self):
        require_payroll_manager(self.env)
        if any(rec.state != "draft" for rec in self):
            raise AccessError(_("Only Draft Payroll Periods can be deleted."))
        return super().unlink()

    def _log_event(self, event_type, message, detail=False):
        # The local owner token is imported here so source remains obvious to maintainers.
        from .common import _PAYROLL_INTERNAL_TOKEN
        Event=self.env["fleetone.payroll.event"].sudo().with_context(_fleetone_payroll_internal_token=_PAYROLL_INTERNAL_TOKEN)
        for rec in self:
            Event.create({"period_id":rec.id,"event_type":event_type,"user_id":self.env.user.id,"message":message,"detail":detail or False})

    @staticmethod
    def _overlap_hours(start, end, window_start, window_end):
        if not start or not end or end <= start:
            return 0.0
        overlap_start=max(start, window_start); overlap_end=min(end, window_end)
        return max((overlap_end-overlap_start).total_seconds()/3600.0,0.0)

    def _productivity_values(self):
        self.ensure_one()
        drivers=self.line_ids.mapped("driver_id")
        if not drivers:
            return []
        driver_ids=set(drivers.ids)
        payroll=defaultdict(lambda:{"regular":0.0,"ot":0.0,"cost":0.0})
        for line in self.line_ids:
            bucket=payroll[line.driver_id.id]
            bucket["regular"] += line.regular_hours; bucket["ot"] += line.overtime_hours; bucket["cost"] += line.total_cost

        nonrepair=defaultdict(float)
        for row in self.env["fleetone.driver.time"].search([("company_id","=",self.company_id.id),("driver_id","in",list(driver_ids)),("date",">=",self.date_start),("date","<=",self.date_end),("state","=","approved")]):
            nonrepair[row.driver_id.id] += row.hours

        repair=defaultdict(float); repair_amount=defaultdict(float)
        for row in self.env["fleetone.repair.labor"].search([("company_id","=",self.company_id.id),("mechanic_id","in",list(driver_ids)),("work_type","=","employee"),("repair_order_id.state","=","closed"),("job_id.completed","=",True),("work_date",">=",self.date_start),("work_date","<=",self.date_end)]):
            repair[row.mechanic_id.id] += row.hours; repair_amount[row.mechanic_id.id] += row.amount

        workshop=defaultdict(float)
        for row in self.env["fleetone.workshop.time.entry"].search([("company_id","=",self.company_id.id),("mechanic_id","in",list(driver_ids)),("work_date",">=",self.date_start),("work_date","<=",self.date_end),("state","=","approved")]):
            workshop[row.mechanic_id.id] += row.duration_hours

        start_dt=datetime.combine(self.date_start,time.min); end_dt=datetime.combine(self.date_end+timedelta(days=1),time.min)
        trip=defaultdict(float)
        for row in self.env["fleetone.trip"].search([("company_id","=",self.company_id.id),("driver_id","in",list(driver_ids)),("state","=","completed"),("actual_start","<",end_dt),("actual_end",">",start_dt)]):
            trip[row.driver_id.id] += self._overlap_hours(row.actual_start,row.actual_end,start_dt,end_dt)

        assignment=defaultdict(float)
        for row in self.env["fleetone.driver.assignment"].search([("company_id","=",self.company_id.id),("driver_id","in",list(driver_ids)),("start_datetime","<",end_dt),"|",("stop_datetime","=",False),("stop_datetime",">",start_dt)]):
            end=row.stop_datetime or end_dt
            assignment[row.driver_id.id] += self._overlap_hours(row.start_datetime,end,start_dt,end_dt)

        values=[]; now=fields.Datetime.now()
        for driver in drivers:
            p=payroll[driver.id]; payroll_hours=p["regular"]+p["ot"]; repair_hours=repair[driver.id]; nonrepair_hours=nonrepair[driver.id]
            accounted=repair_hours+nonrepair_hours; unaccounted=payroll_hours-accounted
            values.append({
                "period_id":self.id,"driver_id":driver.id,
                "payroll_regular_hours":p["regular"],"payroll_overtime_hours":p["ot"],"payroll_hours":payroll_hours,"payroll_cost":p["cost"],
                "repair_hours":repair_hours,"repair_labor_amount":repair_amount[driver.id],"non_repair_hours":nonrepair_hours,
                "accounted_hours":accounted,"unaccounted_hours":unaccounted,
                "productivity_percent":(repair_hours/payroll_hours*100.0) if payroll_hours else 0.0,
                "coverage_percent":(accounted/payroll_hours*100.0) if payroll_hours else 0.0,
                "workshop_hours":workshop[driver.id],"trip_hours":trip[driver.id],"assignment_hours":assignment[driver.id],
                "refreshed_at":now,"refreshed_by_id":self.env.user.id,
            })
        return values

    def action_refresh_productivity(self):
        require_payroll_user(self.env)
        from .common import _PAYROLL_INTERNAL_TOKEN
        Product=self.env["fleetone.payroll.productivity"].sudo().with_context(_fleetone_payroll_internal_token=_PAYROLL_INTERNAL_TOKEN)
        for rec in self:
            if rec.state == "closed":
                raise AccessError(_("Closed Payroll Period productivity is frozen evidence."))
            if rec.state == "validated":
                require_payroll_manager(self.env)
            existing=Product.search([("period_id","=",rec.id)])
            if existing: existing.unlink()
            vals=rec._productivity_values()
            if vals: Product.create(vals)
            rec._log_event("productivity", _("Productivity comparison refreshed."), _("Drivers calculated: %s") % len(vals))
        return True

    def _blocking_time_tracker(self):
        self.ensure_one()
        return self.env["fleetone.driver.time"].search([("company_id","=",self.company_id.id),("date",">=",self.date_start),("date","<=",self.date_end),("state","in",("draft","confirmed"))], limit=1)

    def action_validate(self):
        require_payroll_manager(self.env)
        for rec in self:
            if rec.state != "draft": raise UserError(_("Only Draft Payroll Periods can be validated."))
            if not rec.line_ids: raise ValidationError(_("At least one Payroll Time line is required before validation."))
            blocker=rec._blocking_time_tracker()
            if blocker: raise ValidationError(_("Review Time Tracker entry %s first. All non-repair time inside the period must be Approved or Cancelled before validation.") % blocker.display_name)
            rec.action_refresh_productivity()
            internal(rec).write({"state":"validated","validated_by_id":self.env.user.id,"validated_at":fields.Datetime.now()})
            rec._log_event("validated", _("Payroll Period validated and locked for normal entry changes."))
        return True

    def action_back_to_draft(self):
        require_payroll_manager(self.env)
        for rec in self:
            if rec.state != "validated": raise UserError(_("Only Validated Payroll Periods can return to Draft."))
            internal(rec).write({"state":"draft","validated_by_id":False,"validated_at":False})
            rec._log_event("reset", _("Payroll Period returned to Draft for controlled correction."))
        return True

    def _close_period(self, reason):
        require_payroll_manager(self.env)
        for rec in self:
            if rec.state != "validated": raise UserError(_("Only Validated Payroll Periods can be closed."))
            if not (reason or "").strip(): raise ValidationError(_("A closing reason / sign-off note is required."))
            blocker=rec._blocking_time_tracker()
            if blocker: raise ValidationError(_("Time Tracker entry %s is not terminal; period cannot close.") % blocker.display_name)
            rec.action_refresh_productivity()
            internal(rec).write({"state":"closed","close_reason":reason.strip(),"closed_by_id":self.env.user.id,"closed_at":fields.Datetime.now()})
            rec._log_event("closed", _("Payroll Period closed. Payroll and productivity evidence is frozen."), reason.strip())
        return True

    def action_open_import_wizard(self):
        self.ensure_one(); require_payroll_user(self.env)
        return {"type":"ir.actions.act_window","name":_("Import Payroll Time"),"res_model":"fleetone.payroll.import.wizard","view_mode":"form","target":"new","context":{"default_period_id":self.id}}

    def action_open_close_wizard(self):
        self.ensure_one(); require_payroll_manager(self.env)
        return {"type":"ir.actions.act_window","name":_("Close Payroll Period"),"res_model":"fleetone.payroll.close.wizard","view_mode":"form","target":"new","context":{"default_period_id":self.id}}

    def action_open_productivity_wizard(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Mechanic Productivity"),"res_model":"fleetone.payroll.productivity.wizard","view_mode":"form","target":"new","context":{"default_period_id":self.id}}

    def action_view_lines(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Time Lines"),"res_model":"fleetone.payroll.time.line","view_mode":"list,form,pivot,graph","domain":[("period_id","=",self.id)],"context":{"default_period_id":self.id}}
    def action_view_productivity(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Productivity"),"res_model":"fleetone.payroll.productivity","view_mode":"list,form,pivot,graph","domain":[("period_id","=",self.id)]}
    def action_view_time_tracker(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Time Tracker"),"res_model":"fleetone.driver.time","view_mode":"list,form,calendar,pivot,graph","domain":[("company_id","=",self.company_id.id),("date",">=",self.date_start),("date","<=",self.date_end)]}
    def action_view_repair_labor(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Repair Labor"),"res_model":"fleetone.repair.labor","view_mode":"list,form","domain":[("company_id","=",self.company_id.id),("work_type","=","employee"),("repair_order_id.state","=","closed"),("job_id.completed","=",True),("work_date",">=",self.date_start),("work_date","<=",self.date_end)]}
    def action_view_trips(self):
        self.ensure_one()
        start_dt = datetime.combine(self.date_start, time.min)
        end_dt = datetime.combine(self.date_end + timedelta(days=1), time.min)
        return {"type":"ir.actions.act_window","name":_("Trips in Payroll Window"),"res_model":"fleetone.trip","view_mode":"list,form,calendar","domain":[("company_id","=",self.company_id.id),("state","=","completed"),("actual_start","<",end_dt),("actual_end",">",start_dt)]}
    def action_view_events(self):
        self.ensure_one(); return {"type":"ir.actions.act_window","name":_("Payroll Audit Events"),"res_model":"fleetone.payroll.event","view_mode":"list,form","domain":[("period_id","=",self.id)]}

    def action_print_register(self):
        self.ensure_one(); return self.env.ref("fleetone_payroll_time.action_report_payroll_register").report_action(self)
    def action_print_productivity(self):
        self.ensure_one(); return self.env.ref("fleetone_payroll_time.action_report_payroll_productivity").report_action(self)

    @api.model
    def _cron_validated_period_follow_up(self):
        today=fields.Date.context_today(self)
        periods=self.search([("state","=","validated"),("date_end","<",today)], limit=100)
        activity_type=self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not activity_type: return True
        model_id=self.env["ir.model"]._get_id(self._name)
        for rec in periods:
            summary=_("Payroll Period awaiting close")
            duplicate=self.env["mail.activity"].search_count([("res_model_id","=",model_id),("res_id","=",rec.id),("user_id","=",rec.responsible_user_id.id),("summary","=",summary)])
            if not duplicate:
                rec.activity_schedule(activity_type.id, user_id=rec.responsible_user_id.id, summary=summary, note=_("The payroll period ended and remains Validated. Review productivity and close it when payroll-time evidence is complete."))
        return True

