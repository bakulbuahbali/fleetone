# -*- coding: utf-8 -*-
"""Repair Order integration: source-owned lifecycle, history-owned review."""

from odoo import api, fields, models, _


class FleetOneRepairOrder(models.Model):
    _inherit = "fleetone.repair.order"

    maintenance_history_ids = fields.One2many(
        "fleetone.maintenance.history",
        "repair_order_id",
        string="Maintenance History",
        readonly=True,
    )
    maintenance_history_count = fields.Integer(compute="_compute_maintenance_history_count")

    @api.depends("maintenance_history_ids")
    def _compute_maintenance_history_count(self):
        for record in self:
            record.maintenance_history_count = len(record.maintenance_history_ids)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(records)
        return records

    def write(self, vals):
        result = super().write(vals)
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(self)
        return result

    def action_view_maintenance_history(self):
        self.ensure_one()
        history = self.env["fleetone.maintenance.history"].search([("repair_order_id", "=", self.id)], limit=1)
        if not history:
            history = self.env["fleetone.maintenance.history"].sync_from_repair_orders(self)
        return {
            "type": "ir.actions.act_window",
            "name": _("Maintenance History"),
            "res_model": "fleetone.maintenance.history",
            "res_id": history.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_refresh_maintenance_history(self):
        self.env["fleetone.maintenance.history"].sync_from_repair_orders(self)
        return self.action_view_maintenance_history() if len(self) == 1 else True

