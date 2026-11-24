


# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError


class FleetOneFuelRecalculateWizard(models.TransientModel):
    _name = "fleetone.fuel.recalculate.wizard"
    _description = "Recalculate Fuel Efficiency"

    vehicle_id = fields.Many2one("fleet.vehicle", required=True, domain="[('fleetone_unit_id', '!=', False)]")
    date_from = fields.Datetime()
    date_to = fields.Datetime()

    def action_recalculate(self):
        self.ensure_one()
        domain = [("vehicle_id", "=", self.vehicle_id.id), ("state", "in", ["posted", "voided"])]
        if self.date_from:
            domain.append(("transaction_date", ">=", self.date_from))
        if self.date_to:
            domain.append(("transaction_date", "<=", self.date_to))
        tickets = self.env["fleetone.fuel.ticket"].search(domain, order="transaction_date, id")
        if not tickets:
            raise UserError(_("No posted Fuel Tickets match this Unit/date scope."))
        tickets.recalculate_efficiency()
        return {"type": "ir.actions.act_window", "name": _("Recalculated Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("id", "in", tickets.ids)]}
