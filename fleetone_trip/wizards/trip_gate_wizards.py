



from odoo import fields, models
from ..models.common import require_trip_user


class FleetOneTripGateStartWizard(models.TransientModel):
    _inherit = 'fleetone.trip.start.wizard'
    gate_control_enabled = fields.Boolean(related='trip_id.gate_control_enabled')
    capture_hours = fields.Boolean(string='Capture Hour Meter')

    def action_confirm(self):
        self.ensure_one(); require_trip_user(self.env)
        if not self.trip_id.gate_control_enabled:
            return super().action_confirm()
        self.trip_id._start_trip(start_datetime=self.start_datetime, odometer=self.start_odometer,
            hour_meter=self.start_hour_meter, inspection=self.inspection_id,
            note=self.note, capture_hours=self.capture_hours)
        return {'type': 'ir.actions.act_window', 'res_model': 'fleetone.trip',
                'res_id': self.trip_id.id, 'view_mode': 'form', 'target': 'current', 'name': 'Trip'}


class FleetOneTripGateEndWizard(models.TransientModel):
    _inherit = 'fleetone.trip.end.wizard'
    gate_checkin_only = fields.Boolean(default=False)
    capture_hours = fields.Boolean(string='Capture Hour Meter')
    checkin_location_id = fields.Many2one('fleetone.location', string='Check-in Location')

    def action_confirm(self):
        self.ensure_one(); require_trip_user(self.env)
        if not self.trip_id.gate_control_enabled:
            return super().action_confirm()
        # The persistent Trip flag determines behaviour, never a spoofable checkbox.
        self.trip_id._check_in(end_datetime=self.end_datetime, end_odometer=self.end_odometer,
            end_hour_meter=self.end_hour_meter, capture_hours=self.capture_hours,
            location=self.checkin_location_id, notes=self.completion_notes)
        return {'type': 'ir.actions.act_window', 'res_model': 'fleetone.trip',
                'res_id': self.trip_id.id, 'view_mode': 'form', 'target': 'current', 'name': 'Trip'}


class FleetOneTripGatePlanWizard(models.TransientModel):
    _inherit = 'fleetone.trip.plan.wizard'

    def action_create_trip(self):
        wizard = self.with_context(default_gate_control_enabled=True)
        return super(FleetOneTripGatePlanWizard, wizard).action_create_trip()


class FleetOneTripGateLocationWizard(models.TransientModel):
    _name = 'fleetone.trip.gate.location.wizard'
    _description = 'Authorize Trip Check-in Location Change'
    trip_id = fields.Many2one('fleetone.trip', required=True, readonly=True)
    company_id = fields.Many2one(related='trip_id.company_id')
    location_id = fields.Many2one('fleetone.location', required=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        self.trip_id._authorize_gate_location(self.location_id, self.reason)
        return {'type': 'ir.actions.act_window', 'res_model': 'fleetone.trip',
                'res_id': self.trip_id.id, 'view_mode': 'form', 'target': 'current', 'name': 'Trip'}




