
# -*- coding: utf-8 -*-
"""Controlled Unit / Driver reassignment with immutable handover evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_assignment_manager


class FleetOneAssignmentReassignWizard(models.TransientModel):
    _name = "fleetone.assignment.reassign.wizard"
    _description = "FleetOne Reassign Unit / Driver"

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
    line_id = fields.Many2one(
        "fleetone.assignment.line",
        string="Current Active Line",
        required=True,
        domain="[('assignment_id', '=', assignment_id), ('state', '=', 'active')]",
    )
    current_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        related="line_id.vehicle_id",
        readonly=True,
    )
    current_driver_id = fields.Many2one(
        "fleetone.driver",
        related="line_id.driver_id",
        readonly=True,
    )
    new_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="New Unit",
        required=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]",
    )
    new_driver_id = fields.Many2one(
        "fleetone.driver",
        string="New Driver",
        required=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('operational_eligible', '=', True)]",
    )
    effective_datetime = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
    )
    reason = fields.Text(required=True)
    note = fields.Text()

    @api.onchange("line_id")
    def _onchange_line(self):
        for wizard in self:
            if not wizard.line_id:
                continue
            wizard.new_vehicle_id = wizard.line_id.vehicle_id
            wizard.new_driver_id = wizard.line_id.driver_id

    def action_confirm(self):
        self.ensure_one()
        require_assignment_manager(self.env)

        assignment = self.assignment_id
        line = self.line_id
        if assignment.state not in ("active", "on_hold"):
            raise UserError(_("Reassignment is only available on Active or On Hold Assignments."))
        if line.assignment_id != assignment or line.state != "active":
            raise ValidationError(_("Select an Active line from this Assignment."))
        if not self.reason or not self.reason.strip():
            raise ValidationError(_("A reassignment reason is required."))
        if self.effective_datetime < (line.effective_start or line.planned_start):
            raise ValidationError(_("Reassignment time cannot precede the current line start."))

        same_resource = (
            self.new_vehicle_id == line.vehicle_id
            and self.new_driver_id == line.driver_id
        )
        if same_resource:
            raise ValidationError(_("Select a different Unit or Driver for reassignment."))

        old_vehicle = line.vehicle_id
        old_driver = line.driver_id

        # Finish the old operational period before creating the replacement.
        line._complete(
            self.effective_datetime,
            self.reason.strip(),
            clear_current_driver=True,
        )

        new_line = self.env["fleetone.assignment.line"].create(
            {
                "assignment_id": assignment.id,
                "vehicle_id": self.new_vehicle_id.id,
                "driver_id": self.new_driver_id.id,
                "role": line.role,
                "planned_start": self.effective_datetime,
                "planned_end": assignment.planned_end,
                "department_id": line.department_id.id if line.department_id else False,
                "location_id": line.location_id.id if line.location_id else False,
                "operational_rate": self.new_driver_id.ro_billing_rate,
                "note": self.note or self.reason,
            }
        )
        new_line._activate(self.effective_datetime)

        assignment._create_history(
            "reassigned",
            _("Unit / Driver reassigned."),
            line=new_line,
            from_vehicle=old_vehicle,
            to_vehicle=self.new_vehicle_id,
            from_driver=old_driver,
            to_driver=self.new_driver_id,
            reason=self.reason.strip(),
        )

        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment"),
            "res_model": "fleetone.assignment",
            "res_id": assignment.id,
            "view_mode": "form",
            "target": "current",
        }

