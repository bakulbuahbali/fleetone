
# -*- coding: utf-8 -*-
"""Supplies issue history navigation from FleetOne Part."""

from odoo import fields, models, _
from odoo.exceptions import AccessError


class FleetOnePart(models.Model):
    _inherit = "fleetone.part"

    supplies_issue_line_count = fields.Integer(
        string="Supplies Issue Lines",
        compute="_compute_supplies_issue_line_count",
        groups="fleetone_supplies.group_fleetone_supplies_viewer",
    )

    def _compute_supplies_issue_line_count(self):
        Line = self.env["fleetone.supplies.tx.line"]
        for rec in self:
            rec.supplies_issue_line_count = Line.search_count([("part_id", "=", rec.id)])

    def action_view_supplies_issue_lines(self):
        if not self.env.user.has_group("fleetone_supplies.group_fleetone_supplies_viewer"):
            raise AccessError(_("FleetOne Supplies Viewer access is required."))
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Supplies Issue Lines"),
            "res_model": "fleetone.supplies.tx.line",
            "view_mode": "list",
            "domain": [("part_id", "=", self.id)],
            "context": {"create": False},
        }

