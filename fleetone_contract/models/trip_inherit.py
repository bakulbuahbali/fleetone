# -*- coding: utf-8 -*-
"""Contract evidence on Trip execution without moving Trip ownership."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneTrip(models.Model):
    _inherit = "fleetone.trip"

    contract_id = fields.Many2one(
        "fleetone.contract",
        string="Contract",
        ondelete="restrict",
        tracking=True,
        index=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('active', 'on_hold'))]",
    )

    @api.constrains("contract_id", "vehicle_id", "company_id")
    def _check_contract_scope(self):
        for trip in self:
            if not trip.contract_id:
                continue
            if trip.contract_id.company_id != trip.company_id:
                raise ValidationError(_("Trip and Contract must belong to the same company."))
            trip.contract_id._validate_resource(vehicle=trip.vehicle_id, allow_hold=True)

    def action_open_contract(self):
        self.ensure_one()
        if not self.contract_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Contract"), "res_model": "fleetone.contract", "res_id": self.contract_id.id, "view_mode": "form", "target": "current"}


    def _start_trip(self, *, start_datetime, odometer, hour_meter, inspection=None, note=None, capture_hours=False):
        self.ensure_one()
        if self.contract_id:
            check_date = start_datetime.date() if start_datetime else None
            self.contract_id._validate_resource(vehicle=self.vehicle_id, check_date=check_date)
        return super()._start_trip(
            start_datetime=start_datetime,
            odometer=odometer,
            hour_meter=hour_meter,
            inspection=inspection,
            note=note,
            capture_hours=capture_hours,
        )
