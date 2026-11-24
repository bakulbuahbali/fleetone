
# -*- coding: utf-8 -*-
"""Service/SLA Contract reference on Repair Orders."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneRepairOrder(models.Model):
    _inherit = "fleetone.repair.order"

    contract_id = fields.Many2one(
        "fleetone.contract",
        string="Service Contract",
        ondelete="restrict",
        tracking=True,
        index=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('active', 'on_hold'))]",
    )

    @api.constrains("contract_id", "vehicle_id", "company_id")
    def _check_contract_scope(self):
        for order in self:
            if not order.contract_id:
                continue
            if order.contract_id.company_id != order.company_id:
                raise ValidationError(_("Repair Order and Contract must belong to the same company."))
            order.contract_id._validate_resource(vehicle=order.vehicle_id, allow_hold=True)

    def action_open_contract(self):
        self.ensure_one()
        if not self.contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Service Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}


    def action_open(self):
        for order in self:
            if order.contract_id:
                order.contract_id._validate_resource(vehicle=order.vehicle_id)
        return super().action_open()

    def action_start_work(self):
        for order in self:
            if order.contract_id:
                order.contract_id._validate_resource(vehicle=order.vehicle_id)
        return super().action_start_work()

