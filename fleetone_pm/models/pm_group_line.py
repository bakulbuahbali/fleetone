# -*- coding: utf-8 -*-
"""PM Group template lines: FleetWise PM Group Schedule translated to Odoo."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import require_pm_manager, require_pm_viewer


class FleetOnePMGroupLine(models.Model):
    _name = "fleetone.pm.group.line"
    _description = "FleetOne PM Group Schedule Line"
    _inherit = ["mail.thread"]
    _order = "pm_group_id, service_level, sequence, id"

    _group_repair_code_unique = models.Constraint(
        "UNIQUE (pm_group_id, repair_code_id)",
        "A PM Repair Code may appear only once in the same PM Group template.",
    )

    # Odoo 19 view safety: company scope is enforced by record rules and
    # _check_repair_code_scope(), not by selector domains that depend on
    # company fields which may be hidden for single-company users.
    active = fields.Boolean(default=True, tracking=True, index=True)
    sequence = fields.Integer(default=10, index=True)
    company_id = fields.Many2one(
        "res.company",
        related="pm_group_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    pm_group_id = fields.Many2one(
        "fleetone.pm.group",
        string="PM Group",
        required=True,
        ondelete="cascade",
        index=True,
        tracking=True,
        domain="[('active', '=', True)]",
    )
    repair_code_id = fields.Many2one(
        "fleetone.pm.repair.code",
        string="Repair Code",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('active', '=', True)]",
    )
    repair_code = fields.Char(
        related="repair_code_id.code",
        string="Repair Code Snapshot",
        store=True,
        readonly=True,
        index=True,
    )
    frequency = fields.Selection(
        [("each", "EACH — Recurring"), ("at", "AT — One Time")],
        required=True,
        default="each",
        tracking=True,
        index=True,
    )
    schedule_type = fields.Selection(
        [("floating", "FLOATING"), ("regular", "REGULAR")],
        required=True,
        default="floating",
        tracking=True,
    )
    service_level = fields.Integer(
        string="Service Level",
        default=1,
        required=True,
        tracking=True,
        index=True,
        help="Lower numbers represent higher-scope service packages, matching FleetWise semantics.",
    )
    include_in_service_package = fields.Boolean(
        string="Include in Higher Service",
        default=True,
        tracking=True,
        help="When a lower-number service level is prepared, include this task if its level is equal or higher.",
    )
    interval_days = fields.Integer(string="Service Days", default=0, tracking=True)
    interval_miles = fields.Float(string="Service Miles / Km", digits=(16, 2), default=0.0, tracking=True)
    interval_hours = fields.Float(string="Service Hours", digits=(16, 2), default=0.0, tracking=True)
    interval_fuel = fields.Float(string="Service Fuel", digits=(16, 2), default=0.0, tracking=True)
    interval_other = fields.Float(string="Service Other Meter", digits=(16, 2), default=0.0, tracking=True)
    fuel_uom_id = fields.Many2one(
        "uom.uom",
        string="Fuel UoM",
        ondelete="restrict",
        help="Required when Service Fuel is used so incomparable fuel units are never summed together.",
    )
    other_meter_type = fields.Char(
        string="Other Meter Name",
        help="Human label used until a specific Unit Meter is selected on the generated Unit PM Schedule.",
    )
    notes = fields.Text(string="Template Notes")
    unit_schedule_count = fields.Integer(compute="_compute_unit_schedule_count")

    @api.onchange("pm_group_id")
    def _onchange_group_defaults(self):
        for line in self:
            if not line.pm_group_id:
                continue
            defaults = line.pm_group_id.get_default_interval_dict()
            if not line.interval_days:
                line.interval_days = defaults.get("days", 0)
            if not line.interval_miles:
                line.interval_miles = defaults.get("miles", 0)
            if not line.interval_hours:
                line.interval_hours = defaults.get("hours", 0)

    @api.constrains(
        "service_level",
        "interval_days",
        "interval_months",
        "interval_miles",
        "interval_hours",
        "interval_fuel",
        "interval_other",
        "fuel_uom_id",
    )
    def _check_schedule_contract(self):
        for line in self:
            if line.service_level <= 0:
                raise ValidationError(_("Service Level must be greater than zero."))
            values = [line.interval_months, line.interval_days, line.interval_miles, line.interval_hours, line.interval_fuel, line.interval_other]
            if any(value < 0 for value in values):
                raise ValidationError(_("PM service intervals cannot be negative."))
            if not any(value > 0 for value in values):
                raise ValidationError(_("At least one PM service interval must be greater than zero."))
            if line.interval_fuel > 0 and not line.fuel_uom_id:
                raise ValidationError(_("Fuel UoM is required when a Fuel service interval is used."))

    @api.constrains("company_id", "repair_code_id")
    def _check_repair_code_scope(self):
        for line in self:
            if line.repair_code_id.company_id and line.repair_code_id.company_id != line.company_id:
                raise ValidationError(_("Repair Code must be shared or belong to the PM Group company."))

    def _compute_unit_schedule_count(self):
        schedule_model = self.env["fleetone.vehicle.pm.schedule"]
        for line in self:
            line.unit_schedule_count = schedule_model.search_count([("group_line_id", "=", line.id)])

    def _prepare_schedule_values(self, vehicle):
        self.ensure_one()
        if not vehicle.fleetone_unit_id:
            raise ValidationError(_("PM schedules may only be generated for FleetOne-managed Units."))
        if self.company_id and vehicle.company_id != self.company_id:
            raise ValidationError(_("Unit and PM template must belong to the same company."))
        return {
            "company_id": vehicle.company_id.id,
            "vehicle_id": vehicle.id,
            "pm_group_id": self.pm_group_id.id,
            "group_line_id": self.id,
            "repair_code_id": self.repair_code_id.id,
            "repair_code": self.repair_code_id.code,
            "frequency": self.frequency,
            "schedule_type": self.schedule_type,
            "service_level": self.service_level,
            "include_in_service_package": self.include_in_service_package,
            "interval_days": self.interval_days,
            "interval_miles": self.interval_miles,
            "interval_hours": self.interval_hours,
            "interval_fuel": self.interval_fuel,
            "interval_other": self.interval_other,
            "fuel_uom_id": self.fuel_uom_id.id or False,
            "other_meter_name": self.other_meter_type or False,
            "notes": self.notes or False,
        }

    def action_open_repair_code(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.pm.repair.code",
            "res_id": self.repair_code_id.id,
            "view_mode": "form",
        }

    def action_open_unit_schedules(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit PM Schedules"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("group_line_id", "=", self.id)],
        }

    @api.model_create_multi
    def create(self, vals_list):
        require_pm_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_pm_manager(self.env)
        if {"pm_group_id", "repair_code_id"}.intersection(vals):
            for line in self:
                if self.env["fleetone.vehicle.pm.schedule"].with_context(active_test=False).search_count([
                    ("group_line_id", "=", line.id),
                ]):
                    raise UserError(
                        _("PM Group and Repair Code cannot be changed after a template line has generated Unit schedules. Archive the line and create a new one instead.")
                    )
        return super().write(vals)

    def unlink(self):
        require_pm_manager(self.env)
        for line in self:
            if self.env["fleetone.vehicle.pm.schedule"].with_context(active_test=False).search_count([("group_line_id", "=", line.id)]):
                raise UserError(_("Archive this PM template line instead of deleting it because Unit schedules reference it."))
        return super().unlink()
