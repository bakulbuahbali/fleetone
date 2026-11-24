
# -*- coding: utf-8 -*-
"""Display stages synchronized with the protected Contract lifecycle."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneContractStage(models.Model):
    _name = "fleetone.contract.stage"
    _description = "FleetOne Contract Stage"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    state_key = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("on_hold", "On Hold"),
            ("expired", "Expired"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty for a shared stage.",
    )
    active = fields.Boolean(default=True)
    fold = fields.Boolean()
    color = fields.Integer(default=0)
    description = fields.Text()

    _uniq_contract_stage_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Contract Stage code must be unique inside its company scope.",
    )
    _uniq_contract_stage_state_company = models.Constraint(
        "UNIQUE(state_key, company_id)",
        "Only one Contract Stage per workflow state is allowed inside a company scope.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            vals["code"] = (vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        if {"code", "state_key", "company_id"}.intersection(vals):
            for record in self:
                if self.env["fleetone.contract"].search_count([("stage_id", "=", record.id)]):
                    raise UserError(_("Referenced Contract Stages cannot change Code, State or Company."))
        return super().write(vals)

    @api.constrains("code", "state_key", "company_id")
    def _check_unique_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Contract Stage code must be unique inside its company/shared scope."))
            if self.search_count([("id", "!=", record.id), ("state_key", "=", record.state_key)] + scope):
                raise ValidationError(_("Only one Contract Stage per state is allowed inside its company/shared scope."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.contract"].search_count([("stage_id", "=", record.id)]):
                raise UserError(_("Referenced Contract Stages cannot be deleted. Archive them instead."))
        return super().unlink()

