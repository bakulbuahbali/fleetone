# -*- coding: utf-8 -*-
"""Serialized physical count with controlled location correction."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_tool_operation, require_tool_manager, require_tool_user, require_tool_viewer


class FleetOneToolPhysicalCount(models.Model):
    _name = "fleetone.tool.physical.count"
    _description = "FleetOne Tool Physical Count"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "count_date desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self:self.env.company, index=True, tracking=True)
    stock_location_id = fields.Many2one("stock.location", required=True, ondelete="restrict", tracking=True, domain="[('usage','=','internal'), '|', ('company_id','=',False), ('company_id','=',company_id)]")
    count_date = fields.Datetime(required=True, default=fields.Datetime.now, index=True, tracking=True)
    responsible_user_id = fields.Many2one("res.users", required=True, default=lambda self:self.env.user, ondelete="restrict", tracking=True, string='Tool Physical Count Owner')
    state = fields.Selection([("draft","Draft"),("in_progress","In Progress"),("confirmed","Confirmed"),("cancelled","Cancelled")], default="draft", required=True, readonly=True, copy=False, index=True, tracking=True)
    line_ids = fields.One2many("fleetone.tool.physical.count.line", "count_id", string="Count Lines", copy=False)
    expected_count = fields.Integer(compute="_compute_counts")
    present_count = fields.Integer(compute="_compute_counts")
    missing_count = fields.Integer(compute="_compute_counts")
    wrong_location_count = fields.Integer(compute="_compute_counts")
    notes = fields.Text()
    confirmed_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    confirmed_at = fields.Datetime(readonly=True, copy=False)

    @api.depends("line_ids", "line_ids.result")
    def _compute_counts(self):
        for rec in self:
            rec.expected_count=len(rec.line_ids)
            rec.present_count=len(rec.line_ids.filtered(lambda l:l.result=="present"))
            rec.missing_count=len(rec.line_ids.filtered(lambda l:l.result=="missing"))
            rec.wrong_location_count=len(rec.line_ids.filtered(lambda l:l.result=="wrong_location"))

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_user(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name") in (False,"New",None): vals["name"]=self.env["ir.sequence"].next_by_code("fleetone.tool.count") or "New"
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_tool_operation(self.env):
            require_tool_user(self.env)
            if {"state","confirmed_by_id","confirmed_at"}.intersection(vals): raise AccessError(_("Physical Count lifecycle fields are controlled by actions."))
            if any(r.state in ("confirmed","cancelled") for r in self): raise AccessError(_("Confirmed or Cancelled counts are locked."))
        return super().write(vals)

    def unlink(self):
        require_tool_manager(self.env)
        if any(r.state != "draft" for r in self): raise UserError(_("Only Draft physical counts can be deleted."))
        return super().unlink()

    def action_start_count(self):
        require_tool_user(self.env)
        Tool=self.env["fleetone.tool.inventory"]
        for rec in self:
            if rec.state != "draft": raise UserError(_("Only Draft counts can be started."))
            tools=Tool.search([("company_id","=",rec.company_id.id),("active","=",True),("stock_location_id","=",rec.stock_location_id.id),("state","not in",("retired",))])
            rec.line_ids.unlink()
            self.env["fleetone.tool.physical.count.line"].create([{"count_id":rec.id,"tool_id":tool.id,"expected_location_id":rec.stock_location_id.id} for tool in tools]) if tools else None
            rec.with_context(**internal_context()).write({"state":"in_progress"})
        return True

    def action_confirm(self):
        require_tool_manager(self.env)
        for rec in self:
            if rec.state != "in_progress": raise UserError(_("Only In Progress counts can be confirmed."))
            if not rec.line_ids: raise ValidationError(_("The count has no Tool lines."))
            if any(not line.result for line in rec.line_ids): raise ValidationError(_("Every count line requires a Result."))
            for line in rec.line_ids:
                if line.result == "wrong_location":
                    if not line.counted_location_id: raise ValidationError(_("Wrong Location lines require a Counted Location."))
                    line.tool_id._move_storage(line.counted_location_id, line.tool_id.fleetone_location_id, _("Physical count correction from %s") % rec.name, movement_type="correction", movement_datetime=rec.count_date)
                line.tool_id._create_event("count", _("Physical count %(count)s: %(result)s", count=rec.name, result=line.result), source=rec)
            rec.with_context(**internal_context()).write({"state":"confirmed","confirmed_by_id":self.env.user.id,"confirmed_at":fields.Datetime.now()})
        return True

    def action_cancel(self):
        require_tool_manager(self.env)
        for rec in self:
            if rec.state == "confirmed": raise UserError(_("A confirmed physical count cannot be cancelled."))
            rec.with_context(**internal_context()).write({"state":"cancelled"})
        return True


class FleetOneToolPhysicalCountLine(models.Model):
    _name = "fleetone.tool.physical.count.line"
    _description = "FleetOne Tool Physical Count Line"
    _order = "id"

    count_id = fields.Many2one("fleetone.tool.physical.count", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", related="count_id.company_id", store=True, readonly=True, index=True)
    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, ondelete="restrict", index=True)
    expected_location_id = fields.Many2one("stock.location", readonly=True, ondelete="restrict")
    result = fields.Selection([("present","Present"),("missing","Missing"),("wrong_location","Wrong Location")])
    counted_location_id = fields.Many2one("stock.location", ondelete="restrict", domain="[('usage','=','internal'), '|', ('company_id','=',False), ('company_id','=',company_id)]")
    note = fields.Char()

    _uniq_count_tool = models.Constraint("UNIQUE(count_id, tool_id)", "A Tool may appear only once in one Physical Count.")

    def write(self, vals):
        if not is_internal_tool_operation(self.env) and any(r.count_id.state != "in_progress" for r in self): raise AccessError(_("Count Lines are editable only while the count is In Progress."))
        return super().write(vals)

    def unlink(self):
        if any(r.count_id.state not in ("draft","in_progress") for r in self): raise AccessError(_("Count Lines are locked after confirmation."))
        return super().unlink()

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Inventory"),"res_model":"fleetone.tool.inventory","res_id":self.tool_id.id,"view_mode":"form","target":"current"}
