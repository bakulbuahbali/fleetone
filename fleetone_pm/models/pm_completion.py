# -*- coding: utf-8 -*-
"""Immutable PM completion evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _PM_INTERNAL_TOKEN, require_pm_viewer


class FleetOnePMCompletion(models.Model):
    _name = "fleetone.pm.completion"
    _description = "FleetOne PM Completion History"
    _inherit = ["mail.thread"]
    _order = "completion_date desc, id desc"

    name = fields.Char(required=True, default="New", readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", required=True, ondelete="restrict", readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, ondelete="restrict", readonly=True, index=True)
    pm_group_id = fields.Many2one("fleetone.pm.group", ondelete="restrict", readonly=True, index=True)
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", ondelete="restrict", readonly=True, index=True)
    repair_code = fields.Char(required=True, readonly=True, index=True, string='Repair Code Text')
    service_level = fields.Integer(readonly=True, index=True)
    evidence_type = fields.Selection(
        [("baseline", "Historical Baseline"), ("completion", "PM Completion")],
        required=True,
        default="completion",
        readonly=True,
        index=True,
    )
    frequency = fields.Selection([( "each", "EACH — Recurring"), ("at", "AT — One Time")], readonly=True)
    schedule_type = fields.Selection([( "floating", "FLOATING"), ("regular", "REGULAR")], readonly=True)
    completion_date = fields.Date(required=True, readonly=True, index=True)
    actual_miles = fields.Float(digits=(16, 2), readonly=True)
    actual_hours = fields.Float(digits=(16, 2), readonly=True)
    actual_fuel = fields.Float(digits=(16, 2), readonly=True)
    actual_other = fields.Float(digits=(16, 2), readonly=True)
    due_date_snapshot = fields.Date(readonly=True)
    due_miles_snapshot = fields.Float(digits=(16, 2), readonly=True)
    due_hours_snapshot = fields.Float(digits=(16, 2), readonly=True)
    due_fuel_snapshot = fields.Float(digits=(16, 2), readonly=True)
    due_other_snapshot = fields.Float(digits=(16, 2), readonly=True)
    completed_by_id = fields.Many2one("res.users", string="Recorded By", required=True, readonly=True)
    source_model = fields.Char(readonly=True, index=True)
    source_res_id = fields.Integer(readonly=True, index=True)
    source_reference = fields.Char(readonly=True, index=True)
    note = fields.Text(readonly=True)

    policy_distance_uom = fields.Char(readonly=True)
    service_policy_snapshot = fields.Boolean(readonly=True, default=False)
    policy_product_id = fields.Many2one('product.product', readonly=True, ondelete='restrict')
    policy_interval_months = fields.Integer(readonly=True)
    policy_interval_days = fields.Integer(readonly=True)
    policy_interval_miles = fields.Float(readonly=True)
    policy_interval_hours = fields.Float(readonly=True)
    policy_interval_fuel = fields.Float(readonly=True)
    policy_interval_other = fields.Float(readonly=True)

    @api.model
    def _create_from_schedule(self, values):
        schedule = self.env["fleetone.vehicle.pm.schedule"].browse(values.get("schedule_id")).exists()
        if not schedule:
            raise ValidationError(_("A valid Unit PM Schedule is required for PM Completion evidence."))
        vals = dict(values)
        vals.update(policy_distance_uom=schedule._service_distance_uom(), service_policy_snapshot=schedule.service_policy_enabled, policy_product_id=schedule.service_product_id.id or False)
        for key in ('months', 'days', 'miles', 'hours', 'fuel', 'other'):
            vals['policy_interval_' + key] = schedule['interval_' + key]
        vals.update({
            "name": self.env["ir.sequence"].next_by_code("fleetone.pm.completion") or "New",
            "company_id": schedule.company_id.id,
            "vehicle_id": schedule.vehicle_id.id,
            "pm_group_id": schedule.pm_group_id.id if schedule.pm_group_id else False,
            "repair_code_id": schedule.repair_code_id.id if schedule.repair_code_id else False,
            "repair_code": schedule.repair_code,
            "service_level": schedule.service_level,
            "frequency": schedule.frequency,
            "schedule_type": schedule.schedule_type,
            "evidence_type": vals.get("evidence_type") or "completion",
            "completed_by_id": vals.get("completed_by_id") or self.env.user.id,
        })
        return self.with_context(_fleetone_pm_internal_token=_PM_INTERNAL_TOKEN).create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_pm_internal_token") is not _PM_INTERNAL_TOKEN:
            raise AccessError(_("PM Completion history can only be created by the controlled PM completion workflow."))
        return super().create(vals_list)

    def write(self, vals):
        raise UserError(_("PM Completion history is immutable. Create a new completion/correction record instead."))

    def unlink(self):
        raise UserError(_("PM Completion history cannot be deleted."))

    def action_open_schedule(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleetone.vehicle.pm.schedule", "res_id": self.schedule_id.id, "view_mode": "form"}

    def action_open_vehicle(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form"}

    def action_open_source(self):
        self.ensure_one(); require_pm_viewer(self.env)
        if not self.source_model or not self.source_res_id or self.source_model not in self.env:
            raise UserError(_("The source document model is not available in this database."))
        record = self.env[self.source_model].browse(self.source_res_id).exists()
        if not record:
            raise UserError(_("The source document no longer exists or is outside your access scope."))
        record.check_access("read")
        return {"type": "ir.actions.act_window", "res_model": self.source_model, "res_id": record.id, "view_mode": "form"}
