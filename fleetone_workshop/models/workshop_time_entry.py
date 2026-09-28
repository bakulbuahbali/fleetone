# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import current_mechanic, require_workshop_manager, require_workshop_supervisor, require_workshop_technician


class FleetOneWorkshopTimeEntry(models.Model):
    _name = "fleetone.workshop.time.entry"
    _description = "FleetOne Workshop Time Entry"
    _order = "work_date desc, start_datetime desc, id desc"

    assignment_id = fields.Many2one("fleetone.workshop.assignment", required=True, ondelete="restrict", index=True)
    workshop_order_id = fields.Many2one(related="assignment_id.workshop_order_id", store=True, readonly=True, index=True)
    repair_order_id = fields.Many2one(related="assignment_id.repair_order_id", store=True, readonly=True, index=True)
    repair_job_id = fields.Many2one(related="assignment_id.repair_job_id", store=True, readonly=True, index=True)
    company_id = fields.Many2one(related="assignment_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="assignment_id.vehicle_id", store=True, readonly=True, index=True)
    mechanic_id = fields.Many2one(related="assignment_id.mechanic_id", store=True, readonly=True, index=True)
    work_date = fields.Date(default=fields.Date.context_today, required=True, index=True)
    start_datetime = fields.Datetime(required=True)
    end_datetime = fields.Datetime()
    duration_hours = fields.Float(compute="_compute_duration_hours", store=True, digits=(16, 2))
    rate_snapshot = fields.Monetary(currency_field="currency_id", readonly=True, copy=False)
    amount = fields.Monetary(compute="_compute_amount", currency_field="currency_id", store=True)
    currency_id = fields.Many2one(related="repair_order_id.currency_id", store=True, readonly=True)
    state = fields.Selection([("draft", "Draft"), ("submitted", "Submitted"), ("approved", "Approved"), ("void", "Void")], default="draft", required=True, copy=False, index=True)
    repair_labor_id = fields.Many2one("fleetone.repair.labor", readonly=True, copy=False, ondelete="restrict")
    description = fields.Text()
    approved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    void_reason = fields.Text(readonly=True, copy=False)

    @api.depends("start_datetime", "end_datetime")
    def _compute_duration_hours(self):
        for rec in self:
            rec.duration_hours = max((rec.end_datetime - rec.start_datetime).total_seconds() / 3600.0, 0.0) if rec.start_datetime and rec.end_datetime else 0.0

    @api.depends("duration_hours", "rate_snapshot")
    def _compute_amount(self):
        for rec in self:
            rec.amount = rec.duration_hours * rec.rate_snapshot

    @api.model_create_multi
    def create(self, vals_list):
        require_workshop_technician(self.env)
        records = super().create(vals_list)
        records._validate_technician_ownership()
        records._validate_time_entry()
        return records

    def write(self, vals):
        internal = self.env.context.get("_fleetone_workshop_time_state")
        if not internal:
            require_workshop_technician(self.env)
            self._validate_technician_ownership()
            if {"state", "repair_labor_id", "approved_by_id", "approved_at", "rate_snapshot", "void_reason"}.intersection(vals):
                raise AccessError(_("Time approval/evidence fields are workflow-controlled."))
            if any(rec.state != "draft" for rec in self):
                raise AccessError(_("Only Draft time entries can be edited."))
        result = super().write(vals)
        self._validate_time_entry()
        return result

    def unlink(self):
        require_workshop_manager(self.env)
        if any(rec.state != "draft" for rec in self):
            raise AccessError(_("Only Draft time entries can be deleted."))
        return super().unlink()

    def _validate_technician_ownership(self):
        if self.env.user.has_group("fleetone_workshop.group_fleetone_workshop_supervisor"):
            return
        mechanic = current_mechanic(self.env)
        if not mechanic or any(rec.mechanic_id != mechanic for rec in self):
            raise AccessError(_("Technicians may record time only for their own assignments."))

    @api.constrains("assignment_id", "start_datetime", "end_datetime")
    def _validate_time_entry(self):
        for rec in self:
            if rec.assignment_id.state == "cancelled":
                raise ValidationError(_("Time cannot be recorded on a Cancelled assignment."))
            if rec.end_datetime and rec.end_datetime <= rec.start_datetime:
                raise ValidationError(_("Time Entry End must be after Start."))
            if rec.duration_hours > 24:
                raise ValidationError(_("A single Workshop Time Entry cannot exceed 24 hours."))

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_workshop_time_state=True).write({"state": state, **extra})

    def action_stop_now(self):
        self._validate_technician_ownership()
        for rec in self:
            if rec.state != "draft" or rec.end_datetime:
                raise UserError(_("Only an open Draft time entry can be stopped."))
            rec.write({"end_datetime": fields.Datetime.now()})
        return True

    def action_submit(self):
        self._validate_technician_ownership()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft time entries can be submitted."))
            if not rec.end_datetime or rec.duration_hours <= 0:
                raise UserError(_("Stop the time entry and ensure duration is greater than zero before submitting."))
            rec._set_state("submitted")
        return True

    def action_approve(self):
        require_workshop_supervisor(self.env)
        Labor = self.env["fleetone.repair.labor"]
        for rec in self:
            if rec.state != "submitted":
                raise UserError(_("Only Submitted time entries can be approved."))
            if rec.repair_order_id.state in ("closed", "cancelled"):
                raise UserError(_("Repair Order is Closed/Cancelled; Workshop time cannot be posted."))
            rate = rec.mechanic_id.ro_billing_rate or 0.0
            labor = Labor.create({
                "repair_order_id": rec.repair_order_id.id,
                "job_id": rec.repair_job_id.id,
                "work_type": "employee",
                "mechanic_id": rec.mechanic_id.id,
                "work_date": rec.work_date,
                "hours": rec.duration_hours,
                "rate": rate,
                "note": _("Workshop Time Entry %s") % rec.id,
            })
            rec._set_state("approved", repair_labor_id=labor.id, rate_snapshot=rate, approved_by_id=self.env.user.id, approved_at=fields.Datetime.now())
            rec.workshop_order_id._log_event("time_approved", _("Approved %.2f hours for %s.") % (rec.duration_hours, rec.mechanic_id.display_name), assignment=rec.assignment_id)
        return True

    def action_void(self):
        require_workshop_manager(self.env)
        for rec in self:
            if rec.state == "void":
                continue
            if rec.repair_order_id.state in ("closed", "cancelled"):
                raise UserError(_("Approved time linked to Closed/Cancelled Repair evidence cannot be voided."))
            if rec.repair_labor_id:
                rec.repair_labor_id.unlink()
            rec._set_state("void", repair_labor_id=False, void_reason=rec.void_reason or _("Voided by Workshop Manager."))
            rec.workshop_order_id._log_event("time_voided", rec.void_reason or _("Workshop time entry voided."), assignment=rec.assignment_id)
        return True

    def action_open_assignment(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.assignment", "res_id": self.assignment_id.id, "view_mode": "form"}

    def action_open_repair_labor(self):
        self.ensure_one()
        if not self.repair_labor_id:
            raise UserError(_("No Repair Labor evidence has been posted yet."))
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.labor", "res_id": self.repair_labor_id.id, "view_mode": "form"}

