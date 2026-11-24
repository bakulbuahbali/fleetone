# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from odoo.addons.fleetone_tire.models.common import require_tire_user


class FleetOneTireMoveWizard(models.TransientModel):
    _name = "fleetone.tire.move.wizard"
    _description = "FleetOne Tire Move / Mount Wizard"

    tire_id = fields.Many2one("fleetone.tire", required=True, readonly=True)
    company_id = fields.Many2one(related="tire_id.company_id", readonly=True)
    operation = fields.Selection(
        [("mount", "Mount"), ("dismount", "Dismount to Spare / Inventory"), ("rotate", "Rotate / Swap Position"), ("transfer", "Transfer to Another Unit"), ("relocate", "Relocate Unmounted")],
        required=True, default="mount",
    )
    current_vehicle_id = fields.Many2one(related="tire_id.vehicle_id", readonly=True)
    current_location_id = fields.Many2one(related="tire_id.location_id", readonly=True)
    target_vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Target Unit", domain="[('company_id','=',company_id),('fleetone_unit_id','!=',False)]"
    )
    target_location_id = fields.Many2one(
        "fleetone.tire.location", string="Target Tire Location", required=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
    )
    swap_tire_id = fields.Many2one(
        "fleetone.tire", string="Swap With Tire", domain="[('company_id','=',company_id),('state','=','mounted')]",
        help="For Rotation, select the Tire currently occupying the target position to exchange both positions atomically.",
    )
    event_date = fields.Datetime(required=True, default=fields.Datetime.now)
    note = fields.Text()

    @api.onchange("operation", "tire_id")
    def _onchange_operation(self):
        for wizard in self:
            if wizard.operation == "rotate" and wizard.tire_id.vehicle_id:
                wizard.target_vehicle_id = wizard.tire_id.vehicle_id
            elif wizard.operation in ("dismount", "relocate"):
                wizard.target_vehicle_id = False
                wizard.swap_tire_id = False

    @api.onchange("target_vehicle_id", "target_location_id")
    def _onchange_target(self):
        for wizard in self:
            if wizard.operation != "rotate" or not wizard.target_vehicle_id or not wizard.target_location_id:
                continue
            occupant = self.env["fleetone.tire"].search([
                ("id", "!=", wizard.tire_id.id), ("state", "=", "mounted"),
                ("vehicle_id", "=", wizard.target_vehicle_id.id), ("location_id", "=", wizard.target_location_id.id),
            ], limit=1)
            wizard.swap_tire_id = occupant

    def action_confirm(self):
        self.ensure_one()
        require_tire_user(self.env)
        tire = self.tire_id
        location = self.target_location_id
        self.env.cr.execute('SELECT id FROM fleetone_tire WHERE id IN %s ORDER BY id FOR UPDATE',
                            [tuple(sorted((tire | self.swap_tire_id).ids))])
        tire.invalidate_recordset()
        if not location.active:
            raise ValidationError(_("Target Tire Location must be active."))
        if self.operation == "relocate":
            if tire.state != "inventory" or location.is_mounted:
                raise UserError(_("Relocate requires an unmounted Tire and a non-mounted target Location."))
            if location == tire.location_id:
                raise UserError(_("Select a different target Location."))
            if not (self.note or '').strip():
                raise UserError(_("Enter the dispatch/return reference in Note."))
            tire._apply_placement(False, location, "relocate", self.event_date, self.note)
            return {"type": "ir.actions.act_window_close"}
        if tire.state == "scrapped":
            raise UserError(_("Scrapped Tires cannot be moved."))
        if location.company_id != tire.company_id:
            raise ValidationError(_("Target Tire Location must belong to the Tire company."))

        if self.operation == "dismount":
            if tire.state != "mounted":
                raise UserError(_("Only a mounted Tire can be dismounted."))
            if location.is_mounted:
                raise UserError(_("Dismount requires a Spare / Inventory Tire Location marked Not Mounted."))
            tire._apply_placement(False, location, "dismount", self.event_date, self.note)
            return {"type": "ir.actions.act_window_close"}

        if not location.is_mounted:
            raise UserError(_("Mount / Rotate / Transfer requires a mounted Tire Location."))
        if not self.target_vehicle_id:
            raise UserError(_("A Target Unit is required for a mounted Tire Location."))
        if self.target_vehicle_id.company_id != tire.company_id:
            raise ValidationError(_("Target Unit must belong to the Tire company."))

        occupant = self.env["fleetone.tire"].search([
            ("id", "!=", tire.id), ("state", "=", "mounted"),
            ("vehicle_id", "=", self.target_vehicle_id.id), ("location_id", "=", location.id),
        ], limit=1)

        if self.operation == "mount":
            if tire.state == "mounted":
                raise UserError(_("Use Rotate or Transfer for a Tire that is already mounted."))
            if occupant:
                raise UserError(_("Target Unit / Tire Location is already occupied."))
            tire._apply_placement(self.target_vehicle_id, location, "mount", self.event_date, self.note)
        elif self.operation == "transfer":
            if tire.state != "mounted":
                raise UserError(_("Transfer is for a Tire currently mounted on another Unit. Use Mount for inventory Tires."))
            if self.target_vehicle_id == tire.vehicle_id:
                raise UserError(_("Use Rotate to change Tire position on the same Unit."))
            if occupant:
                raise UserError(_("Target Unit / Tire Location is already occupied."))
            tire._apply_placement(self.target_vehicle_id, location, "transfer", self.event_date, self.note)
        elif self.operation == "rotate":
            if tire.state != "mounted" or self.target_vehicle_id != tire.vehicle_id:
                raise UserError(_("Rotation must stay on the Tire's current Unit."))
            if location == tire.location_id:
                raise UserError(_("Select a different target Tire Location for rotation."))
            if occupant:
                if self.swap_tire_id != occupant:
                    raise UserError(_("The selected Swap Tire must be the Tire currently occupying the target position."))
                tire._apply_rotation_swap(occupant, self.event_date, self.note)
            else:
                tire._apply_placement(self.target_vehicle_id, location, "rotate", self.event_date, self.note)
        return {"type": "ir.actions.act_window_close"}

