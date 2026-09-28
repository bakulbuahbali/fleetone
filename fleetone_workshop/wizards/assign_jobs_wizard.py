# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from ..models.common import require_workshop_planner


class FleetOneWorkshopAssignWizard(models.TransientModel):
    _name = "fleetone.workshop.assign.wizard"
    _description = "Assign Repair Jobs to Workshop"

    workshop_order_id = fields.Many2one("fleetone.workshop.order", required=True, readonly=True)
    repair_job_ids = fields.Many2many("fleetone.repair.job", string="Repair Jobs", required=True)
    mechanic_id = fields.Many2one("fleetone.driver", required=True, domain="[('is_mechanic','=',True),('active','=',True),('company_id','=',company_id)]")
    team_id = fields.Many2one("fleetone.workshop.team", domain="[('site_id','=',site_id),('active','=',True)]")
    bay_id = fields.Many2one("fleetone.workshop.bay", domain="[('site_id','=',site_id),('active','=',True),('unavailable','=',False)]")
    shift_id = fields.Many2one("fleetone.workshop.shift", domain="[('site_id','=',site_id),('active','=',True)]")
    site_id = fields.Many2one(related="workshop_order_id.site_id", readonly=True)
    company_id = fields.Many2one(related="workshop_order_id.company_id", readonly=True)
    planned_start = fields.Datetime(required=True)
    planned_end = fields.Datetime(required=True)
    distribute_standard_hours = fields.Boolean(default=True, string="Use Repair Standard Hours")

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        order = self.env["fleetone.workshop.order"].browse(values.get("workshop_order_id") or self.env.context.get("default_workshop_order_id"))
        if order:
            unassigned = order.repair_order_id.job_ids.filtered(lambda j: not j.workshop_assignment_ids.filtered(lambda a: a.state != "cancelled"))
            values.update({
                "repair_job_ids": [(6, 0, unassigned.ids)],
                "bay_id": order.bay_id.id,
                "team_id": order.team_id.id,
                "shift_id": order.company_id.fleetone_workshop_default_shift_id.id if order.company_id.fleetone_workshop_default_shift_id.site_id == order.site_id else False,
                "planned_start": order.planned_start,
                "planned_end": order.planned_end,
            })
        return values

    @api.constrains("planned_start", "planned_end")
    def _check_window(self):
        for rec in self:
            if rec.planned_start and rec.planned_end and rec.planned_end <= rec.planned_start:
                raise ValidationError(_("Planned End must be after Planned Start."))

    def action_confirm(self):
        self.ensure_one()
        require_workshop_planner(self.env)
        if not self.repair_job_ids:
            raise UserError(_("Select at least one Repair Job."))
        Assignment = self.env["fleetone.workshop.assignment"]
        for job in self.repair_job_ids:
            existing = Assignment.search([("workshop_order_id", "=", self.workshop_order_id.id), ("repair_job_id", "=", job.id), ("state", "!=", "cancelled")], limit=1)
            if existing:
                continue
            Assignment.create({
                "workshop_order_id": self.workshop_order_id.id,
                "repair_job_id": job.id,
                "mechanic_id": self.mechanic_id.id,
                "team_id": self.team_id.id,
                "bay_id": self.bay_id.id or self.workshop_order_id.bay_id.id,
                "shift_id": self.shift_id.id,
                "planned_start": self.planned_start,
                "planned_end": self.planned_end,
                "planned_hours": job.standard_hours if self.distribute_standard_hours else 0.0,
            })
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_id.id, "view_mode": "form", "target": "current"}

