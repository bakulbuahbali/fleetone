# -*- coding: utf-8 -*-
"""Calibration evidence and due-date control."""
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_tool_operation, require_tool_user, require_tool_viewer


class FleetOneToolCalibration(models.Model):
    _name = "fleetone.tool.calibration"
    _description = "FleetOne Tool Calibration"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "calibration_date desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, ondelete="restrict", index=True, tracking=True)
    company_id = fields.Many2one("res.company", related="tool_id.company_id", store=True, readonly=True, index=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    calibration_date = fields.Date(required=True, default=fields.Date.context_today, index=True, tracking=True)
    next_due_date = fields.Date(index=True, tracking=True)
    provider_id = fields.Many2one("res.partner", string="Calibration Provider", ondelete="restrict", tracking=True)
    certificate_reference = fields.Char(tracking=True)
    result = fields.Selection([("pass","Pass"),("limited","Limited Use"),("fail","Fail")], tracking=True)
    amount = fields.Monetary(currency_field="currency_id", tracking=True)
    cost_code_id = fields.Many2one("fleetone.cost.code", ondelete="restrict", tracking=True)
    notes = fields.Text()
    state = fields.Selection([("draft","Draft"),("completed","Completed"),("cancelled","Cancelled")], default="draft", required=True, readonly=True, copy=False, index=True, tracking=True)
    completed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    completed_at = fields.Datetime(readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_user(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name") in (False,"New",None): vals["name"]=self.env["ir.sequence"].next_by_code("fleetone.tool.calibration") or "New"
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_tool_operation(self.env):
            require_tool_user(self.env)
            if {"state","completed_by_id","completed_at"}.intersection(vals): raise AccessError(_("Calibration lifecycle fields are controlled by actions."))
            if any(r.state != "draft" for r in self): raise AccessError(_("Completed or Cancelled calibrations are locked."))
        return super().write(vals)

    def unlink(self):
        require_tool_user(self.env)
        if any(r.state != "draft" for r in self): raise UserError(_("Only Draft calibrations can be deleted."))
        return super().unlink()

    @api.constrains("amount")
    def _check_amount(self):
        for rec in self:
            if rec.amount < 0: raise ValidationError(_("Calibration Amount cannot be negative."))

    def action_complete(self):
        require_tool_user(self.env)
        for rec in self:
            if rec.state != "draft": raise UserError(_("Only Draft calibrations can be completed."))
            if not rec.result: raise ValidationError(_("Calibration Result is required."))
            due=rec.next_due_date
            if not due and rec.tool_id.category_id and rec.tool_id.category_id.calibration_interval_days:
                due=rec.calibration_date+timedelta(days=rec.tool_id.category_id.calibration_interval_days)
            rec.with_context(**internal_context()).write({"state":"completed","next_due_date":due,"completed_by_id":self.env.user.id,"completed_at":fields.Datetime.now()})
            tool_vals={"calibration_due_date":due}
            if rec.result == "fail": tool_vals.update({"state":"maintenance","condition_state":"unserviceable"})
            rec.tool_id._internal_write(tool_vals)
            rec.tool_id._create_event("calibration", _("Calibration %(ref)s completed: %(result)s", ref=rec.name, result=rec.result), source=rec)
        return True

    def action_cancel(self):
        require_tool_user(self.env)
        for rec in self:
            if rec.state != "draft": raise UserError(_("Only Draft calibrations can be cancelled."))
            rec.with_context(**internal_context()).write({"state":"cancelled"})
        return True

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Inventory"),"res_model":"fleetone.tool.inventory","res_id":self.tool_id.id,"view_mode":"form","target":"current"}

    def action_open_calibration(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Calibration"),"res_model":self._name,"res_id":self.id,"view_mode":"form","target":"current"}
