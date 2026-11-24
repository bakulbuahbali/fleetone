# -*- coding: utf-8 -*-
"""User-owned saved review filters for repeat Maintenance History analysis."""

from datetime import datetime, time

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneMaintenanceHistorySavedFilter(models.Model):
    _name = "fleetone.maintenance.history.saved.filter"
    _description = "Maintenance History Saved Filter"
    _order = "name, id"

    name = fields.Char(required=True, index=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, ondelete="cascade", index=True)
    active = fields.Boolean(default=True)
    vehicle_id = fields.Many2one("fleet.vehicle", string="Unit", ondelete="cascade", index=True)
    date_from = fields.Date()
    date_to = fields.Date()
    state_scope = fields.Selection(
        [("all", "All Including Cancelled"), ("not_cancelled", "All Except Cancelled"), ("open", "Open / Active"), ("closed", "Closed"), ("cancelled", "Cancelled")],
        default="all",
        required=True,
    )
    filter_type = fields.Selection(
        [("none", "No Code Filter"), ("repair_code", "Repair Code"), ("assembly", "Assembly / Component"), ("cost_code", "Cost Code")],
        default="none",
        required=True,
    )
    repair_code_id = fields.Many2one("fleetone.pm.repair.code", ondelete="cascade")
    assembly_id = fields.Many2one("fleetone.component.category", string="Legacy Component Category", ondelete="cascade")
    assembly_code_id = fields.Many2one("fleetone.assembly.code", string="Assembly Code", ondelete="cascade")
    cost_code_id = fields.Many2one("fleetone.cost.code", ondelete="cascade")

    _name_user_company_unique = models.Constraint(
        "UNIQUE(name, user_id, company_id)",
        "Saved Filter name must be unique per user and company.",
    )

    @api.constrains("date_from", "date_to", "filter_type", "repair_code_id", "assembly_id", "assembly_code_id", "cost_code_id")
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

    def action_open_results(self):
        self.ensure_one()
        action = self.env.ref("fleetone_maintenance_history.action_maintenance_history").read()[0]
        action["domain"] = self._history_domain()
        action["name"] = _("Maintenance History - %s") % self.name
        return action

