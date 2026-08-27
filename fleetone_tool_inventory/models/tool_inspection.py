# -*- coding: utf-8 -*-
"""Inspection/checklist evidence for serialized tools."""
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_tool_operation, require_tool_user, require_tool_viewer


class FleetOneToolInspection(models.Model):
    _name = "fleetone.tool.inspection"
    _description = "FleetOne Tool Inspection"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "inspection_date desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, ondelete="restrict", index=True, tracking=True)
    company_id = fields.Many2one("res.company", related="tool_id.company_id", store=True, readonly=True, index=True)
    inspection_date = fields.Datetime(required=True, default=fields.Datetime.now, index=True, tracking=True)
    inspection_type = fields.Selection([
        ("routine","Routine"),("pre_use","Pre-use"),("post_use","Post-use"),("incident","Incident / Damage"),("other","Other")
    ], default="routine", required=True, tracking=True)
    inspector_employee_id = fields.Many2one("hr.employee", string="Inspector", ondelete="restrict", tracking=True)
    result = fields.Selection([("pass","Pass"),("conditional","Conditional"),("fail","Fail")], readonly=True, copy=False, tracking=True)
    state = fields.Selection([("draft","Draft"),("completed","Completed"),("cancelled","Cancelled")], default="draft", required=True, readonly=True, copy=False, index=True, tracking=True)
    notes = fields.Text()
    line_ids = fields.One2many("fleetone.tool.inspection.item", "inspection_id", string="Checklist", copy=True)
    completed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    completed_at = fields.Datetime(readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_user(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name") in (False,"New",None): vals["name"]=self.env["ir.sequence"].next_by_code("fleetone.tool.inspection") or "New"
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        internal=is_internal_tool_operation(self.env)
        if not internal:
            require_tool_user(self.env)
            if {"state","result","completed_by_id","completed_at"}.intersection(vals):
                raise AccessError(_("Inspection result and lifecycle fields are controlled by actions."))
            if any(r.state != "draft" for r in self):
                raise AccessError(_("Completed or Cancelled inspections are locked."))
        return super().write(vals)

    def unlink(self):
        require_tool_user(self.env)
        if any(r.state != "draft" for r in self): raise UserError(_("Only Draft inspections can be deleted."))
        return super().unlink()

    def action_load_standard_checklist(self):
        require_tool_user(self.env)
        defaults=["Identification / serial readable","Housing / body condition","Guards and safety devices","Cable / battery / power condition","Calibration / certification label","Accessories / case complete"]
        for rec in self:
            if rec.state != "draft": raise UserError(_("Checklist can only be loaded on Draft inspections."))
            existing=set(rec.line_ids.mapped("checkpoint"))
            for text in defaults:
                if text not in existing:
                    self.env["fleetone.tool.inspection.item"].create({"inspection_id":rec.id,"checkpoint":text})
        return True

    def action_complete(self):
        require_tool_user(self.env)
        for rec in self:
            if rec.state != "draft": raise UserError(_("Only Draft inspections can be completed."))
            if not rec.line_ids: raise ValidationError(_("Add at least one checklist item before completion."))
            if any(not line.result for line in rec.line_ids): raise ValidationError(_("Every checklist item requires a Result."))
            if any(line.result == "fail" for line in rec.line_ids): result="fail"
            elif any(line.result == "attention" for line in rec.line_ids): result="conditional"
            else: result="pass"
            rec.with_context(**internal_context()).write({"state":"completed","result":result,"completed_by_id":self.env.user.id,"completed_at":fields.Datetime.now()})
            values={"last_inspection_date":fields.Date.context_today(rec)}
            if rec.tool_id.category_id and rec.tool_id.category_id.inspection_interval_days:
                values["maintenance_due_date"]=fields.Date.context_today(rec)+timedelta(days=rec.tool_id.category_id.inspection_interval_days)
            if result == "fail": values.update({"state":"maintenance","condition_state":"damaged"})
            rec.tool_id._internal_write(values)
            rec.tool_id._create_event("inspection", _("Inspection %(ref)s completed: %(result)s", ref=rec.name, result=result), source=rec)
        return True

    def action_cancel(self):
        require_tool_user(self.env)
        for rec in self:
            if rec.state != "draft": raise UserError(_("Only Draft inspections can be cancelled."))
            rec.with_context(**internal_context()).write({"state":"cancelled"})
        return True

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Inventory"),"res_model":"fleetone.tool.inventory","res_id":self.tool_id.id,"view_mode":"form","target":"current"}

    def action_open_inspection(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Inspection"),"res_model":self._name,"res_id":self.id,"view_mode":"form","target":"current"}


class FleetOneToolInspectionItem(models.Model):
    _name = "fleetone.tool.inspection.item"
    _description = "FleetOne Tool Inspection Checklist Item"
    _order = "sequence, id"

    inspection_id = fields.Many2one("fleetone.tool.inspection", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", related="inspection_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    checkpoint = fields.Char(required=True)
    result = fields.Selection([("ok","OK"),("attention","Needs Attention"),("fail","Fail"),("na","N/A")])
    note = fields.Char()

    def write(self, vals):
        if not is_internal_tool_operation(self.env) and any(r.inspection_id.state != "draft" for r in self):
            raise AccessError(_("Checklist items are locked after inspection completion."))
        return super().write(vals)

    def unlink(self):
        if any(r.inspection_id.state != "draft" for r in self): raise AccessError(_("Checklist items are locked after inspection completion."))
        return super().unlink()
