
# -*- coding: utf-8 -*-
"""FleetWise Contract Code parity on the canonical Unit master."""

from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_contract_count = fields.Integer(compute="_compute_fleetone_contract_stats")
    fleetone_primary_contract_id = fields.Many2one("fleetone.contract", string="Primary Contract", compute="_compute_fleetone_contract_stats")
    fleetone_contract_code = fields.Char(string="Contract Code", compute="_compute_fleetone_contract_stats")

    def _compute_fleetone_contract_stats(self):
        Coverage = self.env["fleetone.contract.vehicle"]
        today = fields.Date.context_today(self)
        for vehicle in self:
            rows = Coverage.search([("vehicle_id", "=", vehicle.id)])
            vehicle.fleetone_contract_count = len(rows.mapped("contract_id"))
            current = rows.filtered(lambda row: row.is_primary and row._is_effective_on(today) and row.contract_id.state in ("active", "on_hold"))
            contract = current.sorted(key=lambda row: row.date_start, reverse=True)[:1].contract_id if current else False
            vehicle.fleetone_primary_contract_id = contract
            vehicle.fleetone_contract_code = contract.contract_code if contract else False

    def action_open_fleetone_contracts(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Unit Contracts"), "res_model": "fleetone.contract", "view_mode": "list,form,kanban,calendar", "domain": [("vehicle_ids.vehicle_id", "=", self.id)], "context": {"default_company_id": self.company_id.id}}

    def action_open_fleetone_primary_contract(self):
        self.ensure_one()
        if not self.fleetone_primary_contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Primary Contract"), "res_model": "fleetone.contract", "res_id": self.fleetone_primary_contract_id.id, "view_mode": "form", "target": "current"}

