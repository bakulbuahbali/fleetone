# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_repair_manager, require_repair_user

class FleetOneRepairJob(models.Model):
    _name = "fleetone.repair.job"
    _description = "FleetOne Repair Order Job"
    _order = "sequence, id"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="repair_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="repair_order_id.vehicle_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", string="Repair Code", required=True, ondelete="restrict", index=True, domain="[('active','=',True)]")
    cost_code_id = fields.Many2one("fleetone.cost.code", string="Cost Code", ondelete="restrict", domain="[('active','=',True)]")
    component_category_id = fields.Many2one("fleetone.component.category", string="Assembly / Component", ondelete="restrict", domain="[('active','=',True)]")
    pm_schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", ondelete="restrict", domain="[('vehicle_id','=',vehicle_id),('state','=','active')]")
    tickler_id = fields.Many2one("fleetone.vehicle.tickler", ondelete="restrict", domain="[('vehicle_id','=',vehicle_id),('state','in',['draft','open'])]")
    description = fields.Html(sanitize=True)
    standard_hours = fields.Float(digits=(16, 2))
    is_tire_procedure = fields.Boolean(
        related="repair_code_id.is_tire_procedure", store=True, readonly=True,
        string="Tire Procedure",
    )
    completed = fields.Boolean(default=False)
    completed_at = fields.Datetime(readonly=True)
    labor_ids = fields.One2many("fleetone.repair.labor", "job_id")
    part_ids = fields.One2many("fleetone.repair.part", "job_id")
    labor_total = fields.Monetary(compute="_compute_totals", currency_field="currency_id", store=True)
    part_total = fields.Monetary(compute="_compute_totals", currency_field="currency_id", store=True)
    total_amount = fields.Monetary(compute="_compute_totals", currency_field="currency_id", store=True)
    currency_id = fields.Many2one(related="repair_order_id.currency_id", store=True, readonly=True)

    _order_pm_schedule_unique = models.Constraint(
        "UNIQUE(repair_order_id, pm_schedule_id)",
        "The same PM Schedule cannot be linked twice to one Repair Order.",
    )
    _order_tickler_unique = models.Constraint(
        "UNIQUE(repair_order_id, tickler_id)",
        "The same Tickler cannot be linked twice to one Repair Order.",
    )

    @api.onchange("repair_code_id")
    def _onchange_repair_code_id(self):
        for rec in self:
            code = rec.repair_code_id
            if code:
                rec.cost_code_id = code.cost_code_id
                rec.component_category_id = code.component_category_id
                rec.standard_hours = code.estimated_hours
                rec.description = code.instructions

    @api.depends("labor_ids.amount", "part_ids.subtotal")
    def _compute_totals(self):
        for rec in self:
            rec.labor_total = sum(rec.labor_ids.mapped("amount"))
            rec.part_total = sum(rec.part_ids.mapped("subtotal"))
            rec.total_amount = rec.labor_total + rec.part_total

    @api.model_create_multi
    def create(self, vals_list):
        require_repair_user(self.env)
        records = super().create(vals_list)
        records._validate_job()
        return records

    def write(self, vals):
        require_repair_user(self.env)
        if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Jobs on Closed/Cancelled Repair Orders are immutable."))
        result = super().write(vals)
        self._validate_job()
        return result

    def unlink(self):
        require_repair_user(self.env)
        if any(rec.repair_order_id.state not in ("draft", "open") for rec in self):
            raise AccessError(_("Jobs may only be deleted while the Repair Order is Draft/Open."))
        return super().unlink()

    @api.constrains("repair_code_id", "cost_code_id", "component_category_id", "pm_schedule_id", "tickler_id")
    def _validate_job(self):
        for rec in self:
            order = rec.repair_order_id
            if rec.repair_code_id.company_id and rec.repair_code_id.company_id != order.company_id:
                raise ValidationError(_("Repair Code must be shared or company-compatible."))
            if rec.cost_code_id and rec.cost_code_id.company_id and rec.cost_code_id.company_id != order.company_id:
                raise ValidationError(_("Cost Code must be shared or company-compatible."))
            if rec.component_category_id and rec.component_category_id.company_id and rec.component_category_id.company_id != order.company_id:
                raise ValidationError(_("Assembly / Component must be shared or company-compatible."))
            if rec.pm_schedule_id and rec.pm_schedule_id.vehicle_id != order.vehicle_id:
                raise ValidationError(_("PM Schedule must belong to the Repair Order Unit."))
            if rec.tickler_id and rec.tickler_id.vehicle_id != order.vehicle_id:
                raise ValidationError(_("Tickler must belong to the Repair Order Unit."))

    def action_mark_completed(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.repair_order_id.state not in (
                "open", "in_progress", "waiting_parts", "waiting_vendor", "ready_to_close"
            ):
                raise AccessError(_("A Repair Job can only be completed on an active Repair Order."))
            if rec.completed:
                continue
            rec.write({"completed": True, "completed_at": fields.Datetime.now()})
            rec.repair_order_id._log_update("job_completed", _("Job %s completed.") % rec.repair_code_id.display_name)
        return True

    def action_reopen_job(self):
        require_repair_manager(self.env)
        for rec in self:
            if rec.repair_order_id.state in ("closed", "cancelled"):
                raise AccessError(_("Closed/Cancelled Repair Orders cannot reopen a Job."))
            rec.write({"completed": False, "completed_at": False})
            rec.repair_order_id._log_update(
                "edited", _("Job %s reopened by Repair Manager.") % rec.repair_code_id.display_name
            )
        return True

    def action_open_repair_order(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.order",
                "res_id": self.repair_order_id.id, "view_mode": "form"}

