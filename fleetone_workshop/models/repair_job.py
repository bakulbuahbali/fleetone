# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetOneRepairJob(models.Model):
    _inherit = "fleetone.repair.job"

    workshop_assignment_ids = fields.One2many("fleetone.workshop.assignment", "repair_job_id", string="Workshop Assignments", readonly=True)
    workshop_assignment_count = fields.Integer(compute="_compute_workshop_assignment_count")

    def _compute_workshop_assignment_count(self):
        for rec in self:
            rec.workshop_assignment_count = len(rec.workshop_assignment_ids)

    def action_view_workshop_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Workshop Assignments"),
            "res_model": "fleetone.workshop.assignment",
            "view_mode": "list,calendar,form",
            "domain": [("repair_job_id", "=", self.id)],
            "context": {"default_repair_job_id": self.id},
        }

