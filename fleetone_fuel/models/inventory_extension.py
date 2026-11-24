


# -*- coding: utf-8 -*-
from odoo import fields, models


class FleetOneInventoryTransactionFuel(models.Model):
    _inherit = "fleetone.inventory.transaction"

    transaction_type = fields.Selection(
        selection_add=[("fuel", "Fuel / Tank Transaction")],
        ondelete={"fuel": "cascade"},
    )
