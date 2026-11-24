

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
    repair_type = fields.Selection([("inside", "Inside Repair"), ("outside", "Outside Repair")], default="inside", required=True, index=True)
    repair_location_id = fields.Many2one("fleetone.location", string="Job Repair Location", ondelete="restrict")
    vendor_id = fields.Many2one("fleetone.vendor", string="Job Vendor", ondelete="restrict", check_company=True)

    repair_code_id = fields.Many2one("fleetone.pm.repair.code", string="Repair Code", required=True, ondelete="restrict", index=True, domain="[('active','=',True)]")
    cost_code_id = fields.Many2one("fleetone.cost.code", string="Cost Code", ondelete="restrict", domain="[('active','=',True)]")
    assembly_code_id = fields.Many2one("fleetone.assembly.code", string="Assembly Code", ondelete="restrict", domain="[('company_id','=',company_id),('active','=',True)]")
    component_category_id = fields.Many2one("fleetone.component.category", string="Component Category (Optional)", ondelete="restrict", domain="[('active','=',True)]")
    component_registry_id = fields.Many2one(
        "fleetone.component.registry",
        string="Physical Component",
        ondelete="restrict",
        domain="[('company_id','=',company_id),('vehicle_id','=',vehicle_id),('state','=','installed'),('active','=',True)]",
        help="Optional specific installed serial/component being repaired. Assembly is classification; this field identifies the physical component.",
    )
    component_warranty_state = fields.Selection(
        [("unknown", "Unknown"), ("in_warranty", "In Warranty"), ("expired", "Expired"), ("review", "Review Evidence")],
        compute="_compute_component_warranty", string="Component Warranty",
    )
    component_warranty_message = fields.Text(compute="_compute_component_warranty", string="Component Warranty Review")
    component_warranty_reference = fields.Char(compute="_compute_component_warranty", string="Component Warranty Reference")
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

    @api.model
    def _prepare_repair_code_defaults(self, values):
        vals = dict(values)
        order = self.env["fleetone.repair.order"].browse(vals.get("repair_order_id")).exists() if vals.get("repair_order_id") else False
        if order:
            vals.setdefault("repair_type", order.repair_type)
            vals.setdefault("repair_location_id", order.location_id.id or False)
            if vals.get("repair_type") == "outside":
                vals.setdefault("vendor_id", order.vendor_id.id or False)
        code = self.env["fleetone.pm.repair.code"].browse(vals.get("repair_code_id")).exists() if vals.get("repair_code_id") else False
        if code:
            vals.setdefault("cost_code_id", code.cost_code_id.id if code.cost_code_id else False)
            vals.setdefault("assembly_code_id", code.assembly_code_id.id if code.assembly_code_id else False)
            vals.setdefault("component_category_id", code.component_category_id.id if code.component_category_id else False)
            vals.setdefault("standard_hours", code.estimated_hours or 0.0)
            vals.setdefault("description", code.instructions or False)
        return vals

    def _validate_job_operation(self):
        for job in self:
            if job.repair_type == "inside" and not job.repair_location_id:
                raise ValidationError(_("Inside Repair jobs require a Repair Location."))
            if job.repair_type == "outside" and not job.vendor_id:
                raise ValidationError(_("Outside Repair jobs require a Vendor."))
            for linked in (job.repair_location_id, job.vendor_id):
                if linked and linked.company_id and linked.company_id != job.company_id:
                    raise ValidationError(_("Job Location/Vendor must belong to the Repair company."))
            if job.vendor_id and (not job.vendor_id.active or not job.vendor_id.is_outside_repair_vendor):
                raise ValidationError(_("Job Vendor must be an active qualified outside-repair vendor."))
        return True

    @api.depends(
        "component_registry_id",
        "component_registry_id.warranty_start_date", "component_registry_id.warranty_end_date",
        "component_registry_id.warranty_limit_km", "component_registry_id.warranty_limit_hours",
        "component_registry_id.install_odometer_km", "component_registry_id.install_hours",
        "repair_order_id.open_date", "repair_order_id.odometer_snapshot", "repair_order_id.hour_snapshot",
    )
    def _compute_component_warranty(self):
        for rec in self:
            rec.component_warranty_state = "unknown"
            rec.component_warranty_message = False
            rec.component_warranty_reference = False
            component = rec.component_registry_id
            if not component:
                continue
            evaluation = component.fleetone_evaluate_warranty_at(
                as_of=rec.repair_order_id.open_date or fields.Datetime.now(),
                odometer=rec.repair_order_id.odometer_snapshot,
                hours=rec.repair_order_id.hour_snapshot,
            )
            rec.component_warranty_state = evaluation.get("state") or "unknown"
            rec.component_warranty_message = evaluation.get("message") or False
            rec.component_warranty_reference = evaluation.get("reference") or False

    @api.onchange("component_registry_id", "repair_order_id", "assembly_code_id")
    def _onchange_component_registry_id(self):
        for rec in self:
            rec._compute_component_warranty()
            if rec.component_registry_id and rec.component_registry_id.assembly_code_id and not rec.assembly_code_id:
                rec.assembly_code_id = rec.component_registry_id.assembly_code_id
            if rec.component_warranty_state in ("in_warranty", "review"):
                return {
                    "warning": {
                        "title": _("Component Warranty Review"),
                        "message": rec.component_warranty_message or _("Review component warranty evidence before proceeding."),
                    }
                }

    @api.onchange("repair_order_id")
    def _onchange_repair_order_defaults(self):
        for rec in self:
            if rec.repair_order_id:
                rec.repair_type = rec.repair_order_id.repair_type
                rec.repair_location_id = rec.repair_order_id.location_id
                rec.vendor_id = rec.repair_order_id.vendor_id if rec.repair_type == "outside" else False

    @api.onchange("repair_code_id")
    def _onchange_repair_code_id(self):
        for rec in self:
            code = rec.repair_code_id
            if code:
                rec.cost_code_id = code.cost_code_id
                rec.assembly_code_id = code.assembly_code_id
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
        normalized = [self._prepare_repair_code_defaults(vals) for vals in vals_list]
        for vals in normalized:
            order = self.env["fleetone.repair.order"].browse(vals.get("repair_order_id")).exists()
            if order.state in ("closed", "cancelled"):
                raise AccessError(_("Reopen the Repair Order before adding jobs."))
        records = super().create(normalized)
        records._validate_job()
        for rec in records:
            rec.repair_order_id._log_update("edited", _("Job created: %s") % rec.id)
        return records

    def write(self, vals):
        require_repair_user(self.env)
        if "repair_order_id" in vals and any(vals["repair_order_id"] != row.repair_order_id.id for row in self):
            raise AccessError(_("Detail lines cannot be moved to another Repair Order."))
        if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Jobs on Closed/Cancelled Repair Orders are immutable."))
        values = self._prepare_repair_code_defaults(vals) if vals.get("repair_code_id") else dict(vals)
        result = super().write(values)
        self._validate_job()
        for rec in self:
            rec.repair_order_id._log_update("edited", _("Job %s updated: %s") % (rec.id, values))
        return result

    def unlink(self):
        require_repair_user(self.env)
        if any(rec.repair_order_id.state not in ("draft", "open") for rec in self):
            raise AccessError(_("Jobs may only be deleted while the Repair Order is Draft/Open."))
        for rec in self:
            if self.env["fleetone.repair.part.transaction"].search_count([("job_id", "=", rec.id)], limit=1):
                raise AccessError(_("Job has part audit evidence and cannot be deleted."))
            rec.repair_order_id._log_update("edited", _("Job removed: %s") % rec.id)
        return super().unlink()

    @api.constrains("repair_code_id", "cost_code_id", "assembly_code_id", "component_category_id", "component_registry_id", "pm_schedule_id", "tickler_id")
    def _validate_job(self):
        for rec in self:
            order = rec.repair_order_id
            if rec.repair_code_id.company_id and rec.repair_code_id.company_id != order.company_id:
                raise ValidationError(_("Repair Code must be shared or company-compatible."))
            if rec.cost_code_id and rec.cost_code_id.company_id and rec.cost_code_id.company_id != order.company_id:
                raise ValidationError(_("Cost Code must be shared or company-compatible."))
            if rec.assembly_code_id and rec.assembly_code_id.company_id != order.company_id:
                raise ValidationError(_("Assembly Code must belong to the Repair Order company."))
            if rec.component_category_id and rec.component_category_id.company_id and rec.component_category_id.company_id != order.company_id:
                raise ValidationError(_("Component Category must be shared or company-compatible."))
            if rec.component_registry_id:
                component = rec.component_registry_id
                if component.company_id != order.company_id or component.vehicle_id != order.vehicle_id or component.state != "installed":
                    raise ValidationError(_("Physical Component must be installed on the Repair Order Unit and belong to the same Company."))
                if rec.assembly_code_id and component.assembly_code_id and component.assembly_code_id != rec.assembly_code_id:
                    raise ValidationError(_("Physical Component Assembly must match the Repair Job Assembly Code."))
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


