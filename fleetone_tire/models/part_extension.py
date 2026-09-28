
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError


class FleetOnePart(models.Model):
    _inherit = "fleetone.part"

    fleetone_is_tire_part = fields.Boolean(
        string="Tire Part", default=False, tracking=True,
        help="Marks this Inventory Part as a procurement classification for serialized FleetOne Tires.",
    )
    fleetone_default_tire_definition_id = fields.Many2one(
        "fleetone.tire.definition", string="Default Tire Definition", ondelete="restrict", check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
    )
    fleetone_default_tire_manufacturer_id = fields.Many2one(
        "fleetone.tire.manufacturer", string="Default Tire Manufacturer", ondelete="restrict", check_company=True,
        domain="[('company_id','=',company_id),('active','=',True)]",
    )
    fleetone_tire_count = fields.Integer(compute="_compute_fleetone_tire_count")

    @api.model_create_multi
    def create(self, vals_list):
        tire_fields = {"fleetone_is_tire_part", "fleetone_default_tire_definition_id", "fleetone_default_tire_manufacturer_id"}
        if any(tire_fields.intersection(vals) for vals in vals_list):
            if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
                raise AccessError(_("FleetOne Tire Manager access is required to configure Tire Part metadata."))
        return super().create(vals_list)

    def write(self, vals):
        tire_fields = {"fleetone_is_tire_part", "fleetone_default_tire_definition_id", "fleetone_default_tire_manufacturer_id"}
        if tire_fields.intersection(vals) and not self.env.user.has_group("fleetone_tire.group_fleetone_tire_manager"):
            raise AccessError(_("FleetOne Tire Manager access is required to configure Tire Part metadata."))
        return super().write(vals)

    def _compute_fleetone_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for part in self:
            part.fleetone_tire_count = Tire.search_count([("part_id", "=", part.id)])

    def action_view_fleetone_tires(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Tires"), "res_model": "fleetone.tire",
            "view_mode": "list,form,kanban", "domain": [("part_id", "=", self.id)],
        }

