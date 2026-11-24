# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from odoo.addons.fleetone_tire.models.common import _TIRE_PURCHASE_SERIALIZE_TOKEN, require_tire_user


class FleetOneTireCreateFromPurchaseWizard(models.TransientModel):
    _name = "fleetone.tire.create.from.purchase.wizard"
    _description = "Create FleetOne Tires from Received Purchase Line"

    purchase_line_id = fields.Many2one("purchase.order.line", required=True, readonly=True)
    company_id = fields.Many2one(related="purchase_line_id.company_id", readonly=True)
    part_id = fields.Many2one(related="purchase_line_id.fleetone_part_id", readonly=True)
    received_qty = fields.Float(related="purchase_line_id.qty_received", readonly=True)
    existing_tire_count = fields.Integer(compute="_compute_availability")
    available_qty = fields.Float(compute="_compute_availability", digits="Product Unit")
    quantity_to_create = fields.Integer(required=True, default=1)
    definition_id = fields.Many2one(
        "fleetone.tire.definition", required=True, domain="[('company_id','=',company_id),('active','=',True)]"
    )
    manufacturer_id = fields.Many2one(
        "fleetone.tire.manufacturer", required=True, domain="[('company_id','=',company_id),('active','=',True)]"
    )
    location_id = fields.Many2one(
        "fleetone.tire.location", string="Initial Tire Location", required=True,
        domain="[('company_id','=',company_id),('active','=',True),('is_mounted','=',False)]",
    )
    tire_product_id = fields.Many2one('fleetone.tire.product', string='Tire Product',
        domain="[('company_id','=',company_id),('part_id','=',part_id),('active','=',True)]")

    @api.onchange('tire_product_id')
    def _onchange_catalogue_product(self):
        if self.tire_product_id:
            self.definition_id = self.tire_product_id.definition_id
            self.manufacturer_id = self.tire_product_id.manufacturer_id

    purchase_date = fields.Date(default=fields.Date.context_today, required=True)
    manufacturer_serials = fields.Text(help='Optional: one manufacturer serial per Tire, in creation order.')
    dot_code = fields.Char(string='Shared DOT / Factory Mark')
    manufacturing_week = fields.Integer()
    manufacturing_year = fields.Integer()
    warranty_start = fields.Date()
    warranty_end = fields.Date()
    note = fields.Text()

    @api.depends("purchase_line_id", "received_qty")
    def _compute_availability(self):
        Tire = self.env["fleetone.tire"]
        for wizard in self:
            count = Tire.search_count([("purchase_order_line_id", "=", wizard.purchase_line_id.id)]) if wizard.purchase_line_id else 0
            wizard.existing_tire_count = count
            wizard.available_qty = max(wizard.received_qty - count, 0.0)

    @api.onchange("purchase_line_id")
    def _onchange_purchase_line(self):
        for wizard in self:
            part = wizard.purchase_line_id.fleetone_part_id
            if part:
                wizard.definition_id = part.fleetone_default_tire_definition_id
                wizard.manufacturer_id = part.fleetone_default_tire_manufacturer_id

    def action_confirm(self):
        self.ensure_one()
        require_tire_user(self.env)
        line = self.purchase_line_id
        part = line.fleetone_part_id
        if not part or not part.fleetone_is_tire_part:
            raise UserError(_("The Purchase line must reference a FleetOne Part marked as Tire Part."))
        if self.quantity_to_create <= 0:
            raise ValidationError(_("Quantity to Create must be greater than zero."))
        if self.quantity_to_create > int(self.available_qty + 1e-9):
            raise ValidationError(_("Quantity to Create cannot exceed unrepresented received Tire quantity."))
        if self.location_id.is_mounted:
            raise ValidationError(_("Newly received Tires must start at a non-mounted Inventory / Spare Tire Location."))

        # Refresh received representation under the PO-line lock.
        self.env.cr.execute('SELECT id FROM purchase_order_line WHERE id = %s FOR UPDATE', [line.id])
        line.invalidate_recordset()
        self.invalidate_recordset(['existing_tire_count', 'available_qty'])
        self._compute_availability()
        if self.quantity_to_create > int(self.available_qty + 1e-9):
            raise ValidationError(_("Received quantity has already been serialized by another operation."))
        if self.tire_product_id and self.tire_product_id.part_id != part:
            raise ValidationError(_("Tire Product must link to the received Purchase Part."))
        net_unit_cost = line._fleetone_tire_received_unit_cost_company()
        vendor = line.order_id.fleetone_vendor_id
        serials = [x.strip().upper() for x in (self.manufacturer_serials or '').splitlines() if x.strip()]
        if serials and (len(serials) != self.quantity_to_create or len(set(serials)) != len(serials)):
            raise ValidationError(_("Provide exactly one unique manufacturer serial per Tire, or leave all serials empty."))
        vals = []
        for _index in range(self.quantity_to_create):
            vals.append({
                "tire_id": "New", "company_id": line.company_id.id,
                "tire_product_id": self.tire_product_id.id or False,
                "manufacturer_serial": serials[_index] if serials else False,
                "dot_code": self.dot_code, "manufacturing_week": self.manufacturing_week,
                "manufacturing_year": self.manufacturing_year,
                "warranty_start": self.warranty_start, "warranty_end": self.warranty_end,
                "definition_id": self.definition_id.id, "manufacturer_id": self.manufacturer_id.id,
                "part_id": part.id, "location_id": self.location_id.id,
                "purchase_order_line_id": line.id, "purchase_vendor_id": vendor.id if vendor else False,
                "purchase_date": self.purchase_date, "purchase_cost": net_unit_cost,
                "note": self.note,
            })
        tires = self.env["fleetone.tire"].with_company(line.company_id).with_context(
            _fleetone_tire_purchase_serialize_token=_TIRE_PURCHASE_SERIALIZE_TOKEN
        ).create(vals)
        return {
            "type": "ir.actions.act_window", "name": _("Created Tires"), "res_model": "fleetone.tire",
            "view_mode": "list,form", "domain": [("id", "in", tires.ids)],
        }

