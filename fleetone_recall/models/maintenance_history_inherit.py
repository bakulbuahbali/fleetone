# -*- coding: utf-8 -*-
"""Expose Recall provenance in the already-authoritative Maintenance History."""

from odoo import fields, models

from .common import require_recall_viewer


class FleetOneMaintenanceHistory(models.Model):
    _inherit = "fleetone.maintenance.history"

    recall_campaign_id = fields.Many2one(
        related="repair_order_id.recall_campaign_id",
        string="Recall Campaign",
        store=True,
        readonly=True,
        index=True,
    )
    recall_unit_line_id = fields.Many2one(
        related="repair_order_id.recall_unit_line_id",
        string="Recall Unit",
        store=True,
        readonly=True,
        index=True,
    )

    def action_open_recall_campaign(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        if not self.recall_campaign_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.recall.campaign",
            "res_id": self.recall_campaign_id.id,
            "view_mode": "form",
            "target": "current",
        }

