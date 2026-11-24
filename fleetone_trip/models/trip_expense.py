



# -*- coding: utf-8 -*-
"""Operational Trip expenses. Accounting posting stays outside addon #27."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_trip_operation, require_trip_manager, require_trip_user, require_trip_viewer


class FleetOneTripExpense(models.Model):
    _name = "fleetone.trip.expense"
    _description = "FleetOne Trip Expense"
    _order = "expense_date desc, id desc"

    trip_id = fields.Many2one("fleetone.trip", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="trip_id.company_id", store=True, readonly=True, index=True)
    currency_id = fields.Many2one(related="company_id.currency_id", store=True, readonly=True)
    name = fields.Char(string="Expense", required=True)
    expense_type = fields.Selection(
        [
            ("toll", "Toll"), ("parking", "Parking"), ("meal", "Meal"),
            ("lodging", "Lodging"), ("fuel_external", "External Fuel"),
            ("permit", "Permit / Fee"), ("other", "Other"),
        ],
        default="other",
        required=True,
        index=True,
    )
    expense_date = fields.Datetime(default=fields.Datetime.now, required=True, index=True)
    vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Vendor",
        ondelete="restrict",
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
    )
    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Cost Code",
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    amount = fields.Monetary(currency_field="currency_id", required=True)
    receipt_reference = fields.Char()
    note = fields.Text()
    state = fields.Selection(
        [("draft", "Draft"), ("approved", "Approved"), ("rejected", "Rejected")],
        default="draft",
        required=True,
        readonly=True,
        copy=False,
        index=True,
    )
    approved_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    rejection_reason = fields.Text(readonly=True, copy=False)

    _trip_expense_amount_non_negative = models.Constraint(
        "CHECK(amount >= 0)",
        "Trip Expense amount cannot be negative.",
    )

    @api.constrains("amount")
    def _check_amount(self):
        for expense in self:
            if expense.amount < 0:
                raise ValidationError(_("Trip Expense amount cannot be negative."))


    @api.constrains("trip_id", "vendor_id", "cost_code_id")
    def _check_company_scope(self):
        for expense in self:
            company = expense.trip_id.company_id
            if expense.vendor_id and expense.vendor_id.company_id != company:
                raise ValidationError(_("Expense Vendor must belong to the Trip company."))
            cost_company = expense.cost_code_id.company_id if expense.cost_code_id and "company_id" in expense.cost_code_id._fields else False
            if cost_company and cost_company != company:
                raise ValidationError(_("Expense Cost Code must be shared or belong to the Trip company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_trip_user(self.env)
        for vals in vals_list:
            trip = self.env["fleetone.trip"].browse(vals.get("trip_id")).exists()
            if not trip or trip.state == "cancelled":
                raise UserError(_("Expenses require a valid non-cancelled Trip."))
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Trip Expenses must be created in Draft."))
        records = super().create(vals_list)
        for expense in records:
            expense.trip_id._create_event("expense", _("Trip expense added: %s") % expense.display_name, expense=expense)
        return records

    def write(self, vals):
        internal = is_internal_trip_operation(self.env)
        if not internal:
            require_trip_user(self.env)
            if {"state", "approved_by_id", "approved_at", "rejection_reason"}.intersection(vals):
                raise AccessError(_("Use Approve/Reject actions for Trip Expense lifecycle."))
            if any(expense.state != "draft" for expense in self):
                raise AccessError(_("Approved/Rejected Trip Expenses are locked."))
        return super().write(vals)

    def unlink(self):
        require_trip_user(self.env)
        if any(expense.state != "draft" for expense in self):
            raise UserError(_("Only Draft Trip Expenses can be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def action_approve(self):
        require_trip_manager(self.env)
        for expense in self:
            if expense.state != "draft":
                continue
            expense._internal_write({"state": "approved", "approved_by_id": self.env.user.id, "approved_at": fields.Datetime.now(), "rejection_reason": False})
            expense.trip_id._create_event("expense", _("Trip expense approved: %s") % expense.display_name, expense=expense)
        return True

    def action_reject(self):
        self.ensure_one()
        require_trip_manager(self.env)
        if self.state != "draft":
            raise UserError(_("Only Draft Trip Expenses can be rejected."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Reject Trip Expense"),
            "res_model": "fleetone.trip.reject.expense.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_expense_id": self.id},
        }

    def action_open_trip(self):
        self.ensure_one()
        require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




