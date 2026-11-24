# -*- coding: utf-8 -*-
"""Protected stock evidence links for Fluid Ticket issue/reversal flows."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import _FLUID_STOCK_LINK_TOKEN


class StockPickingFluid(models.Model):
    _inherit = "stock.picking"

    fleetone_fluid_ticket_id = fields.Many2one(
        "fleetone.fluid.ticket",
        string="FleetOne Fluid Ticket",
        index=True,
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    fleetone_fluid_flow = fields.Selection(
        [("issue", "Fluid Issue"), ("void_reversal", "Fluid Void Reversal")],
        string="FleetOne Fluid Flow",
        readonly=True,
        copy=False,
        index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_fluid_stock_link_token") is _FLUID_STOCK_LINK_TOKEN
        if not trusted and any(
            vals.get("fleetone_fluid_ticket_id") or vals.get("fleetone_fluid_flow")
            for vals in vals_list
        ):
            raise AccessError(_("Fluid Ticket stock links are controlled by the Fluid workflow."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_fluid_stock_link_token") is _FLUID_STOCK_LINK_TOKEN
        if {"fleetone_fluid_ticket_id", "fleetone_fluid_flow"}.intersection(vals) and not trusted:
            raise AccessError(_("Fluid Ticket stock links are controlled by the Fluid workflow."))
        return super().write(vals)

    def action_open_fleetone_fluid_ticket(self):
        self.ensure_one()
        if not self.fleetone_fluid_ticket_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.fluid.ticket",
            "res_id": self.fleetone_fluid_ticket_id.id,
            "view_mode": "form",
        }


class StockMoveFluid(models.Model):
    _inherit = "stock.move"

    fleetone_fluid_ticket_id = fields.Many2one(
        "fleetone.fluid.ticket",
        string="FleetOne Fluid Ticket",
        index=True,
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    fleetone_fluid_flow = fields.Selection(
        [("issue", "Fluid Issue"), ("void_reversal", "Fluid Void Reversal")],
        string="FleetOne Fluid Flow",
        readonly=True,
        copy=False,
        index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_fluid_stock_link_token") is _FLUID_STOCK_LINK_TOKEN
        if not trusted and any(
            vals.get("fleetone_fluid_ticket_id") or vals.get("fleetone_fluid_flow")
            for vals in vals_list
        ):
            raise AccessError(_("Fluid Ticket stock-move links are controlled by the Fluid workflow."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_fluid_stock_link_token") is _FLUID_STOCK_LINK_TOKEN
        if {"fleetone_fluid_ticket_id", "fleetone_fluid_flow"}.intersection(vals) and not trusted:
            raise AccessError(_("Fluid Ticket stock-move links are controlled by the Fluid workflow."))
        return super().write(vals)

    def action_open_fleetone_fluid_ticket(self):
        self.ensure_one()
        if not self.fleetone_fluid_ticket_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.fluid.ticket",
            "res_id": self.fleetone_fluid_ticket_id.id,
            "view_mode": "form",
        }


