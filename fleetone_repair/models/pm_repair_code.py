

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_repair_viewer

class FleetOnePMRepairCode(models.Model):
    _inherit = "fleetone.pm.repair.code"

    repair_order_job_count = fields.Integer(compute="_compute_repair_job_count")
    is_tire_procedure = fields.Boolean(
        string="Tire Procedure",
        help="FleetWise reminder flag: completing this Repair Code may require a separate Tire lifecycle update in fleetone_tire.",
    )

    def _compute_repair_job_count(self):
        Job = self.env["fleetone.repair.job"]
        for rec in self:
            rec.repair_order_job_count = Job.search_count([("repair_code_id","=",rec.id)])

    def action_open_repair_jobs(self):
        self.ensure_one(); require_repair_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Repair Order Jobs"),
                "res_model":"fleetone.repair.job","view_mode":"list,form",
                "domain":[("repair_code_id","=",self.id)]}


