
# -*- coding: utf-8 -*-
"""Reverse navigation from the existing maintenance Repair Code master."""

from odoo import fields, models, _
from odoo.exceptions import UserError

from .common import require_tickler_viewer


class FleetOnePMRepairCode(models.Model):
    _inherit = "fleetone.pm.repair.code"

    tickler_count = fields.Integer(
        compute="_compute_tickler_count",
        groups="fleetone_tickler.group_fleetone_tickler_viewer",
    )

    def _compute_tickler_count(self):
        model = self.env["fleetone.vehicle.tickler"]
        for record in self:
            record.tickler_count = model.with_context(active_test=False).search_count(
                [("repair_code_id", "=", record.id)]
            )


    def write(self, vals):
        if {"code", "company_id"}.intersection(vals):
            referenced = self.env["fleetone.vehicle.tickler"].sudo().with_context(active_test=False).search_count(
                [("repair_code_id", "in", self.ids)]
            )
            if referenced:
                raise UserError(
                    _("Repair Code and Company cannot be changed while Tickler history references this code. Archive it and create a replacement instead.")
                )
        return super().write(vals)

    def unlink(self):
        referenced = self.env["fleetone.vehicle.tickler"].sudo().with_context(active_test=False).search_count(
            [("repair_code_id", "in", self.ids)]
        )
        if referenced:
            raise UserError(_("Archive this Repair Code instead of deleting it because Tickler history references it."))
        return super().unlink()

    def action_open_ticklers(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Ticklers for Repair Code"),
            "res_model": "fleetone.vehicle.tickler",
            "view_mode": "list,kanban,form",
            "domain": [("repair_code_id", "=", self.id)],
            "context": {"default_repair_code_id": self.id},
        }



