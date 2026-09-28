# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from .common import require_repair_viewer, require_repair_user
from odoo.fields import Command

class FleetOneVehiclePMSchedule(models.Model):
    _inherit = "fleetone.vehicle.pm.schedule"

    repair_order_count = fields.Integer(compute="_compute_repair_order_count")

    def _compute_repair_order_count(self):
        Order = self.env["fleetone.repair.order"]
        for rec in self:
            rec.repair_order_count = Order.search_count([("pm_schedule_ids", "in", rec.id)])

    def action_view_repair_orders(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Orders"),
            "res_model": "fleetone.repair.order",
            "view_mode": "list,form",
            "domain": [("pm_schedule_ids", "in", self.id)],
        }

    def action_create_repair_order(self):
        self.ensure_one()
        require_repair_user(self.env)
        if self.state != "active":
            raise UserError(_("Only an Active PM Schedule can create a Repair Order."))
        payload = self.get_service_package_payload()
        schedules = self.browse(payload.get("schedule_ids", [])).exists()
        commands = []
        seen_codes = set()
        for task in payload.get("tasks", []):
            code_id = task.get("repair_code_id")
            if not code_id or code_id in seen_codes:
                continue
            schedule = self.browse(task["schedule_id"])
            commands.append(Command.create({
                "repair_code_id": code_id,
                "pm_schedule_id": schedule.id,
                "cost_code_id": task.get("cost_code_id") or False,
                "standard_hours": task.get("estimated_hours") or 0.0,
                "description": schedule.repair_code_id.instructions or False,
            }))
            seen_codes.add(code_id)
        order = self.env["fleetone.repair.order"].create({
            "company_id": self.company_id.id,
            "vehicle_id": self.vehicle_id.id,
            "pm_schedule_ids": [Command.set(schedules.ids)],
            "job_ids": commands,
        })
        return {"type": "ir.actions.act_window", "name": _("Repair Order"),
                "res_model": "fleetone.repair.order", "res_id": order.id,
                "view_mode": "form", "target": "current"}

