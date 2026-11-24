



"""Gate stages over the stable Trip state contract; Meter remains owner."""
import math
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_trip_operation, require_trip_user, require_trip_manager
from .gate_policy import phase_for, physical_value


class FleetOneTripGate(models.Model):
    _inherit = 'fleetone.trip'

    # Old records/API callers remain on their established workflow. UI creates opt in.
    gate_control_enabled = fields.Boolean(string='Gate Checkout / Check-in', default=False, copy=True)
    trip_mode = fields.Selection([('round_trip', 'Round Trip / Return'), ('one_way', 'One Way')],
                                 default='round_trip', required=True)
    return_location_id = fields.Many2one('fleetone.location', string='Expected Check-in Location',
        ondelete='restrict', domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    operational_phase = fields.Selection([
        ('draft', 'Draft'), ('assigned', 'Assigned'), ('checked_out', 'Checked Out'),
        ('in_transit', 'In Transit'), ('checked_in', 'Checked In'),
        ('completed', 'Completed'), ('cancelled', 'Cancelled')],
        compute='_compute_operational_phase', store=True, index=True, string='Operational Stage')
    transit_started_at = fields.Datetime(readonly=True, copy=False)
    transit_started_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    checkout_checkpoint_id = fields.Many2one('fleetone.trip.checkpoint', readonly=True, copy=False, ondelete='restrict')
    checkin_checkpoint_id = fields.Many2one('fleetone.trip.checkpoint', readonly=True, copy=False, ondelete='restrict')
    checkpoint_ids = fields.One2many('fleetone.trip.checkpoint', 'trip_id', readonly=True, string='Gate Evidence')
    finalized_at = fields.Datetime(readonly=True, copy=False)
    checkout_location_id = fields.Many2one(related='checkout_checkpoint_id.location_id', readonly=True)
    checkin_location_id = fields.Many2one(related='checkin_checkpoint_id.location_id', readonly=True)

    @api.depends('state', 'gate_control_enabled', 'transit_started_at', 'checkin_checkpoint_id')
    def _compute_operational_phase(self):
        for trip in self:
            trip.operational_phase = phase_for(trip.state, trip.gate_control_enabled,
                                              bool(trip.transit_started_at), bool(trip.checkin_checkpoint_id))

    @api.model_create_multi
    def create(self, vals_list):
        protected = {'transit_started_at', 'transit_started_by_id', 'checkout_checkpoint_id',
                     'checkin_checkpoint_id', 'checkpoint_ids', 'finalized_at', 'operational_phase'}
        if any(protected.intersection(values) for values in vals_list):
            raise AccessError(_('Gate evidence must be created through checkout/check-in actions.'))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_trip_operation(self.env):
            protected = {'transit_started_at', 'transit_started_by_id', 'checkout_checkpoint_id',
                         'checkin_checkpoint_id', 'checkpoint_ids', 'finalized_at', 'operational_phase'}
            if protected.intersection(vals):
                raise AccessError(_('Gate evidence cannot be edited directly.'))
            if {'gate_control_enabled', 'trip_mode', 'return_location_id', 'origin_location_id',
                'destination_location_id'}.intersection(vals) and any(r.state not in ('draft', 'planned') for r in self):
                raise AccessError(_('Gate route settings are locked after checkout.'))
            if 'gate_control_enabled' in vals and any(r.state != 'draft' for r in self):
                raise AccessError(_('Select gate control while the Trip is Draft.'))
        return super().write(vals)

    def _gate_lock(self, resources=False):
        self.ensure_one(); self.check_access('write'); self._check_company_scope()
        self.env.cr.execute('SELECT pg_advisory_xact_lock(hashtext(%s), %s)', ('fleetone.trip.gate', self.id))
        if resources:
            for family, record_id in [('fleetone.trip.gate.unit', self.vehicle_id.id),
                                      ('fleetone.trip.gate.driver', self.driver_id.id)]:
                self.env.cr.execute('SELECT pg_advisory_xact_lock(hashtext(%s), %s)', (family, record_id))
        self.invalidate_recordset()

    def _gate_check_resource_conflict(self):
        conflict = self.sudo().search([('id', '!=', self.id), ('state', '=', 'en_route'),
            '|', ('vehicle_id', '=', self.vehicle_id.id), ('driver_id', '=', self.driver_id.id)], limit=1)
        if conflict:
            raise ValidationError(_('This Unit or Driver has another active Trip. Complete its review first.'))

    def _gate_location(self):
        self.ensure_one()
        target = self.return_location_id or (self.origin_location_id if self.trip_mode == 'round_trip' else self.destination_location_id)
        for loc in (self.origin_location_id, self.destination_location_id, target):
            if not loc:
                raise ValidationError(_('Gate Trips require Origin, Destination and an expected check-in location.'))
            loc.check_access('read')
            if loc.company_id and loc.company_id != self.company_id:
                raise ValidationError(_('Gate location must be shared or belong to the Trip company.'))
        return target

    def action_plan(self):
        with self.env.cr.savepoint():
            for trip in self.filtered('gate_control_enabled'):
                target = trip._gate_location()
                trip._internal_write({'return_location_id': target.id})
            return super().action_plan()

    def _gate_inspection(self, inspection_type, supplied=None):
        self.ensure_one()
        required = self.require_pretrip_inspection if inspection_type == 'pretrip' else self.require_posttrip_inspection
        latest = self._latest_posted_inspection(inspection_type)
        if supplied and (supplied.trip_id != self or supplied.vehicle_id != self.vehicle_id or supplied.company_id != self.company_id):
            raise ValidationError(_('Inspection must belong to this Trip, Unit and company.'))
        if required:
            if not latest or (supplied and supplied != latest):
                raise ValidationError(_('Use the latest posted inspection for this Trip.'))
            if inspection_type == 'pretrip' and not latest._di_is_departure_clear():
                raise ValidationError(_('The latest Pre-Trip Inspection failed.'))
        return latest if required else supplied

    def _gate_post_checkpoint(self, kind, timestamp, odometer, hour_meter, capture_hours, location, note):
        self.ensure_one()
        if not all(math.isfinite(v) and v >= 0 for v in (odometer, hour_meter)):
            raise ValidationError(_('Gate meter values must be finite and non-negative.'))
        timestamp = fields.Datetime.to_datetime(timestamp)
        if not timestamp or timestamp > fields.Datetime.now():
            raise ValidationError(_('Checkpoint time is required and cannot be in the future.'))
        cp = self.env['fleetone.trip.checkpoint'].sudo().with_context(**internal_context()).create({
            'trip_id': self.id, 'checkpoint_type': kind, 'checkpoint_datetime': timestamp,
            'location_id': location.id, 'odometer': odometer, 'distance_uom': self.vehicle_id.odometer_unit, 'capture_hours': capture_hours,
            'hour_meter': hour_meter if capture_hours else 0, 'user_id': self.env.user.id,
            'reference': '%s/%s' % (self.name, 'OUT' if kind == 'out' else 'IN'), 'note': note})
        readings = self.env['fleetone.vehicle.meter.line']
        Meter = self.env['fleetone.vehicle.meter']
        for meter_type, value in [('odometer', odometer)] + ([('hours', hour_meter)] if capture_hours else []):
            meters = Meter.search([('vehicle_id', '=', self.vehicle_id.id), ('meter_type', '=', meter_type),
                                   ('active', '=', True), ('state', '=', 'active')])
            if len(meters) != 1:
                raise ValidationError(_('Gate posting requires exactly one active %s meter on this Unit.') % meter_type)
            if meter_type == 'hours' and meters.uom != 'hours':
                raise ValidationError(_('Hour Meter must use Hours.'))
            try:
                physical = physical_value(value, meters.reading_offset,
                    self.vehicle_id.odometer_unit if meter_type == 'odometer' else 'hours', meters.uom)
            except ValueError as err:
                raise ValidationError(str(err)) from err
            # Public Meter owner API: no sudo, no private Meter token, validation preserved.
            reading = Meter.create_reading_from_source(self.vehicle_id, physical,
                reading_date=timestamp, source='trip', reference=cp.reference, post=True, meter=meters,
                source_model='fleetone.trip.checkpoint', source_res_id=cp.id)
            readings |= reading
        cp.with_context(**internal_context()).write({'meter_reading_ids': [(6, 0, readings.ids)]})
        return cp

    def _start_trip(self, *, start_datetime, odometer, hour_meter, inspection=None, note=None, capture_hours=False):
        self.ensure_one()
        if not self.gate_control_enabled:
            require_trip_user(self.env)
            with self.env.cr.savepoint():
                self._gate_lock(resources=True)
                self._gate_check_resource_conflict()
                return super()._start_trip(start_datetime=start_datetime, odometer=odometer, hour_meter=hour_meter, inspection=inspection, note=note)
        require_trip_user(self.env)
        with self.env.cr.savepoint():
            self._gate_lock(resources=True)
            if self.checkout_checkpoint_id:
                cp = self.checkout_checkpoint_id
                if (cp.checkpoint_datetime == fields.Datetime.to_datetime(start_datetime) and
                    cp.odometer == odometer and cp.hour_meter == (hour_meter if capture_hours else 0) and
                    cp.capture_hours == capture_hours):
                    if any(line.state != 'posted' for line in cp.meter_reading_ids):
                        raise ValidationError(_('Checkout evidence is no longer Posted; review corrections.'))
                    return True
                raise ValidationError(_('Checkout already exists with different values.'))
            if self.state != 'planned':
                raise UserError(_('Assign/Plan this Trip before checkout.'))
            self._gate_location()
            self._gate_check_resource_conflict()
            inspection = self._gate_inspection('pretrip', inspection)
            if inspection and inspection.inspection_datetime > fields.Datetime.to_datetime(start_datetime):
                raise ValidationError(_('Pre-Trip Inspection cannot be later than checkout.'))
            super()._start_trip(start_datetime=start_datetime, odometer=odometer,
                                hour_meter=hour_meter if capture_hours else 0, inspection=inspection, note=note)
            cp = self._gate_post_checkpoint('out', start_datetime, odometer, hour_meter,
                                            capture_hours, self.origin_location_id, note)
            self._internal_write({'checkout_checkpoint_id': cp.id})
            self._create_event('updated', _('Checked Out; authoritative Meter evidence posted.'), reason=note)
        return True

    def action_mark_in_transit(self):
        require_trip_user(self.env)
        for trip in self:
            with self.env.cr.savepoint():
                trip._gate_lock()
                if trip.operational_phase == 'in_transit':
                    continue
                if not trip.gate_control_enabled or trip.operational_phase != 'checked_out':
                    raise UserError(_('Check Out before marking In Transit.'))
                trip._internal_write({'transit_started_at': fields.Datetime.now(), 'transit_started_by_id': self.env.user.id})
                trip._create_event('updated', _('Trip marked In Transit.'))
        return True

    def _check_in(self, *, end_datetime, end_odometer, end_hour_meter, capture_hours=False, location=None, notes=None):
        self.ensure_one(); require_trip_user(self.env)
        with self.env.cr.savepoint():
            self._gate_lock()
            expected = self._gate_location()
            location = location or expected
            if location != expected:
                raise ValidationError(_('Actual check-in location differs from the expected location; review the Trip route before departure.'))
            if self.checkin_checkpoint_id:
                cp = self.checkin_checkpoint_id
                if (cp.checkpoint_datetime == fields.Datetime.to_datetime(end_datetime) and
                    cp.odometer == end_odometer and cp.hour_meter == (end_hour_meter if capture_hours else 0) and
                    cp.capture_hours == capture_hours and cp.location_id == location):
                    if any(line.state != 'posted' for line in cp.meter_reading_ids):
                        raise ValidationError(_('Check-in evidence is no longer Posted; review corrections.'))
                    return True
                raise ValidationError(_('Check-in already exists with different values.'))
            if not self.gate_control_enabled or self.operational_phase != 'in_transit':
                raise UserError(_('Only an In Transit Trip can Check In.'))
            if fields.Datetime.to_datetime(end_datetime) < self.transit_started_at:
                raise ValidationError(_('Check-in cannot precede the In Transit timestamp.'))
            if self.checkout_checkpoint_id.distance_uom != self.vehicle_id.odometer_unit:
                raise ValidationError(_('Unit distance UoM changed during the Trip; restore/review the Unit configuration before check-in.'))
            if end_odometer < self.start_odometer:
                raise ValidationError(_('Check-in lifetime odometer cannot be below checkout.'))
            if capture_hours != self.checkout_checkpoint_id.capture_hours:
                raise ValidationError(_('Use the same hour-meter capture setting at checkout and check-in.'))
            if capture_hours and end_hour_meter < self.start_hour_meter:
                raise ValidationError(_('Check-in hour meter cannot be below checkout.'))
            cp = self._gate_post_checkpoint('in', end_datetime, end_odometer, end_hour_meter,
                                            capture_hours, location, notes)
            self._capture_tracker_snapshot('end')
            self._internal_write({'checkin_checkpoint_id': cp.id, 'actual_end': end_datetime,
                'end_odometer': end_odometer, 'end_hour_meter': end_hour_meter if capture_hours else 0,
                'completion_notes': notes})
            self._create_event('updated', _('Checked In; Meter evidence posted. Awaiting completion review.'), reason=notes)
        return True

    def action_open_end_wizard(self):
        action = super().action_open_end_wizard()
        if self.gate_control_enabled:
            if self.operational_phase != 'in_transit':
                raise UserError(_('Mark the Trip In Transit before Check In.'))
            action['name'] = _('Check In Trip')
            action['context'].update(default_gate_checkin_only=True,
                default_capture_hours=self.checkout_checkpoint_id.capture_hours,
                default_checkin_location_id=self._gate_location().id)
        return action

    def _complete_trip(self, *, end_datetime, end_odometer, end_hour_meter, inspection=None, notes=None):
        self.ensure_one()
        if not self.gate_control_enabled:
            return super()._complete_trip(end_datetime=end_datetime, end_odometer=end_odometer,
                                           end_hour_meter=end_hour_meter, inspection=inspection, notes=notes)
        require_trip_manager(self.env)
        with self.env.cr.savepoint():
            self._gate_lock()
            if self.operational_phase not in ('checked_in', 'completed'):
                raise UserError(_('Check In and review the evidence before completing this Trip.'))
            cp = self.checkin_checkpoint_id
            if (cp.checkpoint_datetime != fields.Datetime.to_datetime(end_datetime) or
                cp.odometer != end_odometer or cp.hour_meter != end_hour_meter):
                raise ValidationError(_('Completion must use the immutable check-in values.'))
            if self.state == 'completed':
                return True
            evidence = self.checkout_checkpoint_id.meter_reading_ids | cp.meter_reading_ids
            if not evidence or any(row.state != 'posted' for row in evidence):
                raise ValidationError(_('Both gate checkpoints require valid Posted Meter evidence.'))
            inspection = self._gate_inspection('posttrip', inspection)
            if inspection and inspection.inspection_datetime < self.actual_end:
                raise ValidationError(_('Post-Trip Inspection cannot precede actual check-in.'))
            if self.expense_ids.filtered(lambda expense: expense.state == 'draft'):
                raise ValidationError(_('Approve or reject all Draft Trip Expenses before completion.'))
            super()._complete_trip(end_datetime=end_datetime, end_odometer=end_odometer,
                end_hour_meter=end_hour_meter, inspection=inspection, notes=notes)
            self._internal_write({'finalized_at': fields.Datetime.now()})
        return True

    def action_review_complete(self):
        for trip in self:
            trip._complete_trip(end_datetime=trip.actual_end, end_odometer=trip.end_odometer,
                end_hour_meter=trip.end_hour_meter, notes=trip.completion_notes)
        return True

    def action_open_gate_readings(self):
        self.ensure_one()
        readings = self.checkpoint_ids.mapped('meter_reading_ids')
        return {'type': 'ir.actions.act_window', 'name': _('Gate Meter Evidence'),
                'res_model': 'fleetone.vehicle.meter.line', 'view_mode': 'list,form',
                'domain': [('id', 'in', readings.ids)]}

    @api.depends('state', 'planned_end', 'actual_end', 'operational_phase')
    def _compute_live_status(self):
        super()._compute_live_status()
        for trip in self.filtered(lambda row: row.gate_control_enabled and row.operational_phase == 'checked_in'):
            trip.is_overdue = False

    def action_open_gate_location_wizard(self):
        self.ensure_one(); require_trip_manager(self.env)
        if not self.gate_control_enabled or self.operational_phase not in ('assigned', 'checked_out', 'in_transit'):
            raise UserError(_('Only an open gate Trip can change its expected check-in location.'))
        return {'type': 'ir.actions.act_window', 'name': _('Authorize Check-in Location'),
            'res_model': 'fleetone.trip.gate.location.wizard', 'view_mode': 'form', 'target': 'new',
            'context': {'default_trip_id': self.id, 'default_location_id': self._gate_location().id}}

    def _authorize_gate_location(self, location, reason):
        self.ensure_one(); require_trip_manager(self.env)
        with self.env.cr.savepoint():
            self._gate_lock()
            if not self.gate_control_enabled or self.operational_phase not in ('assigned', 'checked_out', 'in_transit'):
                raise UserError(_('Cannot change check-in location after arrival or completion.'))
            location.ensure_one(); location.check_access('read')
            if not location.active or (location.company_id and location.company_id != self.company_id):
                raise ValidationError(_('Choose an active check-in location in this Trip company.'))
            if not reason or not reason.strip():
                raise ValidationError(_('A reason is required to authorize a location change.'))
            previous = self._gate_location()
            self._internal_write({'return_location_id': location.id})
            self._create_event('updated', _('Expected check-in location changed: %s -> %s') %
                               (previous.display_name, location.display_name), reason=reason.strip())
        return True




