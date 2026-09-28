# -*- coding: utf-8 -*-
"""Driver training/certification evidence reclaimed from fleetone_driver."""

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FleetOneDriverTraining(models.Model):
    _name = "fleetone.driver.training"
    _description = "FleetOne Driver Training"
    _inherit = ["mail.thread", "mail.activity.mixin", "fleetone.license.cert.access.mixin"]
    _order = "date desc, id desc"
    _rec_name = "name"

    driver_id = fields.Many2one("fleetone.driver", required=True, index=True, ondelete="restrict", tracking=True)
    employee_id = fields.Many2one("hr.employee", required=True, index=True, ondelete="restrict", tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    active = fields.Boolean(default=True, index=True, tracking=True)
    date = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    training_type = fields.Selection(
        [
            ("orientation", "Orientation / Induction"),
            ("defensive_driving", "Defensive Driving"),
            ("safety", "Safety"),
            ("hazmat", "Hazardous Materials"),
            ("compliance", "Compliance"),
            ("technical", "Technical"),
            ("refresher", "Refresher"),
            ("other", "Other"),
        ],
        required=True,
        default="safety",
        index=True,
        tracking=True,
    )
    certification_type_id = fields.Many2one(
        "fleetone.certification.type",
        string="Certification Type",
        ondelete="restrict",
        tracking=True,
        help="Optional certification classification represented by this completed training.",
    )
    provider = fields.Char(tracking=True)
    provider_partner_id = fields.Many2one("res.partner", string="Training Provider", tracking=True)
    location = fields.Char(tracking=True)
    duration_hours = fields.Float(tracking=True)
    cost = fields.Monetary(currency_field="currency_id", tracking=True)
    currency_id = fields.Many2one("res.currency", required=True, default=lambda self: self.env.company.currency_id)
    valid_until = fields.Date(index=True, tracking=True)
    is_expired = fields.Boolean(compute="_compute_is_expired", store=True, index=True)
    reference = fields.Char(index=True, tracking=True)
    attachment_ids = fields.Many2many(
        "ir.attachment",
        "fleetone_driver_training_attachment_rel",
        "training_id",
        "attachment_id",
        string="Training Evidence",
    )
    name = fields.Char(compute="_compute_name", store=True)
    notes = fields.Text()
    state = fields.Selection(
        [("draft", "Draft"), ("done", "Completed"), ("cancel", "Cancelled")],
        default="draft",
        required=True,
        index=True,
        tracking=True,
    )
    time_id = fields.Integer(
        string="Time Tracker Record ID",
        copy=False,
        readonly=True,
        help="Compatibility handoff ID for addon #28 payroll/time. No reverse dependency is introduced here.",
    )

    @api.depends("valid_until")
    def _compute_is_expired(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.is_expired = bool(record.valid_until and record.valid_until < today)

    @api.depends("driver_id", "training_type", "date", "reference")
    def _compute_name(self):
        labels = dict(self._fields["training_type"].selection)
        for record in self:
            parts = [record.driver_id.name or "", labels.get(record.training_type, ""), str(record.date or "")]
            if record.reference:
                parts.append(record.reference)
            record.name = " - ".join(part for part in parts if part) or _("Driver Training")

    @api.constrains("cost")
    def _constrains_cost(self):
        for record in self:
            if record.cost < 0:
                raise ValidationError(_("Training Cost cannot be negative."))

    @api.constrains("duration_hours")
    def _constrains_duration_hours(self):
        for record in self:
            if record.duration_hours < 0:
                raise ValidationError(_("Training Duration cannot be negative."))

    @api.constrains("date", "valid_until")
    def _constrains_valid_until(self):
        for record in self:
            if record.date and record.valid_until and record.valid_until < record.date:
                raise ValidationError(_("Valid Until cannot be earlier than the Training Date."))

    @api.constrains("driver_id", "employee_id", "company_id")
    def _check_driver_company(self):
        for record in self:
            if record.driver_id.company_id != record.company_id:
                raise ValidationError(_("Driver Training and Driver Profile must belong to the same company."))
            if record.driver_id.employee_id != record.employee_id:
                raise ValidationError(_("Employee does not match the selected FleetOne Driver Profile."))

    def _time_tracker_model_loaded(self):
        return "fleetone.driver.time" in self.env.registry.models

    def _prepare_time_tracker_vals(self):
        self.ensure_one()
        return {
            "driver_id": self.driver_id.id,
            "employee_id": self.employee_id.id,
            "company_id": self.company_id.id,
            "date": self.date,
            "time_type": "training",
            "hours": self.duration_hours,
            "description": self.name,
            "notes": self.notes,
        }

    def _sync_time_tracker_create_or_update(self):
        """Forward-compatible hook used only after the later Time addon is loaded."""
        if not self._time_tracker_model_loaded():
            return False
        Time = self.env["fleetone.driver.time"]
        for record in self.filtered(lambda rec: rec.state == "done"):
            vals = record._prepare_time_tracker_vals()
            time_record = Time.browse(record.time_id).exists() if record.time_id else Time
            if time_record:
                time_record.write(vals)
            else:
                time_record = Time.create(vals)
                record.write({"time_id": time_record.id})
        return True

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for record in self:
            if record.driver_id:
                record.employee_id = record.driver_id.employee_id
                record.company_id = record.driver_id.company_id
                record.currency_id = record.driver_id.company_id.currency_id

    @api.model_create_multi
    def create(self, vals_list):
        Driver = self.env["fleetone.driver"]
        for vals in vals_list:
            driver = Driver.browse(vals.get("driver_id")) if vals.get("driver_id") else Driver
            if not driver and vals.get("employee_id"):
                driver = Driver.search([("employee_id", "=", vals["employee_id"])], limit=1)
            if not driver:
                raise ValidationError(_("A FleetOne Driver Profile is required for training evidence."))
            vals["driver_id"] = driver.id
            vals["employee_id"] = driver.employee_id.id
            vals["company_id"] = driver.company_id.id
            vals.setdefault("currency_id", driver.company_id.currency_id.id)
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        state_change = "state" in vals
        if state_change and not self._lc_has_internal_lifecycle_token():
            raise UserError(_("Training State is action-controlled. Use the workflow buttons."))
        if "active" in vals and not self._lc_has_internal_lifecycle_token():
            self._lc_require_manager()
        if "driver_id" in vals:
            driver = self.env["fleetone.driver"].browse(vals["driver_id"])
            vals["employee_id"] = driver.employee_id.id
            vals["company_id"] = driver.company_id.id
        result = super().write(vals)
        if state_change and vals.get("state") == "done":
            self._sync_time_tracker_create_or_update()
        return result

    def unlink(self):
        self._lc_require_manager()
        if any(record.state != "draft" or record.attachment_ids for record in self):
            raise UserError(_("Completed/cancelled training evidence must be archived by business policy, not deleted."))
        return super().unlink()

    def action_done(self):
        self._lc_require_officer()
        # The write() hook performs the forward Time Tracker synchronization once.
        self._lc_internal().write({"state": "done"})
        return True

    def action_cancel(self):
        self._lc_require_manager()
        self._lc_internal().write({"state": "cancel"})
        return True

    def action_reset_to_draft(self):
        self._lc_require_officer()
        self._lc_internal().write({"state": "draft"})
        return True

    def action_open_driver(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Driver"),
            "res_model": "fleetone.driver",
            "res_id": self.driver_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_record(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.name,
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "current",
        }

    @api.model
    def _cron_refresh_driver_training_expiry(self):
        records = self.sudo().search([("state", "=", "done"), ("valid_until", "!=", False)])
        if records:
            records._compute_is_expired()
        return True

