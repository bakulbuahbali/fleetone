# -*- coding: utf-8 -*-
"""FleetWise-style bounded unit selector for a Recall Campaign."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_recall_user


class FleetOneRecallSelectUnitsWizard(models.TransientModel):
    _name = "fleetone.recall.select.units.wizard"
    _description = "Select Units for Recall Campaign"

    campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    company_id = fields.Many2one(related="campaign_id.company_id", readonly=True)
    manufacturer_id = fields.Many2one(related="campaign_id.manufacturer_id", readonly=True)
    model_id = fields.Many2one(related="campaign_id.model_id", readonly=True)

    class_id = fields.Many2one(
        "fleetone.class.code",
        string="Class",
        domain="[('active', '=', True)]",
    )
    department_id = fields.Many2one(
        "fleetone.department",
        domain="[('active', '=', True)]",
    )
    location_id = fields.Many2one(
        "fleetone.location",
        domain="[('active', '=', True)]",
    )
    planned_date = fields.Date(string="Planned Date")

    eligible_vehicle_ids = fields.Many2many(
        "fleet.vehicle",
        "fo_recall_eligible_vehicle_rel",
        "wizard_id",
        "vehicle_id",
        compute="_compute_eligible_vehicles",
        string="Eligible Units",
    )
    vehicle_ids = fields.Many2many(
        "fleet.vehicle",
        "fo_recall_select_vehicle_rel",
        "wizard_id",
        "vehicle_id",
        string="Selected Units",
        domain="[('id', 'in', eligible_vehicle_ids)]",
        help="Select one or many managed FleetOne Units matching the campaign manufacturer and model.",
    )
    eligible_count = fields.Integer(compute="_compute_eligible_vehicles")

    @api.depends(
        "campaign_id",
        "class_id",
        "department_id",
        "location_id",
        "campaign_id.unit_line_ids.vehicle_id",
    )
    def _compute_eligible_vehicles(self):
        Vehicle = self.env["fleet.vehicle"]
        for wizard in self:
            if not wizard.campaign_id:
                wizard.eligible_vehicle_ids = False
                wizard.eligible_count = 0
                continue
            domain = [
                ("company_id", "=", wizard.company_id.id),
                ("fleetone_unit_id", "!=", False),
                ("model_id", "=", wizard.model_id.id),
            ]
            if wizard.class_id:
                domain.append(("fleetone_class_id", "=", wizard.class_id.id))
            if wizard.department_id:
                domain.append(("fleetone_department_id", "=", wizard.department_id.id))
            if wizard.location_id:
                domain.append(("fleetone_location_id", "=", wizard.location_id.id))
            existing_ids = wizard.campaign_id.unit_line_ids.mapped("vehicle_id").ids
            if existing_ids:
                domain.append(("id", "not in", existing_ids))
            vehicles = Vehicle.search(domain, order="fleetone_unit_id, name, id", limit=1000)
            wizard.eligible_vehicle_ids = vehicles
            wizard.eligible_count = len(vehicles)

    @api.onchange("class_id", "department_id", "location_id")
    def _onchange_filters(self):
        self.vehicle_ids = False

    def action_select_all_eligible(self):
        self.ensure_one()
        require_recall_user(self.env)
        self.vehicle_ids = self.eligible_vehicle_ids
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def action_add_units(self):
        self.ensure_one()
        require_recall_user(self.env)
        campaign = self.campaign_id
        if campaign.state != "draft":
            raise UserError(_("Units may only be added while the Recall Campaign is Draft."))
        if not self.vehicle_ids:
            raise UserError(_("Select at least one eligible Unit."))

        # Re-check server-side. The client domain is usability only, never security.
        illegal = self.vehicle_ids - self.eligible_vehicle_ids
        if illegal:
            raise UserError(_("One or more selected Units no longer match the campaign filters or scope."))

        Line = self.env["fleetone.recall.unit.line"]
        for vehicle in self.vehicle_ids:
            Line.create(
                {
                    "campaign_id": campaign.id,
                    "vehicle_id": vehicle.id,
                    "planned_date": self.planned_date or campaign.target_date,
                }
            )
        return {"type": "ir.actions.act_window_close"}

