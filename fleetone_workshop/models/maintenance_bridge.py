# -*- coding: utf-8 -*-
"""Compatibility owner for the legacy FleetOne/Odoo Maintenance bridge.

The original Vehicle contract explicitly deferred these fields/methods to
Repair/Workshop. Workshop #23 now owns the bridge without making Odoo Maintenance
a second Repair Order authority.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"

    fleet_vehicle_id = fields.Many2one("fleet.vehicle", string="FleetOne Unit", ondelete="restrict", index=True, check_company=True)
    fleet_vehicle_license_plate = fields.Char(related="fleet_vehicle_id.license_plate", store=True, readonly=True)
    fleet_vehicle_model_name = fields.Char(related="fleet_vehicle_id.model_id.name", store=True, readonly=True)
    fleet_vehicle_vin_sn = fields.Char(related="fleet_vehicle_id.vin_sn", store=True, readonly=True)
    fleetone_vehicle_master_id = fields.Many2one(related="fleet_vehicle_id", string="FleetOne Vehicle Master", store=True, readonly=False)
    is_fleetone_vehicle_equipment = fields.Boolean(compute="_compute_is_fleetone_vehicle_equipment", store=True)

    @api.depends("fleet_vehicle_id")
    def _compute_is_fleetone_vehicle_equipment(self):
        for rec in self:
            rec.is_fleetone_vehicle_equipment = bool(rec.fleet_vehicle_id)

    @api.constrains("fleet_vehicle_id")
    def _constrains_one_equipment_per_vehicle(self):
        for rec in self.filtered("fleet_vehicle_id"):
            duplicate = self.search_count([("id", "!=", rec.id), ("fleet_vehicle_id", "=", rec.fleet_vehicle_id.id)])
            if duplicate:
                raise ValidationError(_("A FleetOne Unit can be linked to only one Maintenance Equipment record."))

    @api.constrains("fleet_vehicle_id", "company_id")
    def _constrains_vehicle_company(self):
        for rec in self.filtered("fleet_vehicle_id"):
            if rec.company_id and rec.fleet_vehicle_id.company_id != rec.company_id:
                raise ValidationError(_("Maintenance Equipment and FleetOne Unit must belong to the same company."))

    def _fleetone_sync_from_vehicle(self):
        """Synchronize only safe descriptive identity; Unit remains the authority."""
        for rec in self.filtered("fleet_vehicle_id"):
            vals = {}
            if not rec.name:
                vals["name"] = rec.fleet_vehicle_id.display_name
            if "company_id" in rec._fields and rec.company_id != rec.fleet_vehicle_id.company_id:
                vals["company_id"] = rec.fleet_vehicle_id.company_id.id
            if vals:
                super(MaintenanceEquipment, rec).write(vals)
        return True

    @api.onchange("fleet_vehicle_id")
    def _onchange_fleet_vehicle_id(self):
        for rec in self:
            if rec.fleet_vehicle_id:
                rec.name = rec.name or rec.fleet_vehicle_id.display_name
                if "company_id" in rec._fields:
                    rec.company_id = rec.fleet_vehicle_id.company_id

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._fleetone_sync_from_vehicle()
        records._constrains_one_equipment_per_vehicle()
        records._constrains_vehicle_company()
        return records

    def write(self, vals):
        result = super().write(vals)
        if "fleet_vehicle_id" in vals:
            self._fleetone_sync_from_vehicle()
        self._constrains_one_equipment_per_vehicle()
        self._constrains_vehicle_company()
        return result


class MaintenanceRequest(models.Model):
    _inherit = "maintenance.request"

    fleet_vehicle_id = fields.Many2one("fleet.vehicle", string="FleetOne Unit", ondelete="restrict", index=True, check_company=True)
    fleetone_origin = fields.Char(string="FleetOne Origin", index=True)
    fleetone_reference = fields.Char(string="FleetOne Reference", index=True)
    fleetone_vehicle_master_id = fields.Many2one(related="fleet_vehicle_id", string="FleetOne Vehicle Master", store=True, readonly=False)
    fleetone_repair_order_id = fields.Many2one("fleetone.repair.order", string="Repair Order", readonly=True, ondelete="restrict", index=True)
    fleetone_workshop_order_id = fields.Many2one("fleetone.workshop.order", string="Workshop Order", readonly=True, ondelete="restrict", index=True)

    def _fleetone_get_or_create_vehicle_equipment(self):
        self.ensure_one()
        if not self.fleet_vehicle_id:
            return self.env["maintenance.equipment"]
        equipment = self.env["maintenance.equipment"].search([("fleet_vehicle_id", "=", self.fleet_vehicle_id.id)], limit=1)
        if not equipment:
            equipment = self.env["maintenance.equipment"].create({
                "name": self.fleet_vehicle_id.display_name,
                "fleet_vehicle_id": self.fleet_vehicle_id.id,
                "company_id": self.fleet_vehicle_id.company_id.id,
            })
        return equipment

    def _fleetone_sync_request_links(self):
        for rec in self:
            vals = {}
            source_order = rec.fleetone_workshop_order_id
            if source_order:
                vals.setdefault("fleet_vehicle_id", source_order.vehicle_id.id)
                vals.setdefault("fleetone_origin", "fleetone_workshop")
                vals.setdefault("fleetone_reference", source_order.name)
            elif rec.fleetone_repair_order_id:
                vals.setdefault("fleet_vehicle_id", rec.fleetone_repair_order_id.vehicle_id.id)
                vals.setdefault("fleetone_origin", "fleetone_repair")
                vals.setdefault("fleetone_reference", rec.fleetone_repair_order_id.name)
            if vals:
                super(MaintenanceRequest, rec).write(vals)
            if rec.fleet_vehicle_id:
                equipment = rec._fleetone_get_or_create_vehicle_equipment()
                if equipment and rec.equipment_id != equipment:
                    super(MaintenanceRequest, rec).write({"equipment_id": equipment.id})
        return True

    @api.onchange("fleet_vehicle_id")
    def _onchange_fleet_vehicle_id(self):
        for rec in self:
            if rec.fleet_vehicle_id:
                equipment = self.env["maintenance.equipment"].search([("fleet_vehicle_id", "=", rec.fleet_vehicle_id.id)], limit=1)
                if equipment:
                    rec.equipment_id = equipment

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._fleetone_sync_request_links()
        return records

    def write(self, vals):
        result = super().write(vals)
        if {"fleet_vehicle_id", "fleetone_repair_order_id", "fleetone_workshop_order_id"}.intersection(vals):
            self._fleetone_sync_request_links()
        return result

