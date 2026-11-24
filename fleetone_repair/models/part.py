

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_repair_viewer

class FleetOnePart(models.Model):
    _inherit = "fleetone.part"

    repair_usage_count = fields.Integer(compute="_compute_repair_usage_count")

    def _compute_repair_usage_count(self):
        Line = self.env["fleetone.repair.part"]
        for part in self:
            part.repair_usage_count = Line.search_count([("part_id","=",part.id)])

    def action_view_repair_usage(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Repair Part Usage"),
                "res_model":"fleetone.repair.part","view_mode":"list,form",
                "domain":[("part_id","=",self.id)]}


