
# -*- coding: utf-8 -*-
"""Deterministic candidate-selection rules for Assignment.

No arbitrary domain strings or safe_eval are used. Rules are intentionally
explicit and inspectable.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneAssignmentRule(models.Model):
    _name = "fleetone.assignment.rule"
    _description = "FleetOne Assignment Selection Rule"
    _order = "sequence, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty for a shared rule.",
    )
    active = fields.Boolean(default=True)
    assignment_type_id = fields.Many2one(
        "fleetone.assignment.type",
        string="Assignment Type",
        ondelete="restrict",
    )
    policy_id = fields.Many2one(
        "fleetone.assignment.policy",
        string="Policy",
        ondelete="restrict",
    )
    department_id = fields.Many2one("fleetone.department", ondelete="restrict")
    location_id = fields.Many2one("fleetone.location", ondelete="restrict")
    driver_type = fields.Selection(
        [
            ("employee", "Employee"),
            ("contractor", "Contract Driver"),
            ("temporary", "Temporary"),
            ("other", "Other"),
        ]
    )
    require_driver_home_department = fields.Boolean(default=False)
    require_driver_home_location = fields.Boolean(default=False)
    max_candidates = fields.Integer(default=20)
    notes = fields.Text()

    _uniq_rule_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Assignment Selection Rule code must be unique inside its company scope.",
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
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Assignment Selection Rule code must be unique inside its company/shared scope."))

    @api.constrains("max_candidates")
    def _check_max_candidates(self):
        for rule in self:
            if rule.max_candidates <= 0 or rule.max_candidates > 200:
                raise ValidationError(_("Max Candidates must be between 1 and 200."))

    def _driver_domain_for_assignment(self, assignment):
        """Return a safe deterministic domain for candidate Driver records."""
        self.ensure_one()
        domain = [
            ("company_id", "=", assignment.company_id.id),
            ("active", "=", True),
            ("operational_eligible", "=", True),
        ]
        if self.driver_type:
            domain.append(("driver_type", "=", self.driver_type))
        department = self.department_id or assignment.department_id
        location = self.location_id or assignment.location_id
        if self.require_driver_home_department and department:
            domain.append(("department_id", "=", department.id))
        if self.require_driver_home_location and location:
            domain.append(("home_location_id", "=", location.id))
        return domain

    def action_preview_candidates(self):
        self.ensure_one()
        domain = [
            ("active", "=", True),
            ("operational_eligible", "=", True),
        ]
        if self.company_id:
            domain.append(("company_id", "=", self.company_id.id))
        if self.driver_type:
            domain.append(("driver_type", "=", self.driver_type))
        if self.require_driver_home_department and self.department_id:
            domain.append(("department_id", "=", self.department_id.id))
        if self.require_driver_home_location and self.location_id:
            domain.append(("home_location_id", "=", self.location_id.id))
        return {
            "type": "ir.actions.act_window",
            "name": _("Candidate Drivers"),
            "res_model": "fleetone.driver",
            "view_mode": "list,form",
            "domain": domain,
            "target": "current",
        }

