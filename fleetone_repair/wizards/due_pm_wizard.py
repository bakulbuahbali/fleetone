

# -*- coding: utf-8 -*-
from collections import defaultdict
from odoo import fields, models, _, Command
from odoo.exceptions import UserError
from ..models.common import require_repair_user

class FleetOneRepairDuePMWizard(models.TransientModel):
    _name = "fleetone.repair.due.pm.wizard"
    _description = "Create Repair Orders from Selected PM Schedules"

    repair_type = fields.Selection([("inside", "Inside Repair"), ("outside", "Outside Repair")], required=True,
        default=lambda self: self.env["fleetone.repair.order"]._default_repair_type())
    vendor_id = fields.Many2one("fleetone.vendor", domain="[('active','=',True),('is_outside_repair_vendor','=',True)]")
    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit Filter", domain="[('fleetone_unit_id','!=',False)]")
    schedule_ids = fields.Many2many("fleetone.vehicle.pm.schedule", string="Selected PM",
        domain="[('state','=','active'),'|',('due_status','in',['due_soon','due','overdue']),('service_attention','=','upcoming')] + ([('vehicle_id','=',vehicle_id)] if vehicle_id else [])")

    def action_create_repair_order(self):
        self.ensure_one()
        require_repair_user(self.env)
        if not self.schedule_ids:
            raise UserError(_("Select at least one PM Schedule."))
        self.schedule_ids.check_access("read")
        by_unit = defaultdict(lambda: self.env["fleetone.vehicle.pm.schedule"])
        for trigger in self.schedule_ids:
            if trigger.state != "active" or (self.vehicle_id and trigger.vehicle_id != self.vehicle_id):
                raise UserError(_("Selected PM schedules must be active and match the optional Unit filter."))
            schedules = trigger.browse(trigger.get_service_package_payload().get("schedule_ids", []))
            if any(s.vehicle_id != trigger.vehicle_id or s.company_id != trigger.company_id for s in schedules):
                raise UserError(_("PM package contains an incompatible Unit or company."))
            by_unit[trigger.vehicle_id.id] |= schedules.filtered(lambda s: s.state == "active")
        orders = self.env["fleetone.repair.order"]
        Job = self.env["fleetone.repair.job"]
        for vehicle_id in sorted(by_unit):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.repair.generation.unit", vehicle_id))
            schedules = by_unit[vehicle_id]
            existing = Job.search([("pm_schedule_id", "in", schedules.ids),
                ("repair_order_id.state", "not in", ["closed", "cancelled"])])
            orders |= existing.mapped("repair_order_id")
            new_schedules = schedules - existing.mapped("pm_schedule_id")
            if not new_schedules:
                continue
            commands = [Command.create({"repair_code_id": s.repair_code_id.id,
                "pm_schedule_id": s.id}) for s in new_schedules]
            if any(not s.repair_code_id for s in new_schedules):
                raise UserError(_("Every PM schedule must have a Repair Code."))
            if existing:
                order = existing.sorted("id")[0].repair_order_id
                order.write({"job_ids": commands, "pm_schedule_ids": [Command.link(s.id) for s in new_schedules]})
            else:
                unit = self.env["fleet.vehicle"].browse(vehicle_id)
                order = orders.create({"vehicle_id": unit.id, "company_id": unit.company_id.id, "repair_type": self.repair_type,
                    "vendor_id": self.vendor_id.id if self.repair_type == "outside" else False,
                    "pm_schedule_ids": [Command.set(new_schedules.ids)], "job_ids": commands})
            orders |= order
        if len(orders) == 1:
            return {"type": "ir.actions.act_window", "res_model": orders._name, "res_id": orders.id, "view_mode": "form"}
        return {"type": "ir.actions.act_window", "name": _("PM Repair Orders"), "res_model": orders._name,
                "view_mode": "list,form", "domain": [("id", "in", orders.ids)]}


