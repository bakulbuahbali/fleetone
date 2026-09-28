
# -*- coding: utf-8 -*-
"""Module-private capabilities used only by trusted in-process workflows."""

_SUPPLIES_INTERNAL_TOKEN = object()
_SUPPLIES_LINE_INTERNAL_TOKEN = object()
_SUPPLIES_STOCK_LINK_TOKEN = object()


from odoo import models, _
from odoo.exceptions import AccessError


class FleetOneSuppliesAccessMixin(models.AbstractModel):
    """Small authorization helper; UI visibility never substitutes for this gate."""

    _name = "fleetone.supplies.access.mixin"
    _description = "FleetOne Supplies Access Helper"

    def _require_supplies_viewer(self):
        if not self.env.user.has_group("fleetone_supplies.group_fleetone_supplies_viewer"):
            raise AccessError(_("FleetOne Supplies Viewer access is required."))
        return True

    def _require_supplies_user(self):
        if not self.env.user.has_group("fleetone_supplies.group_fleetone_supplies_user"):
            raise AccessError(_("FleetOne Supplies User access is required."))
        return True

    def _require_supplies_manager(self):
        if not self.env.user.has_group("fleetone_supplies.group_fleetone_supplies_manager"):
            raise AccessError(_("FleetOne Supplies Manager access is required."))
        return True

