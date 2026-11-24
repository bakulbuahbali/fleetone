
# -*- coding: utf-8 -*-
"""Contract evidence on Tool Custody transactions."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneToolAssignment(models.Model):
    _inherit = "fleetone.tool.assignment"

    contract_id = fields.Many2one(
        "fleetone.contract",
        string="Contract",
        ondelete="restrict",
        tracking=True,
        index=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('active', 'on_hold'))]",
    )

    @api.constrains("contract_id", "vehicle_id", "company_id")
    def _check_contract_scope(self):
        for assignment in self:
            if not assignment.contract_id:
                continue
            if assignment.contract_id.company_id != assignment.company_id:
                raise ValidationError(_("Tool Assignment and Contract must belong to the same company."))
            if assignment.vehicle_id:
                assignment.contract_id._validate_resource(vehicle=assignment.vehicle_id, allow_hold=True)

    def action_open_contract(self):
        self.ensure_one()
        if not self.contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}


    def action_issue(self):
        for assignment in self:
            if assignment.contract_id:
                assignment.contract_id._validate_resource(vehicle=assignment.vehicle_id or None)
        return super().action_issue()

