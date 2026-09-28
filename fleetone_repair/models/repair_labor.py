# -*- coding: utf-8 -*-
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

    @api.depends("hours", "rate")
    def _compute_amount(self):
        for rec in self:
            rec.amount = rec.hours * rec.rate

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
        records = super().create(vals_list)
        records._validate_labor()
        return records

    def write(self, vals):
        require_repair_user(self.env)
        if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Labor/Vendor evidence on Closed/Cancelled Repair Orders is immutable."))
        result = super().write(vals)
        self._validate_labor()
        return result

    def unlink(self):
        require_repair_user(self.env)
        if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Labor/Vendor evidence on Closed/Cancelled Repair Orders cannot be deleted."))
        return super().unlink()

    @api.constrains("work_type", "mechanic_id", "vendor_id", "hours", "rate", "job_id")
    def _validate_labor(self):
        for rec in self:
            if rec.hours < 0 or rec.rate < 0:
                raise ValidationError(_("Hours and Rate cannot be negative."))
            if rec.job_id.repair_order_id != rec.repair_order_id:
                raise ValidationError(_("Labor Job must belong to the same Repair Order."))
            if rec.work_type == "employee":
                if not rec.mechanic_id:
                    raise ValidationError(_("Mechanic is required for Employee labor."))
                if rec.vendor_id:
                    raise ValidationError(_("Vendor must be empty for Employee labor."))
                if not rec.mechanic_id.active or not rec.mechanic_id.is_mechanic:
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

