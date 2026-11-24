# -*- coding: utf-8 -*-
"""Workshop navigation and one-way orchestration bridge on Repair Order."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError
from .common import require_workshop_planner


class FleetOneRepairOrder(models.Model):
    _inherit = "fleetone.repair.order"

    workshop_order_ids = fields.One2many("fleetone.workshop.order", "repair_order_id", string="Workshop Orders", readonly=True)
    workshop_order_id = fields.Many2one("fleetone.workshop.order", compute="_compute_workshop_summary", string="Workshop Order")
    workshop_order_count = fields.Integer(compute="_compute_workshop_summary")
    workshop_state = fields.Selection(related="workshop_order_id.state", string="Workshop State", readonly=True, depends=['workshop_order_ids', 'workshop_order_ids.state'])

    @api.depends("workshop_order_ids", "workshop_order_ids.state")
    def _compute_workshop_summary(self):
        for rec in self:
            orders = rec.workshop_order_ids
            rec.workshop_order_count = len(orders)
            rec.workshop_order_id = orders[:1]

    def action_create_workshop_order(self):
        self.ensure_one()
        require_workshop_planner(self.env)
        if self.repair_type != "inside":
            raise UserError(_("Workshop execution is only available for Inside Repair Orders."))
        if self.state in ("closed", "cancelled"):
            raise UserError(_("A Closed/Cancelled Repair Order cannot enter Workshop execution."))
        if self.workshop_order_ids:
            return self.action_view_workshop_order()

        site = self.company_id.fleetone_default_workshop_site_id
        if not site and self.location_id:
            site = self.env["fleetone.workshop.site"].search([
                ("location_id", "=", self.location_id.id),
                ("company_id", "=", self.company_id.id),
                ("active", "=", True),
            ], limit=1)
        if not site:
            raise UserError(_("Configure a Default Workshop Site or a Workshop Site matching this Repair Location first."))

        order = self.env["fleetone.workshop.order"].create({
            "repair_order_id": self.id,
            "site_id": site.id,
            "promised_date": self.promised_date if "promised_date" in self._fields else False,
        })
        return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": order.id, "view_mode": "form", "target": "current"}

    def action_view_workshop_order(self):
        self.ensure_one()
        if not self.workshop_order_ids:
            return self.action_create_workshop_order()
        if len(self.workshop_order_ids) == 1:
            return {"type": "ir.actions.act_window", "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_ids.id, "view_mode": "form", "target": "current"}
        return {"type": "ir.actions.act_window", "name": _("Workshop Orders"), "res_model": "fleetone.workshop.order", "view_mode": "list,form", "domain": [("repair_order_id", "=", self.id)], "context": {"default_repair_order_id": self.id}}
