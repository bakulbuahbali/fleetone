


# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import UserError


class FleetOneFuelPostWizard(models.TransientModel):
    _name = "fleetone.fuel.post.wizard"
    _description = "Post Tagged Fuel Tickets"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    date_from = fields.Datetime()
    date_to = fields.Datetime()

    def action_post_tagged(self):
        self.ensure_one()
        domain = [("company_id", "=", self.company_id.id), ("tagged", "=", True), ("state", "in", ["draft", "validated"])]
        if self.date_from:
            domain.append(("transaction_date", ">=", self.date_from))
        if self.date_to:
            domain.append(("transaction_date", "<=", self.date_to))
        tickets = self.env["fleetone.fuel.ticket"].search(domain, order="transaction_date, id")
        if not tickets:
            raise UserError(_("No tagged Fuel Tickets match this scope."))
        for ticket in tickets:
            result = ticket.action_post()
            if isinstance(result, dict):
                return result
        return {"type": "ir.actions.act_window", "name": _("Posted Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("id", "in", tickets.ids)]}
