
# -*- coding: utf-8 -*-
"""Assignment navigation and current-driver lifecycle on the canonical Unit."""

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from .common import internal_context


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_operational_assignment_count = fields.Integer(
        string="Operational Assignments",
        compute="_compute_fleetone_operational_assignment_stats",
    )
    fleetone_active_assignment_count = fields.Integer(
        string="Active Assignments",
        compute="_compute_fleetone_operational_assignment_stats",
    )
    fleetone_active_assignment_id = fields.Many2one(
        "fleetone.assignment",
        string="Current Assignment",
        compute="_compute_fleetone_operational_assignment_stats",
    )

    def _compute_fleetone_operational_assignment_stats(self):
        Line = self.env["fleetone.assignment.line"]
        for vehicle in self:
            lines = Line.search([("vehicle_id", "=", vehicle.id)])
            vehicle.fleetone_operational_assignment_count = len(lines.mapped("assignment_id"))
            active_lines = lines.filtered(
                lambda line: line.assignment_id.state in ("active", "on_hold")
                and line.state == "active"
            )
            vehicle.fleetone_active_assignment_count = len(active_lines.mapped("assignment_id"))
            vehicle.fleetone_active_assignment_id = (
                active_lines.sorted(
                    key=lambda line: line.effective_start or line.planned_start,
                    reverse=True,
                )[:1].assignment_id
                if active_lines
                else False
            )

    def _inverse_fleetone_driver_id(self):
        """Finish Driver #7's downstream hook when the current Driver is cleared.

        Driver #7 already creates a new ``fleetone.driver.assignment`` period
        when a Driver is selected.  Its predecessor inverse intentionally could
        not close the period when the Driver was cleared because addon #26 did
        not yet exist.  Now that Assignment owns the history model, close that
        open bridge period in the same transaction.  A live controlled
        Assignment remains authoritative and cannot be bypassed from Unit
        Master.
        """
        Period = self.env["fleetone.driver.assignment"].sudo()
        periods_to_close = {}

        for vehicle in self:
            if vehicle.fleetone_driver_id:
                continue
            open_periods = Period.search(
                [
                    ("vehicle_id", "=", vehicle.id),
                    ("stop_datetime", "=", False),
                ],
                order="start_datetime desc, id desc",
            )
            for period in open_periods:
                line = period.assignment_line_id
                if (
                    period.assignment_id
                    and period.assignment_id.state in ("active", "on_hold")
                    and line
                    and line.state == "active"
                ):
                    raise ValidationError(
                        _(
                            "Unit %(unit)s is controlled by active Assignment %(assignment)s. "
                            "Use Reassign or Close Assignment instead of clearing the Driver directly.",
                            unit=vehicle.display_name,
                            assignment=period.assignment_id.display_name,
                        )
                    )
            if open_periods:
                periods_to_close[vehicle.id] = open_periods

        result = super()._inverse_fleetone_driver_id()

        stop_at = fields.Datetime.now()
        for vehicle in self:
            periods = periods_to_close.get(vehicle.id)
            if not periods:
                continue
            location = vehicle.fleetone_location_id if "fleetone_location_id" in vehicle._fields else False
            periods.with_context(**internal_context())._internal_close(
                stop_at,
                _("Current Driver cleared from Unit Master."),
                stop_location=location,
            )
        return result

    def action_open_fleetone_operational_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Assignments"),
            "res_model": "fleetone.assignment",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("line_ids.vehicle_id", "=", self.id)],
            "context": {
                "default_company_id": self.company_id.id,
                "default_department_id": self.fleetone_department_id.id if self.fleetone_department_id else False,
                "default_location_id": self.fleetone_location_id.id if self.fleetone_location_id else False,
            },
        }

    def action_open_fleetone_active_assignment(self):
        self.ensure_one()
        if not self.fleetone_active_assignment_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Current Assignment"),
            "res_model": "fleetone.assignment",
            "res_id": self.fleetone_active_assignment_id.id,
            "view_mode": "form",
            "target": "current",
        }

