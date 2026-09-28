# -*- coding: utf-8 -*-
"""FleetWise Create/Update PM Schedule utility."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_pm_manager


class FleetOnePMScheduleSyncWizard(models.TransientModel):
    _name = "fleetone.pm.schedule.sync.wizard"
    _description = "Create / Update FleetOne PM Schedules"

    scope = fields.Selection(
        [("group", "All Units in PM Group"), ("selected", "Selected Units"), ("all", "All FleetOne Units")],
        required=True,
        default="group",
    )
    pm_group_id = fields.Many2one("fleetone.pm.group", string="PM Group", ondelete="restrict")
    vehicle_ids = fields.Many2many(
        "fleet.vehicle",
        string="Units",
        domain="[('fleetone_unit_id', '!=', False)]",
    )
    deactivate_removed = fields.Boolean(
        string="Suspend Schedules Removed from Template",
        default=True,
        help="Never deletes historical schedules; obsolete generated schedules are suspended.",
    )
    result_message = fields.Text(readonly=True)

    @api.constrains("scope", "pm_group_id", "vehicle_ids")
    def _check_scope(self):
        for wizard in self:
            if wizard.scope == "group" and not wizard.pm_group_id:
                raise ValidationError(_("PM Group is required for Group scope."))
            if wizard.scope == "selected" and not wizard.vehicle_ids:
                raise ValidationError(_("Select at least one Unit."))

    def _target_vehicles(self):
        self.ensure_one()
        if self.scope == "selected":
            return self.vehicle_ids
        if self.scope == "group":
            return self.env["fleet.vehicle"].search([
                ("fleetone_unit_id", "!=", False),
                ("fleetone_pm_group_id", "=", self.pm_group_id.id),
            ])
        return self.env["fleet.vehicle"].search([
            ("fleetone_unit_id", "!=", False),
            ("fleetone_pm_group_id", "!=", False),
        ])

    def action_sync(self):
        self.ensure_one(); require_pm_manager(self.env)
        vehicles = self._target_vehicles()
        if not vehicles:
            raise UserError(_("No FleetOne Units matched the selected synchronization scope."))
        synced = 0
        for vehicle in vehicles:
            group = vehicle.fleetone_pm_group_id
            if not group:
                continue
            group._sync_vehicle_schedule(vehicle, deactivate_removed=self.deactivate_removed)
            synced += 1
        self.result_message = _("Create/Update PM Schedule completed for %s Unit(s).") % synced
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {"title": _("PM Schedule Synchronization"), "message": self.result_message, "type": "success", "sticky": False},
        }

