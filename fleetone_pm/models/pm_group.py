# -*- coding: utf-8 -*-
"""Extend the Base-owned FleetOne PM Group with its #20 scheduling engine."""

from odoo import fields, models, _
from odoo.exceptions import UserError

from .common import require_pm_manager, require_pm_viewer


class FleetOnePMGroup(models.Model):
    _inherit = "fleetone.pm.group"

    template_line_ids = fields.One2many(
        "fleetone.pm.group.line",
        "pm_group_id",
        string="PM Group Schedule",
        copy=True,
    )
    template_line_count = fields.Integer(compute="_compute_pm_counts")
    assigned_unit_count = fields.Integer(compute="_compute_pm_counts")
    unit_schedule_count = fields.Integer(compute="_compute_pm_counts")
    due_schedule_count = fields.Integer(compute="_compute_pm_counts")

    def _compute_pm_counts(self):
        vehicle_model = self.env["fleet.vehicle"]
        schedule_model = self.env["fleetone.vehicle.pm.schedule"]
        for group in self:
            group.template_line_count = len(group.template_line_ids)
            group.assigned_unit_count = vehicle_model.search_count([
                ("fleetone_pm_group_id", "=", group.id),
                ("fleetone_unit_id", "!=", False),
            ])
            group.unit_schedule_count = schedule_model.search_count([("pm_group_id", "=", group.id)])
            group.due_schedule_count = schedule_model.search_count([
                ("pm_group_id", "=", group.id),
                ("due_status", "in", ["due_soon", "due", "overdue"]),
            ])

    def _sync_vehicle_schedule(self, vehicle, deactivate_removed=False):
        """Make one Unit schedule match this template without destroying history.

        Missing lines are created. Existing template-controlled values are updated.
        Obsolete generated schedules are suspended only when explicitly requested;
        they are never silently deleted because completion/history evidence must live.
        """
        self.ensure_one()
        if vehicle.fleetone_pm_group_id != self:
            raise UserError(_("The Unit is not assigned to this PM Group."))

        # This private synchronizer is the system-owned implementation behind
        # both FleetWise Unit auto-generation and manager utilities. Public UI
        # entry points enforce their roles before arriving here; elevation is
        # required so creating a Unit does not also require a PM role merely to
        # read template lines or create generated schedules.
        system_group = self.sudo()
        schedule_model = self.env["fleetone.vehicle.pm.schedule"].sudo()
        active_lines = system_group.template_line_ids.filtered("active")
        seen_schedule_ids = set()
        for line in active_lines:
            schedule = schedule_model.search([
                ("vehicle_id", "=", vehicle.id),
                ("repair_code", "=", line.repair_code_id.code),
            ], limit=1)
            values = line._prepare_schedule_values(vehicle)
            # Preserve the actual operator as PM Owner only when they can read
            # PM records. FleetWise auto-generation from a Unit creator without
            # a PM role leaves ownership unassigned instead of assigning root.
            actor = self.env.user
            values["responsible_user_id"] = actor.id if actor.has_group("fleetone_pm.group_fleetone_pm_viewer") else False
            if schedule:
                schedule._template_sync_write(values)
            else:
                schedule = schedule_model._create_from_template(values)
            seen_schedule_ids.add(schedule.id)

        if deactivate_removed:
            obsolete = schedule_model.search([
                ("vehicle_id", "=", vehicle.id),
                ("pm_group_id", "=", self.id),
                ("group_line_id", "!=", False),
                ("id", "not in", list(seen_schedule_ids) or [0]),
                ("state", "=", "active"),
            ])
            obsolete._internal_write({"state": "suspended"})
        return True

    def action_open_template_lines(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("PM Group Schedule"),
            "res_model": "fleetone.pm.group.line",
            "view_mode": "list,form",
            "domain": [("pm_group_id", "=", self.id)],
            "context": {"default_pm_group_id": self.id},
        }

    def action_open_assigned_units(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assigned Units"),
            "res_model": "fleet.vehicle",
            "view_mode": "list,form",
            "domain": [("fleetone_pm_group_id", "=", self.id), ("fleetone_unit_id", "!=", False)],
        }

    def action_open_unit_schedules(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit PM Schedules"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("pm_group_id", "=", self.id)],
        }

    def action_open_due_schedules(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Due PM"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("pm_group_id", "=", self.id), ("due_status", "in", ["due_soon", "due", "overdue"])],
        }

    def action_create_update_unit_schedules(self):
        self.ensure_one()
        require_pm_manager(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Create / Update PM Schedules"),
            "res_model": "fleetone.pm.schedule.sync.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_pm_group_id": self.id, "default_scope": "group"},
        }

