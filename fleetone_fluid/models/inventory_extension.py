
# -*- coding: utf-8 -*-
"""FleetOne Inventory forward integration owned by Fluid."""

from odoo import fields, models


class FleetOneInventoryTransactionFluid(models.Model):
    _inherit = "fleetone.inventory.transaction"

    transaction_type = fields.Selection(
        selection_add=[("fluid", "Fluid Consumption")],
        ondelete={"fluid": "cascade"},
    )

