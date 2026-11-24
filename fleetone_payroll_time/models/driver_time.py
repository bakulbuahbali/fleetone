# -*- coding: utf-8 -*-
"""FleetWise Time Tracker handoff reclaimed from FleetOne Driver into addon #28."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import has_internal_token, require_payroll_manager, require_payroll_user


class FleetOneDriverTime(models.Model):
    _name = "fleetone.driver.time"
    _description = "FleetOne Driver Time Tracker"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"
    _rec_name = "display_name"

    # Exact 15-field Driver #7 handoff contract is preserved.
    active = fields.Boolean(default=True, index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    date = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    description = fields.Char(tracking=True)
    display_name = fields.Char(compute="_compute_display_name", store=True, index=True)
    driver_id = fields.Many2one("fleetone.driver", required=True, ondelete="restrict", index=True, tracking=True, check_company=True)
    duration_mode = fields.Selection([("hours", "Hours Only"), ("range", "Start / End Datetime")], required=True, default="hours", tracking=True)
    employee_id = fields.Many2one("hr.employee", ondelete="set null", index=True, tracking=True)
    end_datetime = fields.Datetime(tracking=True)
    hours = fields.Float(required=True, default=0.0, digits=(16, 2), tracking=True)
    name = fields.Char(copy=False, readonly=True, default="New", index=True, tracking=True)
    notes = fields.Text()
    start_datetime = fields.Datetime(tracking=True)
    state = fields.Selection(
        [("draft", "Draft"), ("confirmed", "Confirmed"), ("approved", "Approved"), ("cancelled", "Cancelled")],
        required=True,
        default="draft",
        copy=False,
        index=True,
        tracking=True,
    )
    time_type = fields.Selection(
        [("training", "Training"), ("vacation", "Vacation / Leave"), ("sick", "Sick Time"), ("admin", "Administrative"), ("other", "Other")],
        required=True,
        default="other",
        index=True,
        tracking=True,
    )

    # Additive owner fields. They do not change the Driver #7 public contract.
    reason_id = fields.Many2one("fleetone.payroll.reason", ondelete="restrict", tracking=True, domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    period_id = fields.Many2one("fleetone.payroll.period", ondelete="restrict", index=True, tracking=True, check_company=True)
    approved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    currency_id = fields.Many2one(related="company_id.currency_id", store=True, readonly=True)

    _driver_time_name_company_uniq = models.Constraint(
        "UNIQUE(company_id, name)",
        "Time Tracker reference must be unique per company.",
    )

    @api.depends("name", "driver_id", "date", "time_type")
    def _compute_display_name(self):
        labels = dict(self._fields["time_type"].selection)
        for rec in self:
            parts = [rec.name if rec.name and rec.name != "New" else "", rec.driver_id.name or "", labels.get(rec.time_type, ""), str(rec.date or "")]
            rec.display_name = " - ".join(part for part in parts if part) or _("Time Tracker")

    @api.onchange("duration_mode")
    def _onchange_duration_mode(self):
        for rec in self:
            if rec.duration_mode == "hours":
                rec.start_datetime = False
                rec.end_datetime = False

    @api.onchange("start_datetime", "end_datetime", "duration_mode")
    def _onchange_range_compute_hours(self):
        for rec in self:
            if rec.duration_mode == "range" and rec.start_datetime and rec.end_datetime:
                rec.hours = max((rec.end_datetime - rec.start_datetime).total_seconds() / 3600.0, 0.0)

    @api.onchange("driver_id")
    def _onchange_driver_set_employee(self):
        for rec in self:
            if rec.driver_id:
                rec.employee_id = rec.driver_id.employee_id
                rec.company_id = rec.driver_id.company_id

    @api.onchange("reason_id")
    def _onchange_reason_id(self):
        for rec in self:
            if rec.reason_id:
                rec.time_type = rec.reason_id.time_type

    @api.constrains("hours", "duration_mode", "start_datetime", "end_datetime")
    def _check_hours_and_range(self):
        for rec in self:
            if rec.hours <= 0:
                raise ValidationError(_("Time Tracker Hours must be greater than zero."))
            if rec.duration_mode == "range":
                if not rec.start_datetime or not rec.end_datetime:
                    raise ValidationError(_("Start and End Datetime are required for Range duration mode."))
                if rec.end_datetime <= rec.start_datetime:
                    raise ValidationError(_("End Datetime must be later than Start Datetime."))
                expected = (rec.end_datetime - rec.start_datetime).total_seconds() / 3600.0
                if abs(expected - rec.hours) > 0.01:
                    raise ValidationError(_("Hours must match the Start / End Datetime range."))
            elif rec.start_datetime or rec.end_datetime:
                raise ValidationError(_("Start / End Datetime must be empty when Duration Mode is Hours Only."))

    @api.constrains("company_id", "driver_id")
    def _check_company_consistency(self):
        for rec in self:
            if rec.driver_id.company_id != rec.company_id:
                raise ValidationError(_("Time Tracker and Driver must belong to the same company."))
            if rec.employee_id and rec.driver_id.employee_id != rec.employee_id:
                raise ValidationError(_("HR Employee must match the selected FleetOne Driver."))
            if rec.period_id and rec.period_id.company_id != rec.company_id:
                raise ValidationError(_("Payroll Period and Time Tracker must belong to the same company."))
            if rec.period_id and not (rec.period_id.date_start <= rec.date <= rec.period_id.date_end):
                raise ValidationError(_("Time Tracker date must fall inside the linked Payroll Period."))

    def _normalize_duration_vals(self, vals):
        vals = dict(vals)
        mode = vals.get("duration_mode")
        if not mode and len(self) == 1:
            mode = self.duration_mode
        mode = mode or "hours"
        if mode == "hours":
            if "duration_mode" in vals:
                vals["start_datetime"] = False
                vals["end_datetime"] = False
        else:
            start = fields.Datetime.to_datetime(vals.get("start_datetime", self.start_datetime if len(self) == 1 else False))
            end = fields.Datetime.to_datetime(vals.get("end_datetime", self.end_datetime if len(self) == 1 else False))
            if start and end:
                vals["hours"] = max((end - start).total_seconds() / 3600.0, 0.0)
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        if not has_internal_token(self.env):
            require_payroll_user(self.env)
        Sequence = self.env["ir.sequence"]
        Driver = self.env["fleetone.driver"]
        prepared = []
        for raw in vals_list:
            vals = dict(raw)
            driver = Driver.browse(vals.get("driver_id")) if vals.get("driver_id") else Driver
            if not driver and vals.get("employee_id"):
                driver = Driver.search([("employee_id", "=", vals["employee_id"])], limit=1)
            if not driver:
                raise ValidationError(_("A FleetOne Driver is required for Time Tracker entries."))
            vals["driver_id"] = driver.id
            vals["employee_id"] = driver.employee_id.id
            vals["company_id"] = driver.company_id.id
            vals.setdefault("name", Sequence.with_company(driver.company_id).next_by_code("fleetone.driver.time") or "New")
            if vals.get("reason_id"):
                reason = self.env["fleetone.payroll.reason"].browse(vals["reason_id"])
                vals["time_type"] = reason.time_type
            dummy = self.browse()
            # Create-side normalization is intentionally explicit for manual maintainability.
            if vals.get("duration_mode", "hours") == "hours":
                vals["start_datetime"] = False
                vals["end_datetime"] = False
            elif vals.get("start_datetime") and vals.get("end_datetime"):
                start = fields.Datetime.to_datetime(vals["start_datetime"])
                end = fields.Datetime.to_datetime(vals["end_datetime"])
                vals["hours"] = max((end - start).total_seconds() / 3600.0, 0.0)
            prepared.append(vals)
        records = super().create(prepared)
        records._check_hours_and_range()
        records._check_company_consistency()
        return records

    def write(self, vals):
        internal = has_internal_token(self.env)
        if not internal:
            require_payroll_user(self.env)
            if "state" in vals or {"approved_by_id", "approved_at"}.intersection(vals):
                raise AccessError(_("Time Tracker workflow/evidence fields are action-controlled."))
            if any(rec.state in ("approved", "cancelled") for rec in self):
                raise AccessError(_("Approved or Cancelled Time Tracker entries are locked. Use a Manager workflow action."))
            if any(rec.period_id and rec.period_id.state == "closed" for rec in self):
                raise AccessError(_("Time Tracker entries linked to a Closed Payroll Period are immutable."))
        vals = dict(vals)
        if "driver_id" in vals:
            driver = self.env["fleetone.driver"].browse(vals["driver_id"])
            vals["employee_id"] = driver.employee_id.id
            vals["company_id"] = driver.company_id.id
        if vals.get("reason_id"):
            vals["time_type"] = self.env["fleetone.payroll.reason"].browse(vals["reason_id"]).time_type
        if len(self) == 1:
            vals = self._normalize_duration_vals(vals)
        result = super().write(vals)
        self._check_hours_and_range()
        self._check_company_consistency()
        return result

    def unlink(self):
        require_payroll_manager(self.env)
        if any(rec.state != "draft" or (rec.period_id and rec.period_id.state != "draft") for rec in self):
            raise AccessError(_("Only Draft Time Tracker entries outside locked periods can be deleted."))
        return super().unlink()

    def action_confirm(self):
        require_payroll_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise ValidationError(_("Only Draft Time Tracker entries can be confirmed."))
            rec._check_hours_and_range()
            rec._check_company_consistency()
        from .common import internal
        internal(self).write({"state": "confirmed"})
        return True

    def action_approve(self):
        require_payroll_manager(self.env)
        for rec in self:
            if rec.state != "confirmed":
                raise ValidationError(_("Only Confirmed Time Tracker entries can be approved."))
            if rec.period_id and rec.period_id.state == "closed":
                raise ValidationError(_("A Time Tracker entry in a Closed Payroll Period cannot be approved again."))
        from .common import internal
        internal(self).write({"state": "approved", "approved_by_id": self.env.user.id, "approved_at": fields.Datetime.now()})
        return True

    def action_cancel(self):
        require_payroll_user(self.env)
        if any(rec.state == "approved" for rec in self):
            require_payroll_manager(self.env)
        if any(rec.period_id and rec.period_id.state == "closed" for rec in self):
            raise AccessError(_("Time Tracker entries in a Closed Payroll Period cannot be cancelled."))
        from .common import internal
        internal(self).write({"state": "cancelled"})
        return True

    def action_reset_to_draft(self):
        require_payroll_manager(self.env)
        if any(rec.period_id and rec.period_id.state == "closed" for rec in self):
            raise AccessError(_("Time Tracker entries in a Closed Payroll Period cannot be reset."))
        from .common import internal
        internal(self).write({"state": "draft", "approved_by_id": False, "approved_at": False})
        return True

    def action_open_driver(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.driver", "res_id": self.driver_id.id, "view_mode": "form"}

    def action_open_period(self):
        self.ensure_one()
        if not self.period_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "fleetone.payroll.period", "res_id": self.period_id.id, "view_mode": "form"}

