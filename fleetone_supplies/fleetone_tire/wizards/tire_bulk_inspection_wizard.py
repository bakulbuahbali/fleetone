
# -*- coding: utf-8 -*-
"""Operational bulk Tire inspection for all Tires mounted on one Unit."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from odoo.addons.fleetone_tire.models.common import require_tire_user


class FleetOneTireBulkInspectionWizard(models.TransientModel):
    _name = "fleetone.tire.bulk.inspection.wizard"
    _description = "FleetOne Bulk Tire Inspection Wizard"

    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, readonly=True
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", required=True,
        domain="[('company_id','=',company_id),('fleetone_unit_id','!=',False)]",
    )
    inspection_date = fields.Date(required=True, default=fields.Date.context_today)
    inspector_user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user)
    line_ids = fields.One2many("fleetone.tire.bulk.inspection.wizard.line", "wizard_id", string="Mounted Tires")
    note = fields.Text(string="Common Note")

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        self.line_ids = [(5, 0, 0)]

    def action_load_mounted_tires(self):
        self.ensure_one()
        require_tire_user(self.env)
        if not self.vehicle_id:
            raise UserError(_("Select a Unit before loading mounted Tires."))
        tires = self.env["fleetone.tire"].search([
            ("company_id", "=", self.company_id.id),
            ("vehicle_id", "=", self.vehicle_id.id),
            ("state", "=", "mounted"),
        ], order="location_id, tire_id")
        if not tires:
            raise UserError(_("The selected Unit has no mounted FleetOne Tires."))
        self.line_ids = [(5, 0, 0)] + [
            (0, 0, {
                "tire_id": tire.id,
                "location_id": tire.location_id.id,
                "tread_depth": tire.current_tread_depth,
                "condition": "good" if tire.condition_state in ("unknown", "good") else "watch",
                "recommendation": "continue" if tire.condition_state in ("unknown", "good") else "repair",
                "selected": True,
            })
            for tire in tires
        ]
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def action_post_inspections(self):
        self.ensure_one()
        require_tire_user(self.env)
        lines = self.line_ids.filtered("selected")
        if not lines:
            raise UserError(_("Select at least one mounted Tire to inspect."))
        inspections = self.env["fleetone.tire.inspection"]
        for line in lines:
            if line.tread_depth < 0:
                raise ValidationError(_("Tread depth cannot be negative for Tire %s.") % line.tire_id.tire_id)
            inspection = inspections.create({
                "company_id": self.company_id.id,
                "tire_id": line.tire_id.id,
                "inspection_date": self.inspection_date,
                "tread_depth": line.tread_depth,
                "pressure": line.pressure,
                "condition": line.condition,
                "recommendation": line.recommendation,
                "inspector_user_id": self.inspector_user_id.id,
                "note": line.note or self.note,
            })
            inspection.action_post()
            inspections |= inspection
        return {
            "type": "ir.actions.act_window",
            "name": _("Posted Tire Inspections"),
            "res_model": "fleetone.tire.inspection",
            "view_mode": "list,form,pivot,graph",
            "domain": [("id", "in", inspections.ids)],
        }


class FleetOneTireBulkInspectionWizardLine(models.TransientModel):
    _name = "fleetone.tire.bulk.inspection.wizard.line"
    _description = "FleetOne Bulk Tire Inspection Wizard Line"
    _order = "location_id, id"

    wizard_id = fields.Many2one(
        "fleetone.tire.bulk.inspection.wizard", required=True, ondelete="cascade"
    )
    selected = fields.Boolean(default=True)
    tire_id = fields.Many2one("fleetone.tire", required=True, readonly=True)
    location_id = fields.Many2one("fleetone.tire.location", readonly=True)
    tread_depth = fields.Float(required=True, digits=(16, 3))
    pressure = fields.Float(digits=(16, 2))
    condition = fields.Selection(
        [("good", "Good"), ("watch", "Watch"), ("repair", "Repair"), ("replace", "Replace")],
        default="good", required=True,
    )
    recommendation = fields.Selection(
        [("continue", "Continue Service"), ("rotate", "Rotate"), ("repair", "Repair"),
         ("retread", "Retread"), ("replace", "Replace / Scrap")],
        default="continue", required=True,
    )
    note = fields.Char()

    def action_open_tire(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.tire",
            "res_id": self.tire_id.id,
            "view_mode": "form",
            "target": "current",
        }

