
# -*- coding: utf-8 -*-
"""Traceability links from Odoo Stock evidence to FleetOne Supplies documents."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _SUPPLIES_STOCK_LINK_TOKEN


class StockPicking(models.Model):
    _inherit = "stock.picking"

    fleetone_supplies_tx_id = fields.Many2one(
        "fleetone.supplies.tx",
        string="FleetOne Supplies Issue",
        readonly=True,
        copy=False,
        index=True,
        ondelete="set null",
        groups="fleetone_supplies.group_fleetone_supplies_user",
    )

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_supplies_stock_link_token") is _SUPPLIES_STOCK_LINK_TOKEN
        if not trusted and any("fleetone_supplies_tx_id" in vals for vals in vals_list):
            raise AccessError(_("FleetOne Supplies stock links are workflow-controlled."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_supplies_stock_link_token") is _SUPPLIES_STOCK_LINK_TOKEN
        if "fleetone_supplies_tx_id" in vals and not trusted:
            raise AccessError(_("FleetOne Supplies stock links are workflow-controlled."))
        return super().write(vals)

    def action_open_fleetone_supplies_issue(self):
        if not self.env.user.has_group("fleetone_supplies.group_fleetone_supplies_user"):
            raise AccessError(_("FleetOne Supplies User access is required."))
        self.ensure_one()
        if not self.fleetone_supplies_tx_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Supplies Issue"),
            "res_model": "fleetone.supplies.tx",
            "res_id": self.fleetone_supplies_tx_id.id,
            "view_mode": "form",
            "target": "current",
        }


class StockMove(models.Model):
    _inherit = "stock.move"

    fleetone_supplies_tx_line_id = fields.Many2one(
        "fleetone.supplies.tx.line",
        string="FleetOne Supplies Line",
        readonly=True,
        copy=False,
        index=True,
        ondelete="set null",
        groups="fleetone_supplies.group_fleetone_supplies_user",
    )

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_supplies_stock_link_token") is _SUPPLIES_STOCK_LINK_TOKEN
        if not trusted and any("fleetone_supplies_tx_line_id" in vals for vals in vals_list):
            raise AccessError(_("FleetOne Supplies move links are workflow-controlled."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_supplies_stock_link_token") is _SUPPLIES_STOCK_LINK_TOKEN
        if "fleetone_supplies_tx_line_id" in vals and not trusted:
            raise AccessError(_("FleetOne Supplies move links are workflow-controlled."))
        return super().write(vals)

