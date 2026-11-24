



# -*- coding: utf-8 -*-
"""Vehicle condition master.

FleetWise uses a Condition Code to describe the current physical condition of a
unit.  This is a true vehicle-master reference and therefore belongs here.
"""

from odoo import fields, models


class FleetOneVehicleCondition(models.Model):
    _name = "fleetone.vehicle.condition"
    _description = "FleetOne Vehicle Condition"
    _inherit = ["fleetone.master.code.mixin"]
    _order = "sequence, code, id"

    condition_category = fields.Selection(
        [
            ("excellent", "Excellent"),
            ("good", "Good"),
            ("fair", "Fair"),
            ("poor", "Poor"),
            ("damaged", "Damaged"),
            ("other", "Other"),
        ],
        string="Condition Category",
        default="good",
        required=True,
        help="Normalized category used for filters and reporting.",
    )
    blocks_operation = fields.Boolean(
        string="Blocks Operation",
        help="If enabled, this condition indicates the unit should not be dispatched.",
    )
    color = fields.Integer(string="Color Index")





