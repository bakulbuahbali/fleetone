
# -*- coding: utf-8 -*-
"""Human-readable Assignment policy controls.

Policies intentionally use explicit booleans instead of arbitrary Python/domain
expressions, so administrators can understand and safely maintain them.
"""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneAssignmentPolicy(models.Model):
    _name = "fleetone.assignment.policy"
    _description = "FleetOne Assignment Policy"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share this policy across companies.",
    )
    active = fields.Boolean(default=True)

    require_vehicle_in_service = fields.Boolean(
        default=True,
        help="Require the FleetOne Unit lifecycle to be In Service before activation.",
    )
    require_operational_driver = fields.Boolean(
        default=True,
        help="Require Driver Master to be active and operationally eligible.",
    )
    require_license_compliance = fields.Boolean(
        default=True,
        help="Require the Driver aggregate License/Certification signal to be operationally compliant.",
    )
    prevent_vehicle_overlap = fields.Boolean(
        default=True,
        help="Prevent one Unit from being active in overlapping operational assignments.",
    )
    prevent_driver_overlap = fields.Boolean(
        default=True,
        help="Prevent one Driver from being active in overlapping operational assignments.",
    )
    require_department = fields.Boolean(default=True)
    require_location = fields.Boolean(default=True)
    require_driver_department_match = fields.Boolean(
        default=False,
        help="When enabled, Driver home Department must match the Assignment Department.",
    )
    require_driver_location_match = fields.Boolean(
        default=False,
        help="When enabled, Driver home Location must match the Assignment Location.",
    )
    max_assignment_hours = fields.Float(
        default=0.0,
        help="Maximum planned duration. Zero means no policy limit.",
    )
    allow_future_start = fields.Boolean(default=True)
    allow_unplanned_end = fields.Boolean(
        default=False,
        help="Allow an assignment to be approved without a Planned End.",
    )
    notes = fields.Text()

    _uniq_policy_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Assignment Policy code must be unique inside its company scope.",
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
        if {"code", "company_id"}.intersection(vals):
            for record in self:
                if self.env["fleetone.assignment"].search_count([("policy_id", "=", record.id)]):
                    raise UserError(
                        _("Referenced Assignment Policies cannot change Code or Company. Archive them instead.")
                    )
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Assignment Policy code must be unique inside its company/shared scope."))

    @api.constrains("max_assignment_hours")
    def _check_max_hours(self):
        for record in self:
            if record.max_assignment_hours < 0:
                raise ValidationError(_("Maximum Assignment Hours cannot be negative."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.assignment"].search_count([("policy_id", "=", record.id)]):
                raise UserError(_("Referenced Assignment Policies cannot be deleted. Archive them instead."))
        return super().unlink()

