# -*- coding: utf-8 -*-
"""Recall smart integration for the canonical FleetOne Unit master."""

from odoo import api, fields, models, _

from .common import require_recall_viewer


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_recall_line_ids = fields.One2many(
        "fleetone.recall.unit.line",
        "vehicle_id",
        string="Recall History",
        readonly=True,
    )
    fleetone_recall_count = fields.Integer(compute="_compute_fleetone_recall_metrics")
    fleetone_open_recall_count = fields.Integer(compute="_compute_fleetone_recall_metrics")
    fleetone_last_recall_campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        compute="_compute_fleetone_recall_metrics",
        string="Last Recall Campaign",
    )

    def _compute_fleetone_recall_metrics(self):
        Line = self.env["fleetone.recall.unit.line"]
        for vehicle in self:
            lines = Line.search([("vehicle_id", "=", vehicle.id)], order="id desc")
            vehicle.fleetone_recall_count = len(lines)
            vehicle.fleetone_open_recall_count = len(
                lines.filtered(lambda line: line.campaign_id.state not in ("closed", "cancelled"))
            )
            vehicle.fleetone_last_recall_campaign_id = lines[:1].campaign_id if lines else False

    def action_view_fleetone_recalls(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Recall History"),
            "res_model": "fleetone.recall.unit.line",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
        }

    def action_view_fleetone_open_recalls(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Open Unit Recalls"),
            "res_model": "fleetone.recall.unit.line",
            "view_mode": "list,form",
            "domain": [
                ("vehicle_id", "=", self.id),
                ("campaign_id.state", "not in", ["closed", "cancelled"]),
            ],
        }

