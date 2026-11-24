
# -*- coding: utf-8 -*-
"""Contract scope, pricing, SLA and obligation lines."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import is_internal_contract_operation, require_contract_user, require_contract_viewer


class FleetOneContractLine(models.Model):
    _name = "fleetone.contract.line"
    _description = "FleetOne Contract Line"
    _order = "sequence, id"

    contract_id = fields.Many2one("fleetone.contract", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one("res.company", related="contract_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    line_type = fields.Selection(
        [
            ("service", "Service / Scope"),
            ("rate", "Commercial Rate"),
            ("sla", "SLA / KPI"),
            ("allowance", "Included Allowance"),
            ("penalty", "Penalty"),
            ("tool", "Tool Kit Obligation"),
            ("tracker", "Tracker Rate / Location"),
            ("other", "Other"),
        ],
        default="service",
        required=True,
        index=True,
    )
    name = fields.Char(string="Description", required=True, index=True)
    code = fields.Char(index=True)
    quantity = fields.Float(default=1.0)
    uom_text = fields.Char(string="UoM")
    currency_id = fields.Many2one("res.currency", related="contract_id.currency_id", store=True, readonly=True)
    unit_rate = fields.Monetary(currency_field="currency_id")
    included_quantity = fields.Float()
    overage_rate = fields.Monetary(currency_field="currency_id")
    minimum_amount = fields.Monetary(currency_field="currency_id")
    maximum_amount = fields.Monetary(currency_field="currency_id")
    subtotal = fields.Monetary(currency_field="currency_id", compute="_compute_subtotal", store=True)
    tracker_rate_id = fields.Many2one("fleetone.tracker.rate", string="Tracker Rate", ondelete="restrict")
    tracker_location_id = fields.Many2one("fleetone.tracker.location", string="Tracker Location", ondelete="restrict")
    tool_kit_id = fields.Many2one("fleetone.tool.kit", string="Required Tool Kit", ondelete="restrict")
    sla_response_hours = fields.Float()
    sla_resolution_hours = fields.Float()
    sla_target_pct = fields.Float(digits=(16, 4))
    penalty_amount = fields.Monetary(currency_field="currency_id")
    note = fields.Text()

    _uniq_contract_line_code = models.Constraint(
        "UNIQUE(contract_id, code)",
        "Contract Line Code must be unique inside a Contract.",
    )

    @api.depends("quantity", "unit_rate")
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = (line.quantity or 0.0) * (line.unit_rate or 0.0)

    @api.constrains("quantity", "unit_rate", "included_quantity", "overage_rate", "minimum_amount", "maximum_amount", "sla_response_hours", "sla_resolution_hours", "sla_target_pct", "penalty_amount")
    def _check_nonnegative_values(self):
        for line in self:
            values = [
                line.quantity, line.unit_rate, line.included_quantity, line.overage_rate,
                line.minimum_amount, line.maximum_amount, line.sla_response_hours,
                line.sla_resolution_hours, line.sla_target_pct, line.penalty_amount,
            ]
            if any(value < 0 for value in values):
                raise ValidationError(_("Contract Line numeric values cannot be negative."))
            if line.sla_target_pct > 100:
                raise ValidationError(_("SLA Target cannot exceed 100%."))
            if line.maximum_amount and line.minimum_amount > line.maximum_amount:
                raise ValidationError(_("Minimum Amount cannot exceed Maximum Amount."))

    @api.constrains("contract_id", "tracker_rate_id", "tracker_location_id", "tool_kit_id")
    def _validate_line_company_scope(self):
        for line in self:
            for related, label in (
                (line.tracker_rate_id, _("Tracker Rate")),
                (line.tracker_location_id, _("Tracker Location")),
                (line.tool_kit_id, _("Tool Kit")),
            ):
                if related and "company_id" in related._fields and related.company_id and related.company_id != line.company_id:
                    raise ValidationError(_("%(label)s must be shared or belong to the Contract company.", label=label))
        return True

    @api.model_create_multi
    def create(self, vals_list):
        require_contract_user(self.env)
        records = super().create(vals_list)
        records._validate_line_company_scope()
        for line in records:
            line.contract_id._create_event("line_added", _("Contract line added: %s") % line.display_name)
        return records

    def write(self, vals):
        if not is_internal_contract_operation(self.env):
            require_contract_user(self.env)
            if any(line.contract_id.state in ("closed", "cancelled") for line in self):
                raise AccessError(_("Lines on Closed/Cancelled Contracts are locked."))
        result = super().write(vals)
        self._validate_line_company_scope()
        return result

    def unlink(self):
        require_contract_user(self.env)
        for line in self:
            if line.contract_id.state not in ("draft",):
                raise UserError(_("Contract Lines can only be deleted while the Contract is Draft."))
        return super().unlink()

    def action_open_tracker_rate(self):
        self.ensure_one(); require_contract_viewer(self.env)
        if not self.tracker_rate_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Tracker Rate"), "res_model": "fleetone.tracker.rate", "res_id": self.tracker_rate_id.id, "view_mode": "form", "target": "current"}

    def action_open_tool_kit(self):
        self.ensure_one(); require_contract_viewer(self.env)
        if not self.tool_kit_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Tool Kit"), "res_model": "fleetone.tool.kit", "res_id": self.tool_kit_id.id, "view_mode": "form", "target": "current"}

