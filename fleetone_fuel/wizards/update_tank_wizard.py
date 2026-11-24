


# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError


class FleetOneFuelUpdateTankWizard(models.TransientModel):
    _name = "fleetone.fuel.update.tank.wizard"
    _description = "FleetWise Update Tank"

    tank_id = fields.Many2one("fleetone.fuel.tank", required=True, domain="[('state', '=', 'active')]")
    vendor_id = fields.Many2one("fleetone.vendor", required=True, domain="[('company_id', '=', company_id), ('active', '=', True)]")
    company_id = fields.Many2one("res.company", related="tank_id.company_id", readonly=True)
    receipt_date = fields.Datetime(required=True, default=fields.Datetime.now)
    quantity = fields.Float(required=True, digits="Product Unit")
    purchase_unit_cost = fields.Float(required=True, digits="Product Price")
    external_reference = fields.Char()
    notes = fields.Text()

    def action_update_tank(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required for Update Tank."))
        receipt = self.env["fleetone.fuel.tank.receipt"].create({
            "company_id": self.company_id.id, "tank_id": self.tank_id.id, "vendor_id": self.vendor_id.id,
            "receipt_date": self.receipt_date, "quantity": self.quantity, "purchase_unit_cost": self.purchase_unit_cost,
            "external_reference": self.external_reference, "notes": self.notes,
        })
        result = receipt.action_post()
        if isinstance(result, dict) and result.get("res_model") != "fleetone.fuel.tank.receipt":
            return result
        return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.tank.receipt", "res_id": receipt.id, "view_mode": "form", "target": "current"}
