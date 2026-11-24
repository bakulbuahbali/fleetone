# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneVehicleTrackerAssignment(models.Model):
    _name = "fleetone.vehicle.tracker.assignment"
    _description = "FleetOne Vehicle Tracker Assignment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_start desc, id desc"

    _WORKFLOW_FIELDS = {
        "device_id", "vehicle_id", "date_start", "date_end",
        "installed_by_id", "removed_by_id",
    }

    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True, tracking=True,
    )
    device_id = fields.Many2one(
        "fleetone.vehicle.tracker.device", required=True, ondelete="restrict",
        index=True, tracking=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", required=True, ondelete="restrict",
        index=True, tracking=True,
    )
    date_start = fields.Date(
        required=True, default=lambda self: fields.Date.context_today(self),
        index=True, tracking=True,
    )
    date_end = fields.Date(index=True, tracking=True)
    install_location = fields.Char(tracking=True)
    uninstall_location = fields.Char(tracking=True)
    installed_by_id = fields.Many2one(
        "res.users", default=lambda self: self.env.user, readonly=True,
    )
    removed_by_id = fields.Many2one("res.users", readonly=True)
    reason = fields.Selection(
        [
            ("new_install", "New Installation"),
            ("transfer", "Transfer"),
            ("replacement", "Replacement"),
            ("repair", "Repair / Service"),
            ("failure", "Device Failure"),
            ("retirement", "Retirement"),
            ("other", "Other"),
        ],
        default="new_install", required=True, tracking=True,
    )
    notes = fields.Text()
    is_active_assignment = fields.Boolean(
        compute="_compute_is_active_assignment", store=True, index=True,
    )

    @api.depends("active", "date_end")
    def _compute_is_active_assignment(self):
        for record in self:
            record.is_active_assignment = bool(record.active and not record.date_end)

    @api.constrains("date_start", "date_end")
    def _check_date_range(self):
        for record in self:
            if record.date_end and record.date_end < record.date_start:
                raise ValidationError(_("Tracker removal date cannot precede installation date."))

    @api.constrains("device_id", "date_end", "active")
    def _check_single_open_assignment_per_device(self):
        for record in self.filtered("is_active_assignment"):
            if self.search_count([
                ("id", "!=", record.id),
                ("device_id", "=", record.device_id.id),
                ("active", "=", True),
                ("date_end", "=", False),
            ]):
                raise ValidationError(_("A tracker device can have only one open assignment."))

    @api.constrains("vehicle_id", "date_end", "active")
    def _check_single_open_tracker_per_vehicle(self):
        for record in self.filtered("is_active_assignment"):
            if self.search_count([
                ("id", "!=", record.id),
                ("vehicle_id", "=", record.vehicle_id.id),
                ("active", "=", True),
                ("date_end", "=", False),
            ]):
                raise ValidationError(_("A vehicle can have only one open tracker-device assignment."))

    @api.constrains("company_id", "device_id", "vehicle_id")
    def _check_company_consistency(self):
        for record in self:
            if record.device_id.company_id != record.company_id:
                raise ValidationError(_("Tracker Device and Assignment must use the same company."))
            if record.vehicle_id.company_id != record.company_id:
                raise ValidationError(_("Vehicle and Tracker Assignment must use the same company."))
            if hasattr(record.vehicle_id, "fleetone_unit_id") and not record.vehicle_id.fleetone_unit_id:
                raise ValidationError(_("Tracker devices may only be assigned to FleetOne-managed units."))

    def _check_tracker_manager(self):
        if self.env.su:
            return True
        if not (
            self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_manager")
            or self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin")
        ):
            raise UserError(_("Only a Tracker Manager may manage tracker-device assignments."))
        return True

    def _lock_assignment_targets(self, device_ids=None, vehicle_ids=None):
        for device_id in sorted(set(device_ids or self.mapped("device_id").ids)):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                                ("fleetone.tracker.device", device_id))
        for vehicle_id in sorted(set(vehicle_ids or self.mapped("vehicle_id").ids)):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                                ("fleetone.tracker.assignment.unit", vehicle_id))
        self.invalidate_recordset()
        return True

    @api.model_create_multi
    def create(self, vals_list):
        self._check_tracker_manager()
        self._lock_assignment_targets([v.get("device_id") for v in vals_list if v.get("device_id")],
                                      [v.get("vehicle_id") for v in vals_list if v.get("vehicle_id")])
        for vals in vals_list:
            if vals.get("date_end") or vals.get("active") is False:
                raise UserError(_("Create an open assignment, then remove it through the controlled workflow."))
            if vals.get("date_start") and fields.Date.to_date(vals["date_start"]) > fields.Date.context_today(self):
                raise ValidationError(_("Installation date cannot be in the future."))
            device = self.env["fleetone.vehicle.tracker.device"].browse(vals.get("device_id"))
            vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id"))
            device.check_access("read")
            vehicle.check_access("read")
            if not self.env.su and vehicle.company_id not in self.env.companies:
                raise UserError(_("Tracker assignment Unit is outside your allowed companies."))
            if not device.active or device.state == "retired":
                raise ValidationError(_("Only an active, non-retired Tracker Device can be installed."))
            if device and vehicle and device.company_id != vehicle.company_id:
                raise ValidationError(_("Tracker Device and Vehicle must use the same company."))
            if vehicle:
                vals.setdefault("company_id", vehicle.company_id.id)
            vals.setdefault("installed_by_id", self.env.user.id)

        records = super().create(vals_list)
        for record in records:
            record.device_id._apply_device_workflow({
                "state": "installed",
                "status": "active",
                "active": True,
                "remove_date": False,
            })
            record.device_id._create_device_event(
                "installed", vehicle=record.vehicle_id,
                description=_("Tracker installed on %s.") % record.vehicle_id.display_name,
            )
        return records

    def write(self, vals):
        self._check_tracker_manager()
        vals = dict(vals)
        if "active" in vals and any(record.is_active_assignment for record in self):
            raise UserError(_("Remove the open assignment before archiving it."))
        if self._WORKFLOW_FIELDS.intersection(vals) and not (
            self.env.su and self.env.context.get("fleetone_tracker_assignment_workflow")
        ):
            raise UserError(
                _("Tracker assignment lifecycle fields can only be changed by install/remove workflows.")
            )
        return super().write(vals)

    def unlink(self):
        if any(record.is_active_assignment for record in self):
            raise UserError(_("Open tracker assignments cannot be deleted; remove them first."))
        if not self.env.user.has_group("fleetone_tracker.group_fleetone_tracker_admin"):
            raise UserError(_("Only Tracker Administrators may delete closed assignment records."))
        return super().unlink()

    def action_remove(self):
        self._check_tracker_manager()
        self.check_access("write")
        self._lock_assignment_targets()
        today = fields.Date.context_today(self)
        actor_id = self.env.user.id
        for record in self:
            if record.date_end:
                continue
            record.sudo().with_context(fleetone_tracker_assignment_workflow=True).write({
                "date_end": today,
                "removed_by_id": actor_id,
            })
            record.device_id._apply_device_workflow({
                "state": "available",
                "remove_date": today,
            })
            record.device_id._create_device_event(
                "removed", vehicle=record.vehicle_id,
                description=_("Tracker removed from %s.") % record.vehicle_id.display_name,
            )
        return True

    def action_open_vehicle(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle"),
            "res_model": "fleet.vehicle",
            "view_mode": "form",
            "res_id": self.vehicle_id.id,
            "target": "current",
        }

    def action_open_device(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Device"),
            "res_model": "fleetone.vehicle.tracker.device",
            "view_mode": "form",
            "res_id": self.device_id.id,
            "target": "current",
        }

