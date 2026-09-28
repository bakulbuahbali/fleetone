# -*- coding: utf-8 -*-
"""Meter evidence classification in the completed FleetOne Documents owner."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneDocument(models.Model):
    _inherit = "fleetone.document"

    document_scope = fields.Selection(
        selection_add=[("meter", "Meter / Reading")],
        ondelete={"meter": "set default"},
    )
    meter_id = fields.Many2one(
        "fleetone.vehicle.meter", string="Meter", ondelete="set null", index=True,
    )
    meter_reading_id = fields.Many2one(
        "fleetone.vehicle.meter.line", string="Meter Reading", ondelete="set null", index=True,
    )
    meter_replacement_id = fields.Many2one(
        "fleetone.meter.replacement", string="Meter Replacement", ondelete="set null", index=True,
    )

    @api.onchange("meter_id", "meter_reading_id", "meter_replacement_id")
    def _onchange_meter_target(self):
        for document in self:
            target_vehicle = False
            if document.meter_reading_id:
                document.meter_id = document.meter_reading_id.meter_id
                target_vehicle = document.meter_reading_id.vehicle_id
            elif document.meter_replacement_id:
                document.meter_id = document.meter_replacement_id.new_meter_id
                target_vehicle = document.meter_replacement_id.vehicle_id
            elif document.meter_id:
                target_vehicle = document.meter_id.vehicle_id
            if target_vehicle:
                document.vehicle_id = target_vehicle
                document.company_id = target_vehicle.company_id
                document.document_scope = "meter"

    @api.constrains("meter_id", "meter_reading_id", "meter_replacement_id", "vehicle_id", "company_id")
    def _check_meter_target_consistency(self):
        for document in self:
            meter = document.meter_id
            if document.meter_reading_id and meter and document.meter_reading_id.meter_id != meter:
                raise ValidationError(_("Meter Reading and Meter must refer to the same Meter Master."))
            replacement = document.meter_replacement_id
            if replacement and document.vehicle_id and replacement.vehicle_id != document.vehicle_id:
                raise ValidationError(_("Meter Replacement and Document Unit must match."))
            target_vehicle = (
                document.meter_reading_id.vehicle_id if document.meter_reading_id
                else replacement.vehicle_id if replacement
                else meter.vehicle_id if meter
                else False
            )
            if target_vehicle and document.vehicle_id and target_vehicle != document.vehicle_id:
                raise ValidationError(_("Meter evidence and Document Unit must match."))
            if target_vehicle and document.company_id != target_vehicle.company_id:
                raise ValidationError(_("Meter evidence and Document company must match."))

