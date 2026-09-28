# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.addons.fleetone_repair.models.common import require_repair_user

class FleetOneRepairDuePMWizard(models.TransientModel):
    _name = "fleetone.repair.due.pm.wizard"
    _description = "Create Repair Order from Due PM"

    vehicle_id = fields.Many2one("fleet.vehicle", required=True, domain="[('fleetone_unit_id','!=',False)]")
    schedule_ids = fields.Many2many(
        "fleetone.vehicle.pm.schedule", string="Due PM",
        domain="[('vehicle_id','=',vehicle_id),('state','=','active'),('due_status','in',['due','overdue'])]",
    )

    def action_create_repair_order(self):
        self.ensure_one(); require_repair_user(self.env)
        if not self.schedule_ids:
            raise UserError(_("Select at least one Due PM Schedule."))
        schedule_ids = set()
        tasks = {}
        for trigger in self.schedule_ids:
            payload = trigger.get_service_package_payload()
            schedule_ids.update(payload.get("schedule_ids", []))
            for task in payload.get("tasks", []):
                tasks[task["schedule_id"]] = task
        schedules = self.env["fleetone.vehicle.pm.schedule"].browse(sorted(schedule_ids)).exists()
        commands = []
        seen_codes = set()
        for schedule in schedules:
            task = tasks.get(schedule.id, {})
            code_id = task.get("repair_code_id") or schedule.repair_code_id.id
            if not code_id or code_id in seen_codes:
                continue
            commands.append(Command.create({
                "repair_code_id": code_id,
                "pm_schedule_id": schedule.id,
                "cost_code_id": task.get("cost_code_id") or False,
                "standard_hours": task.get("estimated_hours") or 0.0,
                "description": schedule.repair_code_id.instructions or False,
            }))
            seen_codes.add(code_id)
        order = self.env["fleetone.repair.order"].create({
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.vehicle_id.company_id.id,
            "pm_schedule_ids": [Command.set(schedules.ids)],
            "job_ids": commands,
        })
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.order",
                "res_id": order.id, "view_mode": "form"}

