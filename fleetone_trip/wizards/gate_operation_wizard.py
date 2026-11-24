


"""One gate event per input; never creates a second Trip or bypasses owner validation."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from ..models.common import gate_operation_context, require_gate_officer


class FleetOneGateOperationWizard(models.TransientModel):
    _name = 'fleetone.trip.gate.operation.wizard'
    _description = 'FleetOne Gate Operation'

    operation = fields.Selection([('out', 'Gate Check Out'), ('in', 'Gate Check In')], required=True, default='out', readonly=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    vehicle_id = fields.Many2one('fleet.vehicle', string='Unit', required=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]")
    trip_id = fields.Many2one('fleetone.trip', string='Trip Terbuka', required=True,
        domain="[('vehicle_id', '=', vehicle_id), ('company_id', '=', company_id), ('gate_control_enabled', '=', True), ('operational_phase', 'in', ['assigned'] if operation == 'out' else ['checked_out', 'in_transit'])]")
    trip_phase = fields.Selection(related='trip_id.operational_phase', readonly=True)
    driver_id = fields.Many2one(related='trip_id.driver_id', readonly=True)
    destination_location_id = fields.Many2one(related='trip_id.destination_location_id', readonly=True)
    departure_datetime = fields.Datetime(related='trip_id.actual_start', readonly=True)
    departure_odometer = fields.Float(related='trip_id.start_odometer', readonly=True)
    event_datetime = fields.Datetime(string='Waktu Kejadian', required=True, default=fields.Datetime.now)
    odometer = fields.Float(string='Lifetime Odometer (Unit UoM)', required=True, digits=(16, 3))
    capture_hours = fields.Boolean(string='Catat Hour Meter')
    hour_meter = fields.Float(string='Hour Meter', digits=(16, 3))
    location_id = fields.Many2one('fleetone.location', string='Lokasi Check-in',
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    inspection_id = fields.Many2one('fleetone.trip.inspection', string='Pre-Trip Inspection',
        domain="[('trip_id', '=', trip_id), ('inspection_type', '=', 'pretrip'), ('state', '=', 'posted')]")
    note = fields.Text(string='Catatan Petugas')
    candidate_note = fields.Char(string='Informasi Pencarian', readonly=True)

    def _candidate_domain(self):
        self.ensure_one()
        phases = ['assigned'] if self.operation == 'out' else ['checked_out', 'in_transit']
        return [('vehicle_id', '=', self.vehicle_id.id), ('company_id', '=', self.company_id.id),
                ('gate_control_enabled', '=', True), ('operational_phase', 'in', phases)]

    @api.onchange('vehicle_id', 'company_id', 'operation')
    def _onchange_find_open_trip(self):
        for wizard in self:
            wizard.trip_id = False
            wizard.candidate_note = False
            if not wizard.vehicle_id:
                continue
            candidates = self.env['fleetone.trip'].search(wizard._candidate_domain(), limit=2)
            if len(candidates) == 1:
                wizard.trip_id = candidates
                wizard._onchange_gate_trip()
            elif candidates:
                wizard.candidate_note = _('Lebih dari satu Trip cocok. Pilih Trip yang benar; sistem tidak memilih yang terakhir secara sembarang.')
            else:
                wizard.candidate_note = _('Tidak ada Trip yang cocok. Periksa company, assignment dan tahap perjalanan; jangan membuat Trip masuk baru.')

    @api.onchange('trip_id')
    def _onchange_gate_trip(self):
        for wizard in self:
            wizard.location_id = False
            wizard.inspection_id = False
            wizard.capture_hours = False
            if not wizard.trip_id:
                continue
            if wizard.operation == 'in':
                wizard.capture_hours = wizard.trip_id.checkout_checkpoint_id.capture_hours
                wizard.location_id = wizard.trip_id._gate_location()
            else:
                wizard.inspection_id = wizard.trip_id._latest_posted_inspection('pretrip')

    def _checked_trip(self):
        self.ensure_one()
        require_gate_officer(self.env)
        if self.company_id not in self.env.companies:
            raise AccessError(_('Company is not in your allowed companies.'))
        trip = self.trip_id.exists()
        if not trip:
            raise UserError(_('Pilih Trip terbuka yang sesuai dengan kendaraan.'))
        trip.check_access('write')
        self.vehicle_id.check_access('read')
        if trip.vehicle_id != self.vehicle_id or trip.company_id != self.company_id or not trip.gate_control_enabled:
            raise ValidationError(_('Trip, Unit, company and Gate Control must match.'))
        return trip

    def action_mark_in_transit(self):
        trip = self._checked_trip()
        if trip.operational_phase != 'checked_out':
            raise UserError(_('Only a Checked Out Trip may be marked In Transit.'))
        trip.with_context(**gate_operation_context()).action_mark_in_transit()
        if self.operation == 'out':
            return {'type': 'ir.actions.act_window_close'}
        self.event_datetime = fields.Datetime.now()
        return {'type': 'ir.actions.act_window', 'res_model': self._name, 'res_id': self.id,
                'view_mode': 'form', 'target': 'new'}

    def action_confirm(self):
        trip = self._checked_trip()
        with self.env.cr.savepoint():
            owner = trip.with_context(**gate_operation_context())
            if self.operation == 'out':
                if trip.operational_phase != 'assigned' and not trip.checkout_checkpoint_id:
                    raise UserError(_('Assign/Plan the Trip before Gate Check Out.'))
                owner._start_trip(start_datetime=self.event_datetime, odometer=self.odometer,
                    hour_meter=self.hour_meter, capture_hours=self.capture_hours,
                    inspection=self.inspection_id, note=self.note)
            else:
                if trip.operational_phase == 'checked_out':
                    raise UserError(_('Trip masih Checked Out. Tandai In Transit melalui proses keberangkatan sebelum Check In.'))
                if not self.location_id:
                    raise ValidationError(_('Check-in Location is required.'))
                owner._check_in(end_datetime=self.event_datetime, end_odometer=self.odometer,
                    end_hour_meter=self.hour_meter, capture_hours=self.capture_hours,
                    location=self.location_id, notes=self.note)
        if self.operation == 'out':
            return {'type': 'ir.actions.act_window', 'res_model': self._name, 'res_id': self.id,
                    'view_mode': 'form', 'target': 'new'}
        return {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {
            'title': _('Gate tersimpan'), 'message': trip.display_name,
            'type': 'success', 'sticky': False, 'next': {'type': 'ir.actions.act_window_close'}}}



