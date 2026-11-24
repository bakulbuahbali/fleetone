
# -*- coding: utf-8 -*-
"""Contract commercial reference on Purchase Orders."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    fleetone_contract_id = fields.Many2one(
        "fleetone.contract",
        string="FleetOne Contract",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('active', 'on_hold'))]",
    )

    @api.constrains("fleetone_contract_id", "partner_id", "company_id")
    def _check_fleetone_contract_scope(self):
        for order in self:
            contract = order.fleetone_contract_id
            if not contract:
                continue
            if contract.company_id != order.company_id:
                raise ValidationError(_("Purchase Order and Contract must belong to the same company."))
            if contract.partner_id.commercial_partner_id != order.partner_id.commercial_partner_id:
                raise ValidationError(_("Purchase Order Vendor must match the Contract Counterparty."))
            contract._validate_resource(allow_hold=True)

    def action_open_fleetone_contract(self):
        self.ensure_one()
        if not self.fleetone_contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("FleetOne Contract"), "res_model": "fleetone.contract", "res_id": self.fleetone_contract_id.id, "view_mode": "form", "target": "current"}


    def button_confirm(self):
        for order in self:
            if order.fleetone_contract_id:
                order.fleetone_contract_id._validate_resource()
        return super().button_confirm()

