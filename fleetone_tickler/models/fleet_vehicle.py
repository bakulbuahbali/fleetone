
# -*- coding: utf-8 -*-
"""Unit Master navigation for Ticklers; no second Unit master is created."""

from odoo import api, fields, models, _

from .common import require_tickler_user, require_tickler_viewer


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_tickler_ids = fields.One2many(
        "fleetone.vehicle.tickler",
        "vehicle_id",
        string="Ticklers",
        groups="fleetone_tickler.group_fleetone_tickler_viewer",
    )
    fleetone_tickler_open_count = fields.Integer(
        compute="_compute_fleetone_tickler_counts",
        groups="fleetone_tickler.group_fleetone_tickler_viewer",
    )
    fleetone_tickler_due_count = fields.Integer(
        compute="_compute_fleetone_tickler_counts",
        groups="fleetone_tickler.group_fleetone_tickler_viewer",
    )
    fleetone_tickler_history_count = fields.Integer(
        compute="_compute_fleetone_tickler_counts",
        groups="fleetone_tickler.group_fleetone_tickler_viewer",
    )

    def _compute_fleetone_tickler_counts(self):
        model = self.env["fleetone.vehicle.tickler"]
        for vehicle in self:
            vehicle.fleetone_tickler_open_count = model.search_count(
                [("vehicle_id", "=", vehicle.id), ("state", "=", "open")]
            )
            vehicle.fleetone_tickler_due_count = model.search_count(
                [
                    ("vehicle_id", "=", vehicle.id),
                    ("state", "=", "open"),
                    ("status", "in", ["due", "overdue", "escalated"]),
                ]
            )
            vehicle.fleetone_tickler_history_count = model.with_context(active_test=False).search_count(
                [("vehicle_id", "=", vehicle.id)]
            )

    def action_open_ticklers(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Ticklers"),
            "res_model": "fleetone.vehicle.tickler",
            "view_mode": "list,kanban,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_open_due_ticklers(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Due Ticklers"),
            "res_model": "fleetone.vehicle.tickler",
            "view_mode": "list,kanban,form",
            "domain": [
                ("vehicle_id", "=", self.id),
                ("state", "=", "open"),
                ("status", "in", ["due", "overdue", "escalated"]),
            ],
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_report_tickler_finding(self):
        self.ensure_one()
        require_tickler_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Report Tickler Finding"),
            "res_model": "fleetone.tickler.pretrip.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }



