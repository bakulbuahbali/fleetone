
# -*- coding: utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_contract_manager


class FleetOneContractMassAssignWizard(models.TransientModel):
    _name = "fleetone.contract.mass.assign.wizard"
    _description = "Mass Assign Units to FleetOne Contract"

    contract_id = fields.Many2one("fleetone.contract", required=True, readonly=True)
    vehicle_ids = fields.Many2many(
        "fleet.vehicle",
        "f1_contract_mass_assign_vehicle_rel",
        "wizard_id",
        "vehicle_id",
        string="Units",
        required=True,
        domain="[('company_id', '=', company_id)]",
    )
    company_id = fields.Many2one("res.company", related="contract_id.company_id", readonly=True)
    date_start = fields.Date(required=True)
    date_end = fields.Date()
    allocation_role = fields.Selection(
        [("covered", "Covered"), ("rented", "Rented"), ("leased", "Leased"), ("service", "Service Coverage"), ("postal", "Postal/Mail Contract"), ("other", "Other")],
        default="covered",
        required=True,
    )
    make_primary = fields.Boolean(default=False)
    note = fields.Text()

    def action_confirm(self):
        self.ensure_one()
        require_contract_manager(self.env)
        if self.date_end and self.date_end < self.date_start:
            raise ValidationError(_("Coverage End Date cannot precede Start Date."))
        Coverage = self.env["fleetone.contract.vehicle"]
        created = Coverage.browse()
        for vehicle in self.vehicle_ids:
            existing = Coverage.search([
                ("contract_id", "=", self.contract_id.id),
                ("vehicle_id", "=", vehicle.id),
                ("date_start", "=", self.date_start),
            ], limit=1)
            if existing:
                continue
            created |= Coverage.create({
                "contract_id": self.contract_id.id,
                "vehicle_id": vehicle.id,
                "date_start": self.date_start,
                "date_end": self.date_end,
                "allocation_role": self.allocation_role,
                "is_primary": False,
                "note": self.note,
            })
        if self.make_primary:
            for row in created:
                row.action_make_primary()
        return {"type": "ir.actions.act_window", "name": _("Unit Coverage"), "res_model": "fleetone.contract.vehicle", "view_mode": "list,form,calendar", "domain": [("contract_id", "=", self.contract_id.id)]}

