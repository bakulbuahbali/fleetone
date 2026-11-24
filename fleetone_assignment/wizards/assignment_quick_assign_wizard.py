
# -*- coding: utf-8 -*-
"""Fast, controlled Unit–Driver line creation."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_assignment_user


class FleetOneAssignmentQuickAssignWizard(models.TransientModel):
    _name = "fleetone.assignment.quick.assign.wizard"
    _description = "FleetOne Quick Assign Unit / Driver"

    assignment_id = fields.Many2one(
        "fleetone.assignment",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    company_id = fields.Many2one(
        "res.company",
        related="assignment_id.company_id",
        readonly=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
    )
    driver_id = fields.Many2one(
        "fleetone.driver",
        string="Driver",
        required=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('operational_eligible', '=', True)]",
    )
    role = fields.Selection(
        [
            ("primary_driver", "Primary Driver"),
            ("relief_driver", "Relief Driver"),
            ("operator", "Operator"),
            ("support", "Support"),
        ],
        default="primary_driver",
        required=True,
    )
    effective_start = fields.Datetime(required=True, default=fields.Datetime.now)
    effective_end = fields.Datetime()
    department_id = fields.Many2one(
        "fleetone.department",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    location_id = fields.Many2one(
        "fleetone.location",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    operational_rate = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )
    activate_now = fields.Boolean(
        default=True,
        help="When the parent Assignment is already Active/On Hold, activate this line immediately.",
    )
    note = fields.Text()

    @api.onchange("assignment_id")
    def _onchange_assignment(self):
        for wizard in self:
            if not wizard.assignment_id:
                continue
            wizard.effective_start = wizard.assignment_id.planned_start or fields.Datetime.now()
            wizard.effective_end = wizard.assignment_id.planned_end
            wizard.department_id = wizard.assignment_id.department_id
            wizard.location_id = wizard.assignment_id.location_id
            wizard.activate_now = wizard.assignment_id.state in ("active", "on_hold")

    @api.onchange("driver_id")
    def _onchange_driver(self):
        for wizard in self:
            if wizard.driver_id:
                wizard.operational_rate = wizard.driver_id.ro_billing_rate

    def action_confirm(self):
        self.ensure_one()
        require_assignment_user(self.env)

        assignment = self.assignment_id
        if assignment.state in ("done", "cancelled"):
            raise UserError(_("Cannot add a Unit / Driver to a terminal Assignment."))
        if self.effective_end and self.effective_end <= self.effective_start:
            raise ValidationError(_("End must be later than Start."))

        line = self.env["fleetone.assignment.line"].create(
            {
                "assignment_id": assignment.id,
                "vehicle_id": self.vehicle_id.id,
                "driver_id": self.driver_id.id,
                "role": self.role,
                "planned_start": self.effective_start,
                "planned_end": self.effective_end,
                "department_id": self.department_id.id if self.department_id else False,
                "location_id": self.location_id.id if self.location_id else False,
                "operational_rate": self.operational_rate,
                "note": self.note,
            }
        )

        if assignment.state in ("active", "on_hold") and self.activate_now:
            line._activate(self.effective_start)

        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment"),
            "res_model": "fleetone.assignment",
            "res_id": assignment.id,
            "view_mode": "form",
            "target": "current",
        }

