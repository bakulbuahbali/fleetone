# -*- coding: utf-8 -*-
"""Configurable display stages mapped to the protected violation state."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


VIOLATION_STATES = [
    ("draft", "Draft"),
    ("review", "Under Review"),
    ("confirmed", "Confirmed"),
    ("appealed", "Appealed"),
    ("settled", "Settled"),
    ("paid", "Paid"),
    ("closed", "Closed"),
    ("cancelled", "Cancelled"),
]


class FleetOneViolationStage(models.Model):
    _name = "fleetone.violation.stage"
    _description = "FleetOne Violation Stage"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    state_key = fields.Selection(VIOLATION_STATES, required=True, index=True)
    company_id = fields.Many2one("res.company", index=True, help="Leave empty for a shared stage.")
    active = fields.Boolean(default=True)
    fold = fields.Boolean()
    description = fields.Text()

    _uniq_violation_stage_code_company = models.Constraint(
        "UNIQUE(code, company_id)", "Violation Stage code must be unique inside its company scope."
    )
    _uniq_violation_stage_state_company = models.Constraint(
        "UNIQUE(state_key, company_id)", "Only one Violation Stage per workflow state is allowed inside a company scope."
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming); vals["code"]=(vals.get("code") or "").strip().upper(); prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals=dict(vals)
        if "code" in vals: vals["code"]=(vals.get("code") or "").strip().upper()
        if {"code","state_key","company_id"}.intersection(vals):
            for record in self:
                if self.env["fleetone.driver.violation"].search_count([("stage_id","=",record.id)]):
                    raise UserError(_("Referenced Violation Stages cannot change Code, State, or Company. Archive them instead."))
        return super().write(vals)

    @api.constrains("code","state_key","company_id")
    def _check_scope(self):
        for record in self:
            scope=[("company_id","=",record.company_id.id)] if record.company_id else [("company_id","=",False)]
            if self.search_count([("id","!=",record.id),("code","=",record.code)]+scope):
                raise ValidationError(_("Violation Stage code must be unique in its company/shared scope."))
            if self.search_count([("id","!=",record.id),("state_key","=",record.state_key)]+scope):
                raise ValidationError(_("Only one Violation Stage per workflow state is allowed in its company/shared scope."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.driver.violation"].search_count([("stage_id","=",record.id)]):
                raise UserError(_("Referenced Violation Stages cannot be deleted. Archive them instead."))
        return super().unlink()
