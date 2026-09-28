# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    workshop_skill_ids = fields.Many2many(
        "fleetone.workshop.skill", "fleetone_driver_workshop_skill_rel", "driver_id", "skill_id",
        string="Workshop Skills", domain="['|',('company_id','=',False),('company_id','=',company_id)]",
    )
    workshop_assignment_ids = fields.One2many("fleetone.workshop.assignment", "mechanic_id", string="Workshop Assignments", readonly=True)
    workshop_assignment_count = fields.Integer(compute="_compute_workshop_metrics")
    workshop_approved_hours = fields.Float(compute="_compute_workshop_metrics", digits=(16, 2))

    def _compute_workshop_metrics(self):
        Time = self.env["fleetone.workshop.time.entry"]
        for rec in self:
            rec.workshop_assignment_count = len(rec.workshop_assignment_ids)
            rec.workshop_approved_hours = sum(Time.search([("mechanic_id", "=", rec.id), ("state", "=", "approved")]).mapped("duration_hours"))

    def action_view_workshop_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Workshop Assignments"),
            "res_model": "fleetone.workshop.assignment", "view_mode": "list,calendar,pivot,graph,form",
            "domain": [("mechanic_id", "=", self.id)],
            "context": {"search_default_my_open": 1},
        }

