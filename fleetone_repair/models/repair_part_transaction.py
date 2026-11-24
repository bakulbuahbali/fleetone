

# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import _REPAIR_EVIDENCE_TOKEN, require_repair_viewer

class FleetOneRepairPartTransaction(models.Model):
    _name = "fleetone.repair.part.transaction"
    _description = "FleetOne RO Part Transaction"
    _order = "transaction_date desc, id desc"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, readonly=True, ondelete="restrict", index=True)
    part_line_id = fields.Many2one("fleetone.repair.part", readonly=True, ondelete="set null", index=True)
    job_id = fields.Many2one("fleetone.repair.job", required=True, readonly=True, ondelete="restrict", index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, readonly=True, ondelete="restrict", index=True)
    transaction_date = fields.Datetime(required=True, readonly=True, index=True)
    transaction_type = fields.Selection(
        [("issue","Stock Issue"),("return","Stock Return"),("vendor_issue","Vendor Part Issue"),("vendor_return","Vendor Part Return"),("vendor_added","Vendor Line Added"),("vendor_changed","Vendor Line Changed"),("vendor_removed","Vendor Line Removed")],
        required=True, readonly=True, index=True,
    )
    part_id = fields.Many2one("fleetone.part", required=True, readonly=True, ondelete="restrict", index=True)
    quantity = fields.Float(required=True, readonly=True, digits="Product Unit")
    unit_cost = fields.Monetary(readonly=True, currency_field="currency_id")
    amount = fields.Monetary(readonly=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", required=True, readonly=True)
    vendor_id = fields.Many2one("fleetone.vendor", readonly=True, ondelete="restrict")
    picking_id = fields.Many2one("stock.picking", readonly=True, ondelete="restrict")
    stock_move_id = fields.Many2one("stock.move", readonly=True, ondelete="restrict")
    user_id = fields.Many2one("res.users", required=True, readonly=True)
    note = fields.Text(readonly=True)
    before_values = fields.Text(readonly=True)
    after_values = fields.Text(readonly=True)

    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "RO Part Transaction number must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_repair_evidence_token") is not _REPAIR_EVIDENCE_TOKEN:
            raise AccessError(_("RO Part Transactions can only be created by the controlled Repair Part workflow."))
        return super().create(vals_list)

    @api.model
    def _create_from_part_line(self, line, transaction_type, quantity, picking=False, move=False):
        return self.with_context(_fleetone_repair_evidence_token=_REPAIR_EVIDENCE_TOKEN).create({
            "name": self.env["ir.sequence"].next_by_code("fleetone.repair.part.transaction") or "New",
            "repair_order_id": line.repair_order_id.id,
            "part_line_id": line.id,
            "job_id": line.job_id.id,
            "company_id": line.company_id.id,
            "vehicle_id": line.vehicle_id.id,
            "transaction_date": fields.Datetime.now(),
            "transaction_type": transaction_type,
            "part_id": line.part_id.id,
            "quantity": quantity,
            "unit_cost": line.unit_cost,
            "amount": quantity * line.unit_cost,
            "currency_id": line.currency_id.id,
            "vendor_id": line.vendor_id.id if line.vendor_id else False,
            "picking_id": picking.id if picking else False,
            "stock_move_id": move.id if move else False,
            "user_id": self.env.user.id,
            "note": line.note or False,
        })

    def write(self, vals):
        raise AccessError(_("RO Part Transactions are immutable."))

    def unlink(self):
        raise AccessError(_("RO Part Transactions cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("RO Part Transactions cannot be duplicated."))

    def action_open_repair_order(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleetone.repair.order", "res_id": self.repair_order_id.id, "view_mode": "form"}

    def action_open_picking(self):
        self.ensure_one()
        require_repair_viewer(self.env)
        if not self.picking_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"}


