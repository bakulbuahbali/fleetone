
# -*- coding: utf-8 -*-
"""Contract obligations for reusable Tool Kits."""

from odoo import fields, models, _


class FleetOneToolKit(models.Model):
    _inherit = "fleetone.tool.kit"

    contract_ids = fields.Many2many(
        "fleetone.contract",
        "f1_contract_tool_kit_rel",
        "tool_kit_id",
        "contract_id",
        string="Contracts",
        readonly=True,
        compute="_compute_contract_ids",
    )
    contract_count = fields.Integer(compute="_compute_contract_ids")

    def _compute_contract_ids(self):
        Line = self.env["fleetone.contract.line"]
        for kit in self:
            contracts = Line.search([("tool_kit_id", "=", kit.id)]).mapped("contract_id")
            kit.contract_ids = contracts
            kit.contract_count = len(contracts)

    def action_open_contracts(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Tool Kit Contracts"), "res_model": "fleetone.contract", "view_mode": "list,form", "domain": [("line_ids.tool_kit_id", "=", self.id)]}

