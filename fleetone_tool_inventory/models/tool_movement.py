# -*- coding: utf-8 -*-
"""Posted storage movement evidence for serialized tools."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal_tool_operation, require_tool_viewer


class FleetOneToolMovement(models.Model):
    _name = "fleetone.tool.movement"
    _description = "FleetOne Tool Storage Movement"
    _order = "movement_datetime desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True)
    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, ondelete="restrict", index=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    movement_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    movement_type = fields.Selection([
        ("receive", "Receive"), ("transfer", "Transfer"), ("correction", "Count Correction"),
        ("return", "Return to Storage"), ("other", "Other"),
    ], required=True, default="transfer", index=True, readonly=True)
    from_stock_location_id = fields.Many2one("stock.location", string="From Stock Location", readonly=True, ondelete="restrict")
    to_stock_location_id = fields.Many2one("stock.location", string="To Stock Location", readonly=True, ondelete="restrict")
    from_fleetone_location_id = fields.Many2one("fleetone.location", string="From FleetOne Location", readonly=True, ondelete="restrict")
    to_fleetone_location_id = fields.Many2one("fleetone.location", string="To FleetOne Location", readonly=True, ondelete="restrict")
    reason = fields.Text(required=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self:self.env.user, readonly=True, ondelete="restrict")
    state = fields.Selection([("posted", "Posted")], default="posted", required=True, readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_tool_operation(self.env):
            raise AccessError(_("Tool Movements are posted only by controlled Tool Inventory workflows."))
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            if vals.get("name") in (False,"New",None):
                vals["name"]=self.env["ir.sequence"].next_by_code("fleetone.tool.movement") or "New"
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        raise AccessError(_("Posted Tool Movement evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Posted Tool Movement evidence is immutable."))

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Inventory"),"res_model":"fleetone.tool.inventory","res_id":self.tool_id.id,"view_mode":"form","target":"current"}

    def action_open_movement(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Movement"),"res_model":self._name,"res_id":self.id,"view_mode":"form","target":"current"}
