# -*- coding: utf-8 -*-
"""FleetWise-style left-panel filter translated to an Odoo review wizard."""

from datetime import datetime, time
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneMaintenanceHistoryFilterWizard(models.TransientModel):
    _name = "fleetone.maintenance.history.filter.wizard"
    _description = "Maintenance History Quick Review"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        domain="[('company_id','=',company_id),('fleetone_unit_id','!=',False)]",
    )
    date_from = fields.Date(default=lambda self: self._default_date_from())
    date_to = fields.Date(default=fields.Date.context_today)
    state_scope = fields.Selection(
        [("all", "All Including Cancelled"), ("not_cancelled", "All Except Cancelled"), ("open", "Open / Active"), ("closed", "Closed"), ("cancelled", "Cancelled")],
        default=lambda self: self._default_state_scope(),
        required=True,
    )
    filter_type = fields.Selection(
        [("none", "No Filter"), ("repair_code", "Repair Code"), ("assembly", "Assembly / Component"), ("cost_code", "Cost Code")],
        default="none",
        required=True,
    )
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", string="Repair Code")
    assembly_id = fields.Many2one("fleetone.component.category", string="Legacy Component Category")
    assembly_code_id = fields.Many2one("fleetone.assembly.code", string="Assembly Code")
    cost_code_id = fields.Many2one("fleetone.cost.code", string="Cost Code")
    save_filter = fields.Boolean(string="Save for Reuse")
    filter_name = fields.Char(string="Saved Filter Name")

    @api.model
    def _default_date_from(self):
        raw = self.env["ir.config_parameter"].sudo().get_param("fleetone_maintenance_history.default_years", "3")
        try:
            years = max(int(raw), 0)
        except (TypeError, ValueError):
            years = 3
        if not years:
            return False
        return fields.Date.context_today(self) - relativedelta(years=years)

    @api.model
    def _default_state_scope(self):
        raw = self.env["ir.config_parameter"].sudo().get_param("fleetone_maintenance_history.include_cancelled", "False")
        return "all" if str(raw).lower() in {"1", "true", "yes", "on"} else "not_cancelled"

    @api.constrains("date_from", "date_to", "filter_type", "repair_code_id", "assembly_id", "assembly_code_id", "cost_code_id", "save_filter", "filter_name")
    def _check_filter(self):
        for record in self:
            if record.date_from and record.date_to and record.date_to < record.date_from:
                raise ValidationError(_("Date To must be on or after Date From."))
            required = {
                "repair_code": record.repair_code_id,
                "assembly": record.assembly_code_id or record.assembly_id,
                "cost_code": record.cost_code_id,
            }.get(record.filter_type)
            if record.filter_type != "none" and not required:
                raise ValidationError(_("Select the code required by the chosen Filter Type."))
            if record.save_filter and not record.filter_name:
                raise ValidationError(_("Enter a Saved Filter Name."))

    def _history_domain(self):
        self.ensure_one()
        domain = [("company_id", "=", self.company_id.id)]
        if self.vehicle_id:
            domain.append(("vehicle_id", "=", self.vehicle_id.id))
        if self.date_from:
            domain.append(("scheduled_datetime", ">=", datetime.combine(self.date_from, time.min)))
        if self.date_to:
            domain.append(("scheduled_datetime", "<=", datetime.combine(self.date_to, time.max)))
        if self.state_scope == "not_cancelled":
            domain.append(("repair_state", "!=", "cancelled"))
        elif self.state_scope == "open":
            domain.append(("repair_state", "not in", ["closed", "cancelled"]))
        elif self.state_scope == "closed":
            domain.append(("repair_state", "=", "closed"))
        elif self.state_scope == "cancelled":
            domain.append(("repair_state", "=", "cancelled"))
        if self.filter_type == "repair_code":
            domain.append(("repair_code_ids", "in", [self.repair_code_id.id]))
        elif self.filter_type == "assembly":
            if self.assembly_code_id:
                domain.append(("assembly_ids", "in", [self.assembly_code_id.id]))
            else:
                domain.append(("legacy_component_category_ids", "in", [self.assembly_id.id]))
        elif self.filter_type == "cost_code":
            domain.append(("cost_code_ids", "in", [self.cost_code_id.id]))
        return domain

    def action_apply(self):
        self.ensure_one()
        self._check_filter()
        if self.save_filter:
            self.env["fleetone.maintenance.history.saved.filter"].create({
                "name": self.filter_name,
                "user_id": self.env.user.id,
                "company_id": self.company_id.id,
                "vehicle_id": self.vehicle_id.id or False,
                "date_from": self.date_from,
                "date_to": self.date_to,
                "state_scope": self.state_scope,
                "filter_type": self.filter_type,
                "repair_code_id": self.repair_code_id.id or False,
                "assembly_id": self.assembly_id.id or False,
                "assembly_code_id": self.assembly_code_id.id or False,
                "cost_code_id": self.cost_code_id.id or False,
            })
        action = self.env.ref("fleetone_maintenance_history.action_maintenance_history").read()[0]
        action["domain"] = self._history_domain()
        raw_limit = self.env["ir.config_parameter"].sudo().get_param("fleetone_maintenance_history.recent_limit", "250")
        try:
            action["limit"] = max(int(raw_limit), 1)
        except (TypeError, ValueError):
            action["limit"] = 250
        if self.vehicle_id:
            action["name"] = _("Maintenance History - %s") % (self.vehicle_id.fleetone_unit_id or self.vehicle_id.display_name)
        return action

