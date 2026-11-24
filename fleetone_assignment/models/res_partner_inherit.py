
# -*- coding: utf-8 -*-
"""Assignment navigation for customer/operational partners."""

from odoo import fields, models, _


class ResPartner(models.Model):
    _inherit = "res.partner"

    fleetone_operational_assignment_count = fields.Integer(
        string="FleetOne Operational Assignments",
        compute="_compute_fleetone_operational_assignment_count",
    )

    def _compute_fleetone_operational_assignment_count(self):
        Assignment = self.env["fleetone.assignment"]
        for partner in self:
            partner.fleetone_operational_assignment_count = Assignment.search_count(
                [("partner_id", "child_of", partner.commercial_partner_id.id)]
            )

    def action_open_fleetone_operational_assignments(self):
        self.ensure_one()
        commercial = self.commercial_partner_id
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Assignments"),
            "res_model": "fleetone.assignment",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("partner_id", "child_of", commercial.id)],
            "context": {"default_partner_id": commercial.id},
        }

