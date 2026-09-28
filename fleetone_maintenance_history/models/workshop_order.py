# -*- coding: utf-8 -*-
"""Workshop integration without moving transactional ownership out of Workshop."""

from odoo import api, fields, models, _


class FleetOneWorkshopOrder(models.Model):
    _inherit = "fleetone.workshop.order"

    maintenance_history_count = fields.Integer(compute="_compute_maintenance_history_count")

    def _compute_maintenance_history_count(self):
        History = self.env["fleetone.maintenance.history"]
        for record in self:
            record.maintenance_history_count = History.search_count([("repair_order_id", "=", record.repair_order_id.id)])

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(records.mapped("repair_order_id"))
        return records

    def write(self, vals):
        orders = self.mapped("repair_order_id")
        result = super().write(vals)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders | self.mapped("repair_order_id"))
        return result

    def unlink(self):
        orders = self.mapped("repair_order_id")
        result = super().unlink()
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(orders)
        return result

    def action_view_maintenance_history(self):
        self.ensure_one()
        history = self.env["fleetone.maintenance.history"].search([("repair_order_id", "=", self.repair_order_id.id)], limit=1)
        if not history:
            history = self.env["fleetone.maintenance.history"].sync_from_repair_orders(self.repair_order_id)
        return {
            "type": "ir.actions.act_window",
            "name": _("Maintenance History"),
            "res_model": "fleetone.maintenance.history",
            "res_id": history.id,
            "view_mode": "form",
            "target": "current",
        }

