# -*- coding: utf-8 -*-
"""Operational fine-settlement evidence; deliberately no accounting/payroll posting."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_violation_operation, require_violation_manager, require_violation_officer, require_violation_viewer


class FleetOneViolationSettlement(models.Model):
    _name = "fleetone.violation.settlement"
    _description = "FleetOne Violation Settlement"
    _order = "settlement_date desc, id desc"
    _check_company_auto = True

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True)
    violation_id = fields.Many2one("fleetone.driver.violation", required=True, ondelete="cascade", index=True)
    violation_line_id = fields.Many2one(
        "fleetone.driver.violation.line",
        string="Violation Detail",
        required=True,
        ondelete="restrict",
        domain="[('violation_id', '=', violation_id)]",
    )
    company_id = fields.Many2one("res.company", required=True, default=lambda self:self.env.company, index=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    settlement_date = fields.Date(required=True, default=fields.Date.context_today, index=True)
    method = fields.Selection(
        [
            ("external_payment","External Payment"),
            ("payroll_reference","Payroll Deduction Reference"),
            ("waived","Fine Waiver / Adjustment"),
            ("other","Other External Settlement"),
        ],
        required=True,
        default="external_payment",
        index=True,
    )
    amount = fields.Monetary(required=True, currency_field="currency_id")
    payroll_period_id = fields.Many2one(
        "fleetone.payroll.period",
        string="Payroll Period Reference",
        ondelete="set null",
        domain="[('company_id', '=', company_id)]",
        help="Reference/evidence only. FleetOne Violation never posts payroll or salary deductions.",
    )
    reference = fields.Char(index=True)
    note = fields.Text()
    state = fields.Selection([("draft","Draft"),("posted","Posted"),("cancelled","Cancelled")], default="draft", required=True, readonly=True, copy=False, index=True)
    posted_user_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_datetime = fields.Datetime(readonly=True, copy=False)

    _uniq_settlement_name_company = models.Constraint(
        "UNIQUE(name, company_id)", "Violation Settlement reference must be unique per company."
    )

    @api.model_create_multi
    def create(self, vals_list):
        internal=is_internal_violation_operation(self.env)
        if not internal: require_violation_officer(self.env)
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            violation=self.env["fleetone.driver.violation"].browse(vals.get("violation_id"))
            line=self.env["fleetone.driver.violation.line"].browse(vals.get("violation_line_id"))
            if not violation or not line or line.violation_id!=violation:
                raise ValidationError(_("Settlement Detail must belong to the selected Violation."))
            vals.setdefault("company_id",violation.company_id.id)
            if vals.get("name","New") in (False,"New"):
                vals["name"]=self.env["ir.sequence"].next_by_code("fleetone.violation.settlement") or "New"
            if vals.get("state","draft")!="draft":
                raise AccessError(_("Settlements must be created in Draft."))
            prepared.append(vals)
        records=super().create(prepared); records._check_scope(); records._check_amount(); return records

    def write(self, vals):
        vals=dict(vals); internal=is_internal_violation_operation(self.env)
        if not internal:
            require_violation_officer(self.env)
            if any(record.state!="draft" for record in self):
                raise AccessError(_("Posted/Cancelled Settlement evidence is immutable."))
            if "state" in vals or {"posted_user_id","posted_datetime"}.intersection(vals):
                raise AccessError(_("Use Settlement actions for lifecycle changes."))
        return super().write(vals)

    def unlink(self):
        require_violation_manager(self.env)
        if any(record.state!="draft" for record in self):
            raise UserError(_("Only Draft Settlements may be deleted."))
        return super().unlink()

    @api.constrains("amount")
    def _check_amount(self):
        for record in self:
            if record.amount<=0:
                raise ValidationError(_("Settlement Amount must be greater than zero."))
            if record.state=="draft" and record.violation_line_id and record.amount-record.violation_line_id.outstanding_amount>0.00001:
                raise ValidationError(_("Settlement Amount cannot exceed the Detail outstanding amount."))

    @api.constrains("violation_id","violation_line_id","company_id","payroll_period_id","method","reference")
    def _check_scope(self):
        for record in self:
            if record.violation_id.company_id!=record.company_id or record.violation_line_id.violation_id!=record.violation_id:
                raise ValidationError(_("Settlement Violation, Detail, and Company must match."))
            if record.payroll_period_id and record.payroll_period_id.company_id!=record.company_id:
                raise ValidationError(_("Payroll Period reference must belong to the Settlement company."))
            if record.method=="payroll_reference":
                if not record.violation_line_id.is_payroll_deduct:
                    raise ValidationError(_("The selected Violation Detail is not marked for payroll-deduction reference handling."))
                if not record.violation_line_id.payroll_deduction_allowed:
                    raise ValidationError(_("The selected Violation Code does not allow payroll-deduction reference handling."))
                if not record.payroll_period_id or not (record.reference or "").strip():
                    raise ValidationError(_("Payroll Deduction Reference requires a Payroll Period and external Reference."))

    def _post_internal(self):
        for record in self:
            if record.state!="draft":
                continue
            record._check_scope(); record._check_amount()
            record.with_context(**internal_context()).write({
                "state":"posted","posted_user_id":self.env.user.id,"posted_datetime":fields.Datetime.now(),
            })
            # Dependency recompute is triggered by Settlement state. Evaluate the
            # line after posting, then complete its original is_paid evidence flag.
            line=record.violation_line_id
            posted_line_total=sum(line.settlement_ids.filtered(lambda item: item.state == "posted").mapped("amount"))
            if max(line.cost-posted_line_total,0.0)<=0.00001:
                line._internal_write({"is_paid":True})
            violation=record.violation_id
            posted_case_total=sum(violation.settlement_ids.filtered(lambda item: item.state == "posted").mapped("amount"))
            if max(violation.total_cost-posted_case_total,0.0)<=0.00001 and violation.state=="confirmed":
                violation._set_state("settled")
            violation._create_event(
                "settlement_posted",
                _("Settlement %(settlement)s posted for %(amount).2f.", settlement=record.name, amount=record.amount),
                line=line,
            )
        return True

    def action_post(self):
        require_violation_officer(self.env)
        return self._post_internal()

    def action_cancel(self):
        require_violation_manager(self.env)
        for record in self:
            if record.state=="posted":
                raise UserError(_("Posted Settlement evidence cannot be cancelled or deleted. Record a separate correcting business event instead."))
            if record.state=="draft":
                record.with_context(**internal_context()).write({"state":"cancelled"})
        return True

    def action_open_violation(self):
        self.ensure_one(); require_violation_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Violation"),"res_model":"fleetone.driver.violation","res_id":self.violation_id.id,"view_mode":"form","target":"current"}

    def action_open_payroll_period(self):
        self.ensure_one(); require_violation_viewer(self.env)
        if not self.payroll_period_id: return False
        return {"type":"ir.actions.act_window","name":_("Payroll Period Reference"),"res_model":"fleetone.payroll.period","res_id":self.payroll_period_id.id,"view_mode":"form","target":"current"}
