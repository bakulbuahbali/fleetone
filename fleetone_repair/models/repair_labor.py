

# -*- coding: utf-8 -*-
import math

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_repair_user

class FleetOneRepairLabor(models.Model):
    _name = "fleetone.repair.labor"
    _description = "FleetOne Repair Labor / Vendor Cost"
    _order = "work_date, id"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, ondelete="cascade", index=True)
    job_id = fields.Many2one("fleetone.repair.job", required=True, ondelete="cascade", domain="[('repair_order_id','=',repair_order_id)]")
    company_id = fields.Many2one(related="repair_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="repair_order_id.vehicle_id", store=True, readonly=True, index=True)
    work_type = fields.Selection([("employee", "Employee / Mechanic"), ("vendor", "Outside Vendor")], required=True, default="employee", index=True)
    mechanic_id = fields.Many2one(
        "fleetone.driver",
        string="Mechanic",
        ondelete="restrict",
        check_company=True,
        domain="[('active','=',True),('is_mechanic','=',True)]",
        help="Canonical FleetOne mechanic profile. Eligibility and RO Billing Rate are owned by fleetone_driver.",
    )
    employee_id = fields.Many2one(
        "hr.employee",
        related="mechanic_id.employee_id",
        store=True,
        readonly=True,
        string="HR Employee",
    )
    vendor_id = fields.Many2one("fleetone.vendor", ondelete="restrict", check_company=True, domain="[('active','=',True),('is_outside_repair_vendor','=',True)]")
    work_date = fields.Date(default=fields.Date.context_today, required=True)
    hours = fields.Float(digits=(16, 2), required=True, default=0.0)
    rate = fields.Monetary(currency_field="currency_id", required=True, default=0.0)
    amount = fields.Monetary(compute="_compute_amount", currency_field="currency_id", store=True)
    currency_id = fields.Many2one(related="repair_order_id.currency_id", store=True, readonly=True)
    vendor_reference = fields.Char()
    note = fields.Text()
    amount_mode = fields.Selection([("hourly", "Hours × Rate"), ("fixed", "Fixed Vendor Invoice")], default="hourly", required=True)
    fixed_amount = fields.Monetary(currency_field="currency_id")

    @api.depends("hours", "rate", "work_type", "amount_mode", "fixed_amount")
    def _compute_amount(self):
        for rec in self:
            rec.amount = rec.fixed_amount if rec.work_type == "vendor" and rec.amount_mode == "fixed" else rec.hours * rec.rate

    @api.onchange("job_id")
    def _onchange_job_defaults(self):
        for rec in self:
            if rec.job_id:
                rec.repair_order_id = rec.job_id.repair_order_id
                rec.work_type = "vendor" if rec.job_id.repair_type == "outside" else "employee"
                rec.vendor_id = rec.job_id.vendor_id if rec.work_type == "vendor" else False
                if rec.work_type == "vendor":
                    rec.mechanic_id = False
                    rec.rate = rec.vendor_id.labor_rate or 0.0
                else:
                    rec.amount_mode = "hourly"
                    rec.rate = rec.mechanic_id.ro_billing_rate or 0.0

    @api.onchange("mechanic_id")
    def _onchange_mechanic_id(self):
        for rec in self:
            if rec.mechanic_id and rec.work_type == "employee":
                rec.rate = rec.mechanic_id.ro_billing_rate or 0.0

    @api.onchange("vendor_id")
    def _onchange_vendor_id(self):
        for rec in self:
            if rec.vendor_id:
                rec.rate = rec.vendor_id.labor_rate or 0.0

    @api.model_create_multi
    def create(self, vals_list):
        require_repair_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            job = self.env["fleetone.repair.job"].browse(vals.get("job_id")).exists()
            if job:
                vals.setdefault("repair_order_id", job.repair_order_id.id)
                vals.setdefault("work_type", "vendor" if job.repair_type == "outside" else "employee")
                if vals.get("work_type") == "vendor":
                    vals.setdefault("vendor_id", job.vendor_id.id or False)
            if vals.get("work_type", "employee") == "employee" and vals.get("mechanic_id") and "rate" not in vals:
                vals["rate"] = self.env["fleetone.driver"].browse(vals["mechanic_id"]).ro_billing_rate
            order = self.env["fleetone.repair.order"].browse(vals.get("repair_order_id")).exists()
            if order.state in ("closed", "cancelled"):
                raise AccessError(_("Reopen the Repair Order before adding labor."))
            if vals.get("work_type") == "vendor" and vals.get("vendor_id") and "rate" not in vals:
                vals["rate"] = self.env["fleetone.vendor"].browse(vals["vendor_id"]).labor_rate
            prepared.append(vals)
        records = super().create(prepared)
        records._validate_labor()
        for rec in records:
            rec.repair_order_id._log_update("edited", _("Labor line created: %s") % rec.id)
        return records

    def write(self, vals):
        require_repair_user(self.env)
        if "repair_order_id" in vals and any(vals["repair_order_id"] != row.repair_order_id.id for row in self):
            raise AccessError(_("Detail lines cannot be moved to another Repair Order."))
        if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Labor/Vendor evidence on Closed/Cancelled Repair Orders is immutable."))
        result = super().write(vals)
        self._validate_labor()
        for rec in self:
            rec.repair_order_id._log_update("edited", _("Labor line %s updated: %s") % (rec.id, vals))
        return result

    def unlink(self):
        require_repair_user(self.env)
        if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Labor/Vendor evidence on Closed/Cancelled Repair Orders cannot be deleted."))
        for rec in self:
            rec.repair_order_id._log_update("edited", _("Labor line removed: %s") % rec.id)
        return super().unlink()

    @api.constrains("work_type", "mechanic_id", "vendor_id", "hours", "rate", "job_id", "amount_mode", "fixed_amount", "repair_order_id")
    def _validate_labor(self):
        for rec in self:
            if any(not math.isfinite(v) or v < 0 for v in (rec.hours, rec.rate, rec.fixed_amount)):
                raise ValidationError(_("Hours and Rate cannot be negative."))
            if rec.job_id.repair_order_id != rec.repair_order_id:
                raise ValidationError(_("Labor Job must belong to the same Repair Order."))
            if rec.work_type == "employee":
                if rec.amount_mode != "hourly":
                    raise ValidationError(_("Employee labor uses Hours × Rate."))
                if not rec.mechanic_id:
                    raise ValidationError(_("Mechanic is required for Employee labor."))
                if rec.vendor_id:
                    raise ValidationError(_("Vendor must be empty for Employee labor."))
                if not rec.mechanic_id.active or not rec.mechanic_id.is_mechanic or rec.mechanic_id.state != "active":
                    raise ValidationError(_("Selected Driver/Employee profile is not an active FleetOne Mechanic."))
                if rec.mechanic_id.company_id != rec.company_id:
                    raise ValidationError(_("Mechanic must belong to the Repair Order company."))
            else:
                if not rec.vendor_id:
                    raise ValidationError(_("Outside Vendor is required for Vendor labor."))
                if rec.mechanic_id:
                    raise ValidationError(_("Mechanic must be empty for Vendor labor."))
                if rec.vendor_id.company_id != rec.company_id or not rec.vendor_id.is_outside_repair_vendor:
                    raise ValidationError(_("Vendor must be a qualified company-compatible Outside Repair Vendor."))

    def action_open_job(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.job",
                "res_id": self.job_id.id, "view_mode": "form"}


