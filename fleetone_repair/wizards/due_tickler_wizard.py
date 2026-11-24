

# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError
from odoo.fields import Command
from odoo.addons.fleetone_repair.models.common import require_repair_user

class FleetOneRepairDueTicklerWizard(models.TransientModel):
    _name = "fleetone.repair.due.tickler.wizard"
    _description = "Create Repair Order from Due Ticklers"

    repair_type = fields.Selection([("inside", "Inside Repair"), ("outside", "Outside Repair")], required=True,
        default=lambda self: self.env["fleetone.repair.order"]._default_repair_type())
    vendor_id = fields.Many2one("fleetone.vendor", domain="[('active','=',True),('is_outside_repair_vendor','=',True)]")
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, domain="[('fleetone_unit_id','!=',False)]")
    repair_order_id = fields.Many2one("fleetone.repair.order", readonly=True)
    tickler_ids = fields.Many2many(
        "fleetone.vehicle.tickler", string="Due Ticklers",
        domain="[('vehicle_id','=',vehicle_id),('state','=','open'),('status','in',['warning','due','overdue','escalated'])]",
    )

    def action_create_repair_order(self):
        self.ensure_one(); require_repair_user(self.env)
        if not self.tickler_ids:
            raise UserError(_("Select at least one Due Tickler."))
        selected = self.tickler_ids
        selected.check_access("read")
        if any(t.vehicle_id != self.vehicle_id or t.state != "open" for t in selected):
            raise UserError(_("Only Open findings for this Unit can be selected."))
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)", ("fleetone.repair.generation.unit", self.vehicle_id.id))
        jobs = self.env["fleetone.repair.job"].search([("tickler_id", "in", selected.ids),
            ("repair_order_id.state", "not in", ["closed", "cancelled"])])
        new = selected - jobs.mapped("tickler_id")
        order = self.repair_order_id or (jobs.sorted("id")[0].repair_order_id if jobs else False)
        if order and (order.vehicle_id != self.vehicle_id or order.state in ("closed", "cancelled")):
            raise UserError(_("The target Repair Order must be active for the selected Unit."))
        commands = [Command.create({"repair_code_id": t.repair_code_id.id, "tickler_id": t.id,
            "description": t.description or t.name}) for t in new]
        if any(not t.repair_code_id for t in new):
            raise UserError(_("Each finding needs a Repair Code."))
        if not order:
            order = self.env["fleetone.repair.order"].create({"vehicle_id": self.vehicle_id.id,
                "company_id": self.vehicle_id.company_id.id, "repair_type": self.repair_type,
                "vendor_id": self.vendor_id.id if self.repair_type == "outside" else False,
                "tickler_ids": [Command.set(new.ids)], "job_ids": commands})
        elif new:
            order.write({"tickler_ids": [Command.link(t.id) for t in new], "job_ids": commands})
        orders = jobs.mapped("repair_order_id") | order
        if len(orders) == 1:
            return {"type":"ir.actions.act_window","res_model":orders._name,"res_id":orders.id,"view_mode":"form"}
        return {"type":"ir.actions.act_window","res_model":orders._name,"view_mode":"list,form","domain":[("id","in",orders.ids)]}


