
# -*- coding: utf-8 -*-
"""Optional Contract context on controlled Unit–Driver Assignments."""

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOneAssignment(models.Model):
    _inherit = "fleetone.assignment"

    contract_id = fields.Many2one(
        "fleetone.contract",
        string="Contract",
        ondelete="restrict",
        tracking=True,
        index=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('active', 'on_hold'))]",
    )

    def _validate_header_policy(self):
        result = super()._validate_header_policy()
        for assignment in self:
            if not assignment.contract_id:
                continue
            assignment.contract_id._validate_resource(check_date=assignment.planned_start.date() if assignment.planned_start else None, allow_hold=True)
            for line in assignment.line_ids:
                assignment.contract_id._validate_resource(vehicle=line.vehicle_id, check_date=assignment.planned_start.date() if assignment.planned_start else None, allow_hold=True)
        return result

    def action_open_contract(self):
        self.ensure_one()
        if not self.contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}

