# -*- coding: utf-8 -*-
"""FleetWise-style Post Tagged Fluid Tickets process."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class FleetOneFluidPostWizard(models.TransientModel):
    _name = "fleetone.fluid.post.wizard"
    _description = "Post Tagged FleetOne Fluid Tickets"

    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company
    )
    ticket_ids = fields.Many2many(
        "fleetone.fluid.ticket",
        string="Tagged Tickets",
        domain="[('company_id', '=', company_id), ('tagged', '=', True), ('state', 'in', ('draft', 'validated'))]",
    )
    validate_drafts = fields.Boolean(
        default=True,
        help="Validate Draft tagged tickets before posting them.",
    )

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        if "ticket_ids" in fields_list:
            active_ids = self.env.context.get("active_ids") or []
            domain = [
                ("company_id", "=", self.env.company.id),
                ("tagged", "=", True),
                ("state", "in", ["draft", "validated"]),
            ]
            if active_ids and self.env.context.get("active_model") == "fleetone.fluid.ticket":
                domain.append(("id", "in", active_ids))
            tickets = self.env["fleetone.fluid.ticket"].search(domain, order="transaction_date, id")
            values["ticket_ids"] = [(6, 0, tickets.ids)]
        return values

    def action_post_tagged(self):
        self.ensure_one()
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("fleetone_fluid.group_fleetone_fluid_user")
        ):
            raise AccessError(_("FleetOne Fluid User access is required."))
        tickets = self.ticket_ids.sorted(lambda ticket: (ticket.transaction_date, ticket.id))
        if not tickets:
            raise UserError(_("No tagged Draft/Validated Fluid Tickets were selected."))
        for ticket in tickets:
            if ticket.company_id != self.company_id:
                raise UserError(_("All tickets must belong to the selected company."))
            if ticket.state == "draft":
                if not self.validate_drafts:
                    raise UserError(_("Ticket %s is still Draft.") % ticket.name)
                ticket.action_validate()
            result = ticket.action_post()
            if isinstance(result, dict):
                return result
        return {
            "type": "ir.actions.act_window",
            "name": _("Posted Fluid Tickets"),
            "res_model": "fleetone.fluid.ticket",
            "view_mode": "list,form",
            "domain": [("id", "in", tickets.ids)],
        }


