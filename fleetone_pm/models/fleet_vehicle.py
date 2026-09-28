# -*- coding: utf-8 -*-
"""FleetOne Unit navigation and automatic PM-template synchronization."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError

from .common import require_pm_manager, require_pm_user, require_pm_viewer


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_pm_schedule_count = fields.Integer(compute="_compute_fleetone_pm_counts")
    fleetone_pm_due_count = fields.Integer(compute="_compute_fleetone_pm_counts")
    fleetone_pm_overdue_count = fields.Integer(compute="_compute_fleetone_pm_counts")
    fleetone_pm_completion_count = fields.Integer(compute="_compute_fleetone_pm_counts")

    def _compute_fleetone_pm_counts(self):
        schedule_model = self.env["fleetone.vehicle.pm.schedule"]
        completion_model = self.env["fleetone.pm.completion"]
        for vehicle in self:
            vehicle.fleetone_pm_schedule_count = schedule_model.search_count([("vehicle_id", "=", vehicle.id)])
            vehicle.fleetone_pm_due_count = schedule_model.search_count([
                ("vehicle_id", "=", vehicle.id),
                ("due_status", "in", ["due_soon", "due", "overdue"]),
            ])
            vehicle.fleetone_pm_overdue_count = schedule_model.search_count([
                ("vehicle_id", "=", vehicle.id), ("due_status", "=", "overdue")
            ])
            vehicle.fleetone_pm_completion_count = completion_model.search_count([("vehicle_id", "=", vehicle.id)])

    @api.model_create_multi
    def create(self, vals_list):
        vehicles = super().create(vals_list)
        vehicles._fleetone_pm_auto_sync_if_enabled()
        return vehicles

    def write(self, vals):
        values = dict(vals)
        changing_group = "fleetone_pm_group_id" in values
        if changing_group and self.filtered("fleetone_unit_id"):
            require_pm_user(self.env)
        result = super().write(values)
        if changing_group:
            self._fleetone_pm_auto_sync_if_enabled(force_group_change=True)
        return result

    def _fleetone_pm_auto_sync_if_enabled(self, force_group_change=False):
        params = self.env["ir.config_parameter"].sudo()
        auto_group_change = params.get_param("fleetone_pm.auto_sync_group_change", "True") in {"True", "1", True}
        for vehicle in self.filtered(lambda item: item.fleetone_unit_id):
            group = vehicle.fleetone_pm_group_id
            if group:
                should_sync = group.auto_generate_on_unit_create and (auto_group_change or not force_group_change)
                if force_group_change:
                    should_sync = auto_group_change
                if should_sync:
                    group._sync_vehicle_schedule(vehicle, deactivate_removed=force_group_change)
            if force_group_change:
                obsolete_domain = [
                    ("vehicle_id", "=", vehicle.id),
                    ("group_line_id", "!=", False),
                    ("state", "=", "active"),
                ]
                if group:
                    obsolete_domain.append(("pm_group_id", "!=", group.id))
                obsolete = self.env["fleetone.vehicle.pm.schedule"].search(obsolete_domain)
                obsolete._internal_write({"state": "suspended"})
        return True

    def action_fleetone_open_pm_schedules(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit PM Schedules"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id, "default_pm_group_id": self.fleetone_pm_group_id.id},
        }

    def action_fleetone_open_due_pm(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Due PM"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("vehicle_id", "=", self.id), ("due_status", "in", ["due_soon", "due", "overdue"])],
        }

    def action_fleetone_open_pm_history(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("PM History"),
            "res_model": "fleetone.pm.completion",
            "view_mode": "list,form,pivot,graph",
            "domain": [("vehicle_id", "=", self.id)],
        }

    def action_fleetone_sync_pm_schedule(self):
        self.ensure_one(); require_pm_manager(self.env)
        if not self.fleetone_pm_group_id:
            raise UserError(_("Assign a PM Group to the Unit before synchronizing its schedule."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Create / Update PM Schedule"),
            "res_model": "fleetone.pm.schedule.sync.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_scope": "selected",
                "default_pm_group_id": self.fleetone_pm_group_id.id,
                "default_vehicle_ids": [(6, 0, self.ids)],
            },
        }

