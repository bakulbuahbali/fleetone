
# -*- coding: utf-8 -*-
"""Configurable display stages mirroring the controlled Assignment workflow."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneAssignmentStage(models.Model):
    _name = "fleetone.assignment.stage"
    _description = "FleetOne Assignment Stage"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    state_key = fields.Selection(
        [
            ("draft", "Draft"),
            ("approved", "Approved"),
            ("active", "Active"),
            ("on_hold", "On Hold"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to make this stage available to all companies.",
    )
    active = fields.Boolean(default=True)
    fold = fields.Boolean(
        string="Fold in Kanban",
        help="Fold terminal or inactive workflow columns in kanban.",
    )
    color = fields.Integer(default=0)
    description = fields.Text()

    _uniq_stage_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Assignment Stage code must be unique inside its company scope.",
    )
    _uniq_stage_state_company = models.Constraint(
        "UNIQUE(state_key, company_id)",
        "Only one Assignment Stage per workflow state is allowed inside a company scope.",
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
            for stage in self:
                if self.env["fleetone.assignment"].search_count([("stage_id", "=", stage.id)]):
                    raise UserError(
                        _("Referenced Assignment Stages cannot change Code, State Key, or Company.")
                    )
        return super().write(vals)

    @api.constrains("code", "state_key", "company_id")
    def _check_code(self):
        for stage in self:
            if not stage.code:
                raise ValidationError(_("Assignment Stage code is required."))
            scope = [("company_id", "=", stage.company_id.id)] if stage.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", stage.id), ("code", "=", stage.code)] + scope):
                raise ValidationError(_("Assignment Stage code must be unique inside its company/shared scope."))
            if self.search_count([("id", "!=", stage.id), ("state_key", "=", stage.state_key)] + scope):
                raise ValidationError(_("Only one Assignment Stage per workflow state is allowed inside its company/shared scope."))

    def unlink(self):
        for stage in self:
            if self.env["fleetone.assignment"].search_count([("stage_id", "=", stage.id)]):
                raise UserError(_("Referenced Assignment Stages cannot be deleted. Archive them instead."))
        return super().unlink()

