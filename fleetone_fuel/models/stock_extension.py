


# -*- coding: utf-8 -*-
"""Protected Odoo Stock links for Fuel issue, tank receipt and void flows."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _FUEL_STOCK_LINK_TOKEN


class StockPickingFuel(models.Model):
    _inherit = "stock.picking"

    fleetone_fuel_ticket_id = fields.Many2one("fleetone.fuel.ticket", readonly=True, copy=False, index=True, ondelete="set null")
    fleetone_fuel_tank_receipt_id = fields.Many2one("fleetone.fuel.tank.receipt", readonly=True, copy=False, index=True, ondelete="set null")
    fleetone_fuel_flow = fields.Selection([
        ("issue", "Fuel Issue"), ("void_reversal", "Fuel Void Reversal"), ("tank_receipt", "Tank Receipt")
    ], readonly=True, copy=False, index=True)

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_fuel_stock_link_token") is _FUEL_STOCK_LINK_TOKEN
        protected = {"fleetone_fuel_ticket_id", "fleetone_fuel_tank_receipt_id", "fleetone_fuel_flow"}
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("Fuel stock links are controlled by the Fuel owner workflow."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_fuel_stock_link_token") is _FUEL_STOCK_LINK_TOKEN
        if {"fleetone_fuel_ticket_id", "fleetone_fuel_tank_receipt_id", "fleetone_fuel_flow"}.intersection(vals) and not trusted:
            raise AccessError(_("Fuel stock links are controlled by the Fuel owner workflow."))
        return super().write(vals)

    def action_open_fleetone_fuel_source(self):
        self.ensure_one()
        if self.fleetone_fuel_ticket_id:
            return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.ticket", "res_id": self.fleetone_fuel_ticket_id.id, "view_mode": "form"}
        if self.fleetone_fuel_tank_receipt_id:
            return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.tank.receipt", "res_id": self.fleetone_fuel_tank_receipt_id.id, "view_mode": "form"}
        return False


class StockMoveFuel(models.Model):
    _inherit = "stock.move"

    fleetone_fuel_ticket_id = fields.Many2one("fleetone.fuel.ticket", readonly=True, copy=False, index=True, ondelete="set null")
    fleetone_fuel_tank_receipt_id = fields.Many2one("fleetone.fuel.tank.receipt", readonly=True, copy=False, index=True, ondelete="set null")
    fleetone_fuel_flow = fields.Selection([
        ("issue", "Fuel Issue"), ("void_reversal", "Fuel Void Reversal"), ("tank_receipt", "Tank Receipt")
    ], readonly=True, copy=False, index=True)

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_fuel_stock_link_token") is _FUEL_STOCK_LINK_TOKEN
        protected = {"fleetone_fuel_ticket_id", "fleetone_fuel_tank_receipt_id", "fleetone_fuel_flow"}
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("Fuel stock-move links are controlled by the Fuel owner workflow."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_fuel_stock_link_token") is _FUEL_STOCK_LINK_TOKEN
        if {"fleetone_fuel_ticket_id", "fleetone_fuel_tank_receipt_id", "fleetone_fuel_flow"}.intersection(vals) and not trusted:
            raise AccessError(_("Fuel stock-move links are controlled by the Fuel owner workflow."))
        return super().write(vals)
