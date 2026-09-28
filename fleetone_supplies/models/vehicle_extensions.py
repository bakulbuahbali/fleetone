
# -*- coding: utf-8 -*-
"""Read-only Supplies navigation from FleetOne's canonical Unit Master."""

from odoo import fields, models, _
from odoo.exceptions import AccessError


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_supplies_issue_count = fields.Integer(
        string="Supplies Issues",
        compute="_compute_fleetone_supplies_issue_count",
        groups="fleetone_supplies.group_fleetone_supplies_viewer",
    )

    def _compute_fleetone_supplies_issue_count(self):
        Issue = self.env["fleetone.supplies.tx"]
        for rec in self:
            rec.fleetone_supplies_issue_count = Issue.search_count([("vehicle_id", "=", rec.id)])

    def action_view_fleetone_supplies_issues(self):
        if not self.env.user.has_group("fleetone_supplies.group_fleetone_supplies_viewer"):
            raise AccessError(_("FleetOne Supplies Viewer access is required."))
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Supplies Issues"),
            "res_model": "fleetone.supplies.tx",
            "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

