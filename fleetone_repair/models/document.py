

# -*- coding: utf-8 -*-
"""Repair Order bridge to the canonical FleetOne Documents owner.

The bridge lives in addon #22 so addon #10 (Documents) never acquires a
forward dependency on Repair.  Removing a Repair Order link does not delete an
attachment binary; file lifecycle remains owned by fleetone_documents.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneDocumentRepairBridge(models.Model):
    _inherit = "fleetone.document"

    repair_order_id = fields.Many2one(
        "fleetone.repair.order",
        string="Repair Order",
        ondelete="set null",
        index=True,
        tracking=True,
        help="Canonical Repair Order that this document evidences.",
    )

    @api.model
    def _prepare_predecessor_links(self, values):
        vals = super()._prepare_predecessor_links(values)
        if vals.get("repair_order_id"):
            order = self.env["fleetone.repair.order"].browse(vals["repair_order_id"]).exists()
            if order:
                vals["document_scope"] = "repair"
                vals.setdefault("vehicle_id", order.vehicle_id.id)
                vals.setdefault("company_id", order.company_id.id)
        return vals

    @api.onchange("repair_order_id")
    def _onchange_repair_order_id(self):
        for record in self:
            if record.repair_order_id:
                record.document_scope = "repair"
                record.vehicle_id = record.repair_order_id.vehicle_id
                record.company_id = record.repair_order_id.company_id

    @api.constrains("repair_order_id", "vehicle_id", "company_id", "document_scope")
    def _check_repair_order_link(self):
        for record in self:
            order = record.repair_order_id
            if not order:
                continue
            if record.company_id != order.company_id:
                raise ValidationError(_("Repair Order and Document must belong to the same Company."))
            if record.vehicle_id and record.vehicle_id != order.vehicle_id:
                raise ValidationError(_("Repair Document Unit must match the Repair Order Unit."))
            if record.document_scope != "repair":
                raise ValidationError(_("A document linked to a Repair Order must use Repair scope."))


