
# -*- coding: utf-8 -*-
"""Tickler category master restored to its named owner."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .common import require_tickler_manager


class FleetOneVehicleTicklerCategory(models.Model):
    _name = "fleetone.vehicle.tickler.category"
    _description = "FleetOne Tickler Category"
    _inherit = "fleetone.master.code.mixin"
    _order = "sequence, code, name"

    color = fields.Integer(default=0)

    @api.model_create_multi
    def create(self, vals_list):
        require_tickler_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_tickler_manager(self.env)
        return super().write(vals)

    def unlink(self):
        require_tickler_manager(self.env)
        if self.env["fleetone.vehicle.tickler"].sudo().with_context(active_test=False).search_count(
            [("category_id", "in", self.ids)]
        ):
            raise ValidationError(_("Archive a referenced Tickler Category instead of deleting it."))
        return super().unlink()



