
# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    current_contract_id = fields.Many2one(
        "fleetone.contract",
        string="Current Contract",
        compute="_compute_current_contract",
    )
    contract_count = fields.Integer(compute="_compute_current_contract")

    def _compute_current_contract(self):
        Coverage = self.env["fleetone.contract.vehicle"]
        today = fields.Date.context_today(self)
        for unit in self:
            vehicle = unit.vehicle_id
            if not vehicle:
                unit.current_contract_id = False
                unit.contract_count = 0
                continue
            rows = Coverage.search([("vehicle_id", "=", vehicle.id)])
            unit.contract_count = len(rows.mapped("contract_id"))
            current = rows.filtered(lambda row: row.is_primary and row._is_effective_on(today) and row.contract_id.state in ("active", "on_hold"))
            unit.current_contract_id = current.sorted(key=lambda row: row.date_start, reverse=True)[:1].contract_id if current else False

    def _prepare_contract_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "billing_enabled": self.billing_enabled,
            "billing_cycle": self.billing_cycle,
            "billing_rate": self.billing_rate,
            "current_earned_amount": self.current_earned_amount,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
        }

    # =========================================================
    # FUTURE INTEGRATION HOOKS
    # =========================================================
    # Owning addon: fleetone_contract
    # Add contract linkage, rental/SLA bridge, and contract smart button here.



    def action_open_contracts(self):
        self.ensure_one()
        if not self.vehicle_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Contracts"),
            "res_model": "fleetone.contract",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("vehicle_ids.vehicle_id", "=", self.vehicle_id.id)],
        }

    def action_open_current_contract(self):
        self.ensure_one()
        if not self.current_contract_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Current Contract"),
            "res_model": "fleetone.contract",
            "res_id": self.current_contract_id.id,
            "view_mode": "form",
            "target": "current",
        }

