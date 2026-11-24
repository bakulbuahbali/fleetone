# -*- coding: utf-8 -*-
"""Preventive-maintenance work-code master.

This is intentionally a PM task definition, not a Repair Order engine.  The
later fleetone_repair addon may consume this stable master and PM service-package
payloads without PM depending on that later owner.
"""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from .common import require_pm_manager, require_pm_viewer


class FleetOnePMRepairCode(models.Model):
    _name = "fleetone.pm.repair.code"
    _description = "FleetOne PM Repair Code"
    _inherit = ["fleetone.master.code.mixin", "mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name"

    # Odoo 19 view safety: selector domains only filter active choices.
    # Company compatibility remains a backend invariant in _check_business_scope()
    # and visibility remains controlled by record rules.
    assembly_code_id = fields.Many2one(
        "fleetone.assembly.code",
        string="Assembly Code",
        ondelete="restrict",
        tracking=True,
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
        help="FleetWise major physical Unit assembly used for repair classification and cost analysis.",
    )

    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Cost Code",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
        help="Cost classification reused from the FleetOne Cost authority.",
    )
    component_category_id = fields.Many2one(
        "fleetone.component.category",
        string="Component Category (Optional)",
        ondelete="restrict",
        tracking=True,
        domain="[('active', '=', True)]",
        help="Optional component/assembly context. Component master remains owned by fleetone_component.",
    )
    estimated_hours = fields.Float(
        string="Estimated Labor Hours",
        digits=(16, 2),
        default=0.0,
        tracking=True,
    )
    criticality = fields.Selection(
        [
            ("routine", "Routine"),
            ("important", "Important"),
            ("safety", "Safety Critical"),
        ],
        default="routine",
        required=True,
        tracking=True,
        index=True,
    )
    requires_meter_capture = fields.Boolean(
        string="Require Meter Capture",
        default=True,
        tracking=True,
    )
    include_in_service_package = fields.Boolean(
        string="Include in Service-Level Package",
        default=True,
        tracking=True,
        help=(
            "Allow this task to be included when a lower-number, higher-scope "
            "Service Level is prepared for the same Unit."
        ),
    )
    template_line_count = fields.Integer(compute="_compute_pm_counts")
    unit_schedule_count = fields.Integer(compute="_compute_pm_counts")

    instructions = fields.Html(
        string="Work Instructions",
        sanitize=True,
        help="Technician-facing PM work instructions. This does not create a repair order.",
    )

    def _compute_pm_counts(self):
        line_model = self.env["fleetone.pm.group.line"]
        schedule_model = self.env["fleetone.vehicle.pm.schedule"]
        for record in self:
            record.template_line_count = line_model.search_count([("repair_code_id", "=", record.id)])
            record.unit_schedule_count = schedule_model.search_count([("repair_code_id", "=", record.id)])

    @api.constrains("estimated_hours")
    def _check_estimated_hours(self):
        for record in self:
            if record.estimated_hours < 0:
                raise ValidationError(_("Estimated Labor Hours cannot be negative."))

    @api.constrains("company_id", "assembly_code_id", "cost_code_id", "component_category_id")
    def _check_business_scope(self):
        for record in self:
            if record.assembly_code_id and record.assembly_code_id.company_id != record.company_id:
                raise ValidationError(_("Assembly Code must belong to the PM Repair Code company."))
            if record.cost_code_id and record.cost_code_id.company_id and record.cost_code_id.company_id != record.company_id:
                raise ValidationError(_("Cost Code must be shared or belong to the PM Repair Code company."))
            if record.component_category_id and record.component_category_id.company_id and record.component_category_id.company_id != record.company_id:
                raise ValidationError(_("Component Category must be shared or belong to the PM Repair Code company."))

    def write(self, vals):
        require_pm_manager(self.env)
        protected = {"code", "company_id"}.intersection(vals)
        if protected:
            for record in self:
                has_template = self.env["fleetone.pm.group.line"].with_context(active_test=False).search_count([
                    ("repair_code_id", "=", record.id),
                ])
                has_schedule = self.env["fleetone.vehicle.pm.schedule"].with_context(active_test=False).search_count([
                    ("repair_code_id", "=", record.id),
                ])
                if has_template or has_schedule:
                    raise UserError(
                        _("Repair Code and Company cannot be changed after the PM code is referenced. Archive it and create a new code instead.")
                    )
        return super().write(vals)

    def action_open_template_lines(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("PM Template Lines"),
            "res_model": "fleetone.pm.group.line",
            "view_mode": "list,form",
            "domain": [("repair_code_id", "=", self.id)],
            "context": {"default_repair_code_id": self.id},
        }

    def action_open_unit_schedules(self):
        self.ensure_one()
        require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit PM Schedules"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("repair_code_id", "=", self.id)],
            "context": {"default_repair_code_id": self.id},
        }

    def unlink(self):
        require_pm_manager(self.env)
        for record in self:
            if self.env["fleetone.pm.group.line"].with_context(active_test=False).search_count([("repair_code_id", "=", record.id)]):
                raise UserError(_("Archive this PM Repair Code instead of deleting it because template history exists."))
            if self.env["fleetone.vehicle.pm.schedule"].with_context(active_test=False).search_count([("repair_code_id", "=", record.id)]):
                raise UserError(_("Archive this PM Repair Code instead of deleting it because Unit PM history exists."))
        return super().unlink()
