
# -*- coding: utf-8 -*-

from odoo import fields, models, _


class ResPartner(models.Model):
    _inherit = "res.partner"

    fleetone_contract_count = fields.Integer(compute="_compute_fleetone_contract_count")
    fleetone_active_contract_count = fields.Integer(compute="_compute_fleetone_contract_count")

    def _compute_fleetone_contract_count(self):
        Contract = self.env["fleetone.contract"]
        for partner in self:
            partner.fleetone_contract_count = Contract.search_count([("partner_id", "=", partner.id)])
            partner.fleetone_active_contract_count = Contract.search_count([("partner_id", "=", partner.id), ("state", "in", ("active", "on_hold"))])

    def action_open_fleetone_contracts(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("FleetOne Contracts"), "res_model": "fleetone.contract", "view_mode": "list,form,kanban,calendar", "domain": [("partner_id", "=", self.id)], "context": {"default_partner_id": self.id}}

