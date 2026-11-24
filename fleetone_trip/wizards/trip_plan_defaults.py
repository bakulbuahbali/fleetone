


from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from ..models.trip_resource_defaults import UNIT_DOMAIN, default_driver


class FleetOneTripPlanDefaults(models.TransientModel):
    _inherit = 'fleetone.trip.plan.wizard'
    vehicle_id = fields.Many2one(domain=UNIT_DOMAIN)

    @api.onchange('vehicle_id')
    def _onchange_vehicle_driver(self):
        for wizard in self:
            if wizard.assignment_line_id:
                if wizard.assignment_line_id.vehicle_id == wizard.vehicle_id:
                    wizard.driver_id = wizard.assignment_line_id.driver_id
                continue
            wizard.driver_id = default_driver(wizard.vehicle_id, wizard.company_id)

    @api.onchange('assignment_line_id')
    def _onchange_plan_assignment_line(self):
        for wizard in self:
            if wizard.assignment_line_id:
                wizard.assignment_id = wizard.assignment_line_id.assignment_id
                wizard.vehicle_id = wizard.assignment_line_id.vehicle_id
                wizard.driver_id = wizard.assignment_line_id.driver_id

    def action_create_trip(self):
        for wizard in self:
            if wizard.assignment_line_id and (
                    wizard.assignment_line_id.vehicle_id != wizard.vehicle_id or
                    wizard.assignment_line_id.driver_id != wizard.driver_id):
                raise ValidationError(_('Unit/Driver must match the Assignment Line. Choose an authorized replacement Assignment before creating this Trip.'))
        return super().action_create_trip()



