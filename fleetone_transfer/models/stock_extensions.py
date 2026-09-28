
# -*- coding: utf-8 -*-
"""Odoo Stock evidence links owned by FleetOne Inventory Transfer.

Physical stock remains authoritative in Odoo Stock. These fields only provide
traceability back to the FleetOne business document and line that created the
internal movement.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _TRANSFER_STOCK_LINK_TOKEN


class StockPicking(models.Model):
    _inherit = "stock.picking"

    fleetone_inventory_transfer_id = fields.Many2one(
        "fleetone.inventory.transfer",
        string="FleetOne Inventory Transfer",
        readonly=True,
        copy=False,
        index=True,
        ondelete="set null",
    )

    @api.model_create_multi
    def create(self, vals_list):
        protected = {"fleetone_inventory_transfer_id"}
        trusted = (
            self.env.context.get("_fleetone_transfer_stock_link_token")
            is _TRANSFER_STOCK_LINK_TOKEN
        )
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("FleetOne Transfer stock links are workflow-controlled."))
        return super().create(vals_list)

    def write(self, vals):
        protected = {"fleetone_inventory_transfer_id"}
        trusted = (
            self.env.context.get("_fleetone_transfer_stock_link_token")
            is _TRANSFER_STOCK_LINK_TOKEN
        )
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("FleetOne Transfer stock links are workflow-controlled."))
        return super().write(vals)

    def action_open_fleetone_inventory_transfer(self):
        self.ensure_one()
        if not self.fleetone_inventory_transfer_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Inventory Transfer"),
            "res_model": "fleetone.inventory.transfer",
            "res_id": self.fleetone_inventory_transfer_id.id,
            "view_mode": "form",
            "target": "current",
        }


class StockMove(models.Model):
    _inherit = "stock.move"

    fleetone_inventory_transfer_line_id = fields.Many2one(
        "fleetone.inventory.transfer.line",
        string="FleetOne Transfer Line",
        readonly=True,
        copy=False,
        index=True,
        ondelete="set null",
    )

    @api.model_create_multi
    def create(self, vals_list):
        protected = {"fleetone_inventory_transfer_line_id"}
        trusted = (
            self.env.context.get("_fleetone_transfer_stock_link_token")
            is _TRANSFER_STOCK_LINK_TOKEN
        )
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("FleetOne Transfer move links are workflow-controlled."))
        return super().create(vals_list)

    def write(self, vals):
        protected = {"fleetone_inventory_transfer_line_id"}
        trusted = (
            self.env.context.get("_fleetone_transfer_stock_link_token")
            is _TRANSFER_STOCK_LINK_TOKEN
        )
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("FleetOne Transfer move links are workflow-controlled."))
        return super().write(vals)

