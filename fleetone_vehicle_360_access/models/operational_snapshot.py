"""Readonly operational facts on the canonical Vehicle; optional sources degrade explicitly."""
from collections import defaultdict
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError, UserError
from odoo.tools.misc import format_date, format_datetime, formatLang

from .snapshot_rules import (rid, title, as_date, as_dt, local_day, merged_hours, document_health,
                    choose_document, active_trip, lifecycle_status, medical_status, weighted_fuel)

GROUP = 'fleetone_base.group_fleetone_user'
MANAGER = 'fleetone_base.group_fleetone_manager'


def snapshot_field(label, **kw):
    return fields.Char(label, compute='_compute_ops_snapshot', compute_sudo=False, readonly=True, groups=GROUP, **kw)


def indexed(rows, key):
    result = defaultdict(list)
    for row in rows or []:
        result[rid(row.get(key))].append(row)
    return result


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    fleetone_ops_can_manage_driver = fields.Boolean(compute='_compute_ops_driver_editor', compute_sudo=False, groups=GROUP)
    fleetone_ops_driver_status = snapshot_field('Driver Status')
    fleetone_ops_driver_phone = snapshot_field('Mobile / Work Phone')
    fleetone_ops_driver_license_class = snapshot_field('Driving License Class')
    fleetone_ops_driver_license_expiry = fields.Date(compute='_compute_ops_snapshot', compute_sudo=False, readonly=True, groups=GROUP)
    fleetone_ops_driver_license_expiry_display = snapshot_field('Driving License Expiry')
    fleetone_ops_driver_medical_status = snapshot_field('Medical Fitness')
    fleetone_ops_driver_cert_status = snapshot_field('Training & Certification')
    fleetone_ops_driver_duty_hours_display = snapshot_field('Duty Hours Today', help='Recorded trip and approved non-leave time intervals, clipped to the company local day and merged. Partial evidence, not a complete shift or rest assessment. Payroll totals are not added.')
    fleetone_ops_driver_safety_summary = snapshot_field('Safety Alerts')
    fleetone_ops_vehicle_status = snapshot_field('Vehicle Status')
    fleetone_ops_last_odometer_display = snapshot_field('Last Odometer')
    fleetone_ops_gate_summary = snapshot_field('Gate Check-Out / Check-In')
    fleetone_ops_trip_summary = snapshot_field('Current Trip')
    fleetone_ops_location_summary = snapshot_field('Current Location')
    fleetone_ops_next_pm_summary = snapshot_field('Next Preventive Maintenance')
    fleetone_ops_open_repair_summary = snapshot_field('Open Defects / Repairs')
    fleetone_ops_vehicle_compliance_summary = snapshot_field('Document & Insurance Status')
    fleetone_ops_fuel_efficiency_summary = snapshot_field('Fuel Efficiency', help='Weighted posted fuel-ticket distance / volume over the last 30 days. This source does not record full-tank evidence; the result is explicitly a ticket-based estimate, not full-to-full consumption.')

    # Advisory display requirements only. Existing dispatch enforcement is untouched.
    fleetone_ops_required_license_type_id = fields.Many2one('fleetone.license.type', string='Driving License Type for Snapshot', check_company=True, groups=GROUP, help='Exact class/type expected for this Unit. Empty means qualification is Unknown. This display setting does not change dispatch validation.')
    fleetone_ops_required_certification_type_ids = fields.Many2many('fleetone.certification.type', 'fleetone_ops_vehicle_cert_type_rel', 'vehicle_id', 'type_id', string='Required Training / Certification for Snapshot', check_company=True, groups=GROUP, help='Each selected type needs an active certificate or completed, valid training of the same type. Empty means requirements Unknown, not Compliant.')

    @api.depends_context('uid')
    def _compute_ops_driver_editor(self):
        allowed = self.env.su or any(self.env.user.has_group(group) for group in (
            'fleetone_driver.group_driver_manager', 'fleetone_base.group_fleetone_manager', 'base.group_system'))
        for vehicle in self:
            vehicle.fleetone_ops_can_manage_driver = allowed

    @api.model
    def action_fleetone_ops_preflight(self):
        """Module-load guard: the obsolete standalone addon must be removed first."""
        if not (self.env.su or self.env.user.has_group('base.group_system')):
            raise AccessError(_('Administrator access is required.'))
        legacy = self.env['ir.module.module'].search_count([
            ('name', '=', 'fleetone_operational_snapshot'),
            ('state', 'in', ['installed', 'to upgrade', 'to install', 'to remove']),
        ])
        if legacy:
            raise UserError(_(
                'Uninstall the earlier fleetone_operational_snapshot addon before upgrading '
                'Vehicle 360 Access. Record its two snapshot requirement settings first, '
                'then follow README_INSTALL_ID.md. This prevents duplicate views and field ownership.'
            ))
        return True

    @api.model_create_multi
    def create(self, vals_list):
        self._ops_check_config_authority(vals_list)
        return super().create(vals_list)

    def write(self, vals):
        self._ops_check_config_authority([vals])
        return super().write(vals)

    def _ops_check_config_authority(self, vals_list):
        keys = {'fleetone_ops_required_license_type_id', 'fleetone_ops_required_certification_type_ids'}
        has_defaults = any(self.env.context.get('default_' + key) for key in keys)
        if (has_defaults or any(keys.intersection(vals) for vals in vals_list)) and not (self.env.su or self.env.user.has_group(MANAGER)):
            raise AccessError(_('Only a FleetOne Manager may change snapshot requirements.'))

    @api.constrains('company_id', 'fleetone_ops_required_license_type_id', 'fleetone_ops_required_certification_type_ids')
    def _ops_check_requirement_company(self):
        for vehicle in self:
            requirements = list(vehicle.fleetone_ops_required_license_type_id) + list(vehicle.fleetone_ops_required_certification_type_ids)
            if any(r.company_id and r.company_id != vehicle.company_id for r in requirements):
                raise ValidationError(_('Snapshot requirements must belong to the Unit company.'))

    def _ops_fetch(self, model_name, domain, names, order='id desc', latest_by=None):
        """One batched read per source; record rules/company ACL stay in force.

        None marks unavailable data; [] marks an accessible, empty visible scope.
        Read only explicitly selected public facts, never notes or attachments.
        """
        if model_name not in self.env.registry.models:
            return None, _('Unknown — source not installed')
        model = self.env[model_name]
        if any(name not in model._fields for name in names):
            return None, _('Unknown — source contract differs')
        try:
            model = model.with_context(active_test=False)
            if latest_by:
                key, date_field = latest_by
                groups = model.read_group(domain, [key, date_field + ':max'], [key], lazy=False)
                clauses = [[(key, '=', rid(row[key])), (date_field, '=', row[date_field])] for row in groups if row.get(key) and row.get(date_field)]
                if not clauses:
                    return [], ''
                latest_domain = ['|'] * (len(clauses) - 1)
                for clause in clauses:
                    latest_domain += ['&'] + clause
                domain = list(domain) + latest_domain
            return model.search_read(domain, ['id'] + names, order=order), ''
        except AccessError:
            return None, _('Restricted / unavailable')

    def _ops_date(self, value):
        return format_date(self.env, as_date(value)) if value else _('No Data')

    def _ops_time(self, value, tz):
        return format_datetime(self.env, as_dt(value), tz=tz, dt_format='short') if value else _('No Data')

    def _ops_num(self, value, digits=1):
        return formatLang(self.env, value, digits=digits)

    @api.depends('fleetone_driver_id', 'fleetone_driver_id.partner_id', 'fleetone_driver_id.state', 'fleetone_driver_id.active', 'fleetone_driver_id.is_driver', 'company_id', 'fleetone_vehicle_lifecycle_state', 'fleetone_location_id', 'odometer_unit', 'fleetone_ops_required_license_type_id', 'fleetone_ops_required_certification_type_ids')
    @api.depends_context('uid', 'company', 'tz', 'lang')
    def _compute_ops_snapshot(self):
        # A compute can be invoked on unsaved form records. Only persisted IDs query sources.
        vehicles = self.filtered(lambda v: isinstance(v.id, int) and v.id > 0)
        ids = vehicles.ids
        companies = vehicles.mapped('company_id').ids
        now = fields.Datetime.now()
        scope = [('vehicle_id', 'in', ids), ('company_id', 'in', companies)]
        fetch = self._ops_fetch
        trips, trip_error = fetch('fleetone.trip', scope + [('active', '=', True), ('state', 'in', ['planned', 'en_route'])],
            ['vehicle_id', 'company_id', 'driver_id', 'name', 'state', 'planned_start', 'planned_end', 'actual_start', 'actual_end', 'destination_location_id', 'operational_phase'])
        current = [r for r in trips or [] if active_trip(r, now)]
        by_trip = indexed(current, 'vehicle_id')
        # One FleetOne business driver reference. Native driver_id remains an Odoo
        # Contact bridge; Trip.driver_id is historical/operational evidence only.
        canonical_refs = {}
        for vehicle in vehicles:
            try:
                canonical_refs[vehicle.id] = vehicle.fleetone_driver_id.id
            except AccessError:
                canonical_refs[vehicle.id] = None
        selected_ids = list({value for value in canonical_refs.values() if value})
        drivers, driver_error = fetch('fleetone.driver', [('company_id', 'in', companies), ('id', 'in', selected_ids)],
            ['name', 'code', 'partner_id', 'company_id', 'state', 'active', 'is_driver'])
        driver_map = {r['id']: r for r in drivers or []}
        driver_ids = list(driver_map)
        dscope = [('driver_id', 'in', driver_ids), ('company_id', 'in', companies)]
        contacts, phone_error = fetch('res.partner', [('id', 'in', [rid(r['partner_id']) for r in drivers or []]), '|', ('company_id', '=', False), ('company_id', 'in', companies)], ['phone', 'company_id'])
        phones = {r['id']: r.get('phone') for r in contacts or []}
        license_rows, license_error = fetch('fleetone.driver.license', dscope + [('active', '=', True)],
            ['driver_id', 'company_id', 'license_type_id', 'license_class', 'state', 'expiry_date', 'effective_date', 'issue_date', 'reminder_days'])
        medical_rows, medical_error = fetch('fleetone.driver.medical', dscope + [('active', '=', True)],
            ['driver_id', 'company_id', 'medical_kind', 'issue_date', 'expiry_date', 'result_state', 'expiring_threshold_days'])
        cert_rows, cert_error = fetch('fleetone.driver.certification', dscope + [('active', '=', True)],
            ['driver_id', 'company_id', 'certification_type_id', 'state', 'expiry_date', 'effective_date', 'issue_date', 'reminder_days'])
        training_rows, training_error = fetch('fleetone.driver.training', dscope + [('active', '=', True), ('state', '=', 'done')],
            ['driver_id', 'company_id', 'certification_type_id', 'date', 'valid_until', 'state'])
        violations, violation_error = fetch('fleetone.driver.violation', dscope + [('active', '=', True), ('state', 'in', ['review', 'confirmed', 'appealed', 'settled', 'paid'])], ['driver_id', 'company_id', 'state', 'severity'])
        # A two-day UTC envelope covers all company-local days; per-company clipping follows.
        envelope = now - timedelta(days=2)
        duty_trips, duty_trip_error = fetch('fleetone.trip', dscope + [('active', '=', True), ('state', 'in', ['en_route', 'completed']), ('actual_start', '<=', now), '|', ('actual_end', '=', False), ('actual_end', '>=', envelope)],
            ['driver_id', 'company_id', 'actual_start', 'actual_end', 'state'])
        duty_times, duty_error = fetch('fleetone.driver.time', dscope + [('active', '=', True), ('state', 'in', ['confirmed', 'approved']), ('time_type', 'not in', ['vacation', 'sick']), '|', ('date', '>=', envelope.date()), ('end_datetime', '>=', envelope)],
            ['driver_id', 'company_id', 'date', 'start_datetime', 'end_datetime', 'duration_mode', 'hours', 'state'])
        meters, meter_error = fetch('fleetone.vehicle.meter', scope + [('active', '=', True), ('state', '=', 'active')],
            ['vehicle_id', 'company_id', 'meter_type', 'uom', 'is_primary', 'sequence'], 'is_primary desc, sequence, id')
        meter_ids = [r['id'] for r in meters or []]
        readings, reading_error = fetch('fleetone.vehicle.meter.line', [('meter_id', 'in', meter_ids), ('company_id', 'in', companies), ('state', '=', 'posted'), ('validation_state', 'in', ['valid', 'warning']), ('date', '<=', now)],
            ['meter_id', 'company_id', 'value', 'effective_value', 'date', 'source'], 'date desc, id desc', latest_by=('meter_id', 'date'))
        native, native_error = fetch('fleet.vehicle.odometer', [('vehicle_id', 'in', ids), ('date', '<=', now.date())], ['vehicle_id', 'value', 'date'], 'date desc, id desc', latest_by=('vehicle_id', 'date'))
        checkpoints, gate_error = fetch('fleetone.trip.checkpoint', scope + [('checkpoint_datetime', '<=', now), ('trip_id.state', '!=', 'cancelled')],
            ['vehicle_id', 'company_id', 'checkpoint_type', 'checkpoint_datetime', 'odometer', 'distance_uom'], 'checkpoint_datetime desc, id desc', latest_by=('vehicle_id', 'checkpoint_datetime'))
        repairs, repair_error = fetch('fleetone.repair.order', scope + [('state', 'in', ['open', 'in_progress', 'waiting_parts', 'waiting_vendor', 'ready_to_close'])],
            ['vehicle_id', 'company_id', 'state', 'unit_down'])
        findings, finding_error = fetch('fleetone.vehicle.tickler', scope + [('di_finding', '=', True), ('di_status', 'not in', ['verified', 'not_required'])],
            ['vehicle_id', 'company_id', 'di_critical', 'di_status'])
        pm_rows, pm_error = fetch('fleetone.vehicle.pm.schedule', scope + [('active', '=', True), ('state', '=', 'active')],
            ['vehicle_id', 'company_id', 'repair_code', 'next_due_date', 'next_due_miles', 'next_due_hours', 'next_due_fuel', 'next_due_other', 'service_distance_uom', 'due_status', 'data_quality_state', 'data_quality_note'])
        documents, doc_error = fetch('fleetone.unit.license', scope + [('active', '=', True)],
            ['vehicle_id', 'company_id', 'license_type_id', 'permit_type_id', 'state', 'expiry_date', 'effective_date', 'issue_date', 'reminder_days'])
        coverage, insurance_error = fetch('fleetone.insurance.policy.vehicle', scope + [('active', '=', True)],
            ['vehicle_id', 'company_id', 'policy_id', 'date_start', 'date_end', 'is_primary'])
        policies, policy_error = fetch('fleetone.insurance.policy', [('id', 'in', [rid(r['policy_id']) for r in coverage or []]), ('company_id', 'in', companies), ('active', '=', True)], ['company_id', 'state', 'date_start', 'date_end', 'renewal_notice_days'])
        policy_map = {r['id']: r for r in policies or []}
        tracker, tracker_error = fetch('fleetone.tracker.unit', scope + [('active', '=', True)],
            ['vehicle_id', 'company_id', 'current_location_name', 'current_start_datetime'])
        device_links, device_link_error = fetch('fleetone.vehicle.tracker.assignment', scope + [('active', '=', True), ('date_end', '=', False)],
            ['vehicle_id', 'company_id', 'device_id', 'date_start'], 'date_start desc, id desc')
        devices, device_error = fetch('fleetone.vehicle.tracker.device', [('id', 'in', [rid(r['device_id']) for r in device_links or []]), ('company_id', 'in', companies)],
            ['company_id', 'last_ping_datetime', 'last_location_text', 'last_latitude', 'last_longitude'])
        device_map = {r['id']: r for r in devices or []}
        fuel, fuel_error = fetch('fleetone.fuel.ticket', scope + [('state', '=', 'posted'), ('transaction_date', '>=', now - timedelta(days=30)), ('transaction_date', '<=', now)],
            ['vehicle_id', 'company_id', 'state', 'validation_state', 'efficiency_mode', 'previous_ticket_id', 'meter_id', 'meter_delta', 'quantity', 'uom_id', 'fuel_type_id', 'transaction_date', 'meter_reading_id'], 'transaction_date desc, id desc')
        # Validate the comparable ticket uses the same physical meter and UoM.
        previous, previous_error = fetch('fleetone.fuel.ticket', [('id', 'in', [rid(r['previous_ticket_id']) for r in fuel or []]), ('company_id', 'in', companies)],
            ['vehicle_id', 'company_id', 'state', 'meter_id', 'uom_id', 'fuel_type_id', 'transaction_date', 'meter_reading_id'])
        previous_map = {r['id']: r for r in previous or []}
        maps = {key: indexed(rows, field) for key, rows, field in [
            ('license', license_rows, 'driver_id'), ('medical', medical_rows, 'driver_id'), ('cert', cert_rows, 'driver_id'), ('training', training_rows, 'driver_id'),
            ('violations', violations, 'driver_id'), ('duty_trips', duty_trips, 'driver_id'), ('duty_times', duty_times, 'driver_id'),
            ('meters', meters, 'vehicle_id'), ('readings', readings, 'meter_id'), ('native', native, 'vehicle_id'), ('gate', checkpoints, 'vehicle_id'),
            ('repairs', repairs, 'vehicle_id'), ('findings', findings, 'vehicle_id'), ('pm', pm_rows, 'vehicle_id'), ('documents', documents, 'vehicle_id'),
            ('coverage', coverage, 'vehicle_id'), ('tracker', tracker, 'vehicle_id'), ('device_links', device_links, 'vehicle_id'), ('fuel', fuel, 'vehicle_id')]}
        errors = dict(trip=trip_error, driver=driver_error, phone=phone_error, license=license_error, medical=medical_error, cert=cert_error,
                      training=training_error, violation=violation_error, duty_trip=duty_trip_error, duty=duty_error, meter=meter_error, reading=reading_error,
                      native=native_error, gate=gate_error, repair=repair_error, finding=finding_error, pm=pm_error, doc=doc_error,
                      insurance=insurance_error or policy_error, tracker=tracker_error, device=device_link_error or device_error, fuel=fuel_error or previous_error)
        for vehicle in self:
            for name, field in vehicle._fields.items():
                if name.startswith('fleetone_ops_') and field.compute == '_compute_ops_snapshot':
                    vehicle[name] = False if field.type in ('many2one', 'date') else _('No Data')
            if vehicle not in vehicles:
                vehicle.fleetone_ops_driver_status = _('Not Assigned — save Unit first')
                vehicle.fleetone_ops_vehicle_status = _('Draft')
                continue
            # Company partner timezone represents the operational company day; never assume UTC or the user's browser day.
            tz = vehicle.company_id.partner_id.tz or 'UTC'
            today, day_start, day_end = local_day(now, tz)
            cid = vehicle.company_id.id
            def own(key, identity):
                return [r for r in maps[key].get(identity, []) if not r.get('company_id') or rid(r['company_id']) == cid]
            active = [r for r in by_trip[vehicle.id] if rid(r['company_id']) == cid]
            canonical_id = canonical_refs.get(vehicle.id)
            driver = driver_map.get(canonical_id)
            trip_driver_set = {rid(r['driver_id']) for r in active}
            trip_driver_conflict = bool(trip_driver_set and trip_driver_set != {canonical_id})
            if driver and rid(driver['company_id']) != cid:
                driver = None
            if driver:
                did = driver['id']
                driver_trips = own('duty_trips', did)
                duty_live = any(r['state'] == 'en_route' and not r['actual_end'] for r in driver_trips)
                unavailable = not driver['active'] or not driver['is_driver'] or driver['state'] != 'active'
                status = _('Unavailable') if unavailable else (_('On Duty — active trip') if duty_live else _('Unknown — no live duty evidence'))
                if len(trip_driver_set) > 1:
                    status += _(' • Conflict — multiple trip drivers; Assigned Driver retained')
                elif trip_driver_conflict:
                    status += _(' • Conflict — Trip driver differs from Assigned Driver')
                if trip_error:
                    status += ' • ' + trip_error
                vehicle.fleetone_ops_driver_status = status
                vehicle.fleetone_ops_driver_phone = phones.get(rid(driver['partner_id'])) or phone_error or _('No Data')
                required = vehicle.fleetone_ops_required_license_type_id
                matches = [r for r in own('license', did) if required and rid(r['license_type_id']) == required.id]
                license_row = choose_document(matches, today)
                if license_error:
                    vehicle.fleetone_ops_driver_license_class = license_error
                    vehicle.fleetone_ops_driver_license_expiry_display = license_error
                elif not required:
                    vehicle.fleetone_ops_driver_license_class = _('Unknown — required class not set')
                    vehicle.fleetone_ops_driver_license_expiry_display = _('Unknown — required class not set')
                elif not license_row:
                    vehicle.fleetone_ops_driver_license_class = _('Missing / Not Qualified')
                    vehicle.fleetone_ops_driver_license_expiry_display = _('No matching license')
                else:
                    vehicle.fleetone_ops_driver_license_class = '%s • %s' % (license_row['license_class'] or title(license_row['license_type_id']), document_health(license_row, today).replace('_', ' ').title())
                    vehicle.fleetone_ops_driver_license_expiry = license_row['expiry_date']
                    vehicle.fleetone_ops_driver_license_expiry_display = vehicle._ops_date(license_row['expiry_date']) if license_row['expiry_date'] else _('No expiry recorded — verify type policy')
                    try:
                        if required.requires_expiry_date and not license_row['expiry_date']:
                            vehicle.fleetone_ops_driver_license_class = _('Missing required expiry — qualification unknown')
                    except AccessError:
                        vehicle.fleetone_ops_driver_license_class = _('Restricted / unavailable type policy')
                vehicle.fleetone_ops_driver_medical_status = medical_error or _(medical_status(own('medical', did), today))
                try:
                    vehicle.fleetone_ops_driver_cert_status = cert_error or training_error or vehicle._ops_cert_summary(own('cert', did), own('training', did), today)
                except AccessError:
                    vehicle.fleetone_ops_driver_cert_status = _('Restricted / unavailable type policy')
                intervals = [(as_dt(r['actual_start']), as_dt(r['actual_end']) or now) for r in driver_trips]
                times = own('duty_times', did)
                ranged = [r for r in times if r['duration_mode'] == 'range' and r['state'] == 'approved']
                intervals += [(as_dt(r['start_datetime']), as_dt(r['end_datetime'])) for r in ranged]
                hours_only = any(r['duration_mode'] == 'hours' and as_date(r['date']) == today for r in times)
                has_today = any(a and b and a < day_end and b > day_start for a, b in intervals)
                if has_today:
                    duty_text = _('%s h recorded (partial)') % vehicle._ops_num(merged_hours(intervals, day_start, min(day_end, now)))
                    if hours_only or duty_error or duty_trip_error:
                        duty_text += _(' • incomplete sources')
                else:
                    duty_text = duty_error or duty_trip_error or (_('Unknown — hours-only entries') if hours_only else _('No Data — no recorded duty today'))
                vehicle.fleetone_ops_driver_duty_hours_display = duty_text + ' • ' + tz
                alerts = own('violations', did)
                vehicle.fleetone_ops_driver_safety_summary = violation_error or _('%(open)s open / %(critical)s critical (visible)', open=len(alerts), critical=sum(r['severity'] == 'critical' for r in alerts))
            else:
                vehicle.fleetone_ops_driver_status = driver_error or (_('Restricted / unavailable driver') if canonical_id or canonical_id is None else _('Not Assigned'))
                if trip_driver_conflict:
                    vehicle.fleetone_ops_driver_status += _(' • Conflict — Trip driver differs from Assigned Driver')
                for suffix in ('phone', 'license_class', 'license_expiry_display', 'medical_status', 'cert_status', 'duty_hours_display', 'safety_summary'):
                    vehicle['fleetone_ops_driver_' + suffix] = driver_error or _('No Data — no visible assigned driver')
            ro, defects = own('repairs', vehicle.id), own('findings', vehicle.id)
            vehicle.fleetone_ops_vehicle_status = _(lifecycle_status(vehicle.fleetone_vehicle_lifecycle_state, active, ro, defects, not (trip_error or repair_error or finding_error)))
            if len(active) > 1:
                vehicle.fleetone_ops_trip_summary = _('Conflict — %s current trips (visible)') % len(active)
            elif active:
                trip = active[0]
                vehicle.fleetone_ops_trip_summary = ' • '.join(filter(None, [trip['name'], title(trip['destination_location_id']), trip['operational_phase'].replace('_', ' ').title()]))
            else:
                vehicle.fleetone_ops_trip_summary = trip_error or _('No Active Trip (visible)')
            if trip_driver_conflict:
                vehicle.fleetone_ops_trip_summary += _(' • Driver conflict — verify Trip')
            vm = own('meters', vehicle.id)
            by_meter = {r['id']: r for r in vm}
            chosen = next((r for r in vm if r['is_primary']), None) or next((r for r in vm if r['meter_type'] == 'odometer'), None)
            latest = maps['readings'].get(chosen['id'], [])[:1] if chosen else []
            if latest:
                line = latest[0]
                unit = {'kilometers': 'km', 'miles': 'mi', 'hours': 'h', 'cycles': 'cycles', 'units': 'units'}.get(chosen['uom'], chosen['uom'])
                vehicle.fleetone_ops_last_odometer_display = '%s %s • %s • %s' % (vehicle._ops_num(line['value']), unit, vehicle._ops_time(line['date'], tz), line['source'])
                if abs(line['effective_value'] - line['value']) > 0.0001:
                    vehicle.fleetone_ops_last_odometer_display += _(' • lifetime %s') % vehicle._ops_num(line['effective_value'])
            elif chosen:
                vehicle.fleetone_ops_last_odometer_display = reading_error or _('No Data — primary meter has no posted reading')
            elif own('native', vehicle.id):
                reading = own('native', vehicle.id)[0]
                vehicle.fleetone_ops_last_odometer_display = '%s %s • %s • Odoo' % (vehicle._ops_num(reading['value']), vehicle.odometer_unit, vehicle._ops_date(reading['date']))
            else:
                vehicle.fleetone_ops_last_odometer_display = meter_error or native_error or _('No Data')
            gate = own('gate', vehicle.id)
            vehicle.fleetone_ops_gate_summary = gate_error or _('No Gate Event (visible)')
            if gate:
                event = gate[0]
                vehicle.fleetone_ops_gate_summary = '%s • %s • %s %s' % (_('Checked Out') if event['checkpoint_type'] == 'out' else _('Checked In'), vehicle._ops_time(event['checkpoint_datetime'], tz), vehicle._ops_num(event['odometer']), event['distance_uom'] or _('unit unknown'))
            vehicle.fleetone_ops_open_repair_summary = _('%(repairs)s repair orders • %(defects)s findings • %(critical)s critical (visible)', repairs=len(ro), defects=len(defects), critical=sum(r['di_critical'] for r in defects))
            if repair_error or finding_error:
                vehicle.fleetone_ops_open_repair_summary += ' • ' + (repair_error or finding_error)
            # Counts are separate categories, never an inflated combined-case total.
            vehicle.fleetone_ops_next_pm_summary = pm_error or vehicle._ops_pm_summary(own('pm', vehicle.id), vm, maps['readings'], today)
            vehicle.fleetone_ops_vehicle_compliance_summary = vehicle._ops_compliance_summary(own('documents', vehicle.id), doc_error, own('coverage', vehicle.id), policy_map, errors['insurance'], today)
            vehicle.fleetone_ops_location_summary = vehicle._ops_location(own('device_links', vehicle.id), device_map, own('tracker', vehicle.id), errors, now, tz)
            comparable = [r for r in own('fuel', vehicle.id) if (rid(r['previous_ticket_id']) in previous_map
                and previous_map[rid(r['previous_ticket_id'])]['state'] == 'posted'
                and rid(previous_map[rid(r['previous_ticket_id'])]['company_id']) == cid
                and rid(previous_map[rid(r['previous_ticket_id'])]['vehicle_id']) == vehicle.id
                and all(rid(previous_map[rid(r['previous_ticket_id'])][key]) == rid(r[key]) for key in ('meter_id', 'uom_id', 'fuel_type_id')))]
            vehicle.fleetone_ops_fuel_efficiency_summary = errors['fuel'] or vehicle._ops_fuel_summary(comparable, by_meter, tz)

    def _ops_cert_summary(self, certs, training, today):
        self.ensure_one()
        required = self.fleetone_ops_required_certification_type_ids
        if not required:
            return _('Unknown — required types not set')
        statuses = []
        for kind in required:
            cert = choose_document([r for r in certs if rid(r['certification_type_id']) == kind.id], today)
            health = document_health(cert, today) if cert else 'missing'
            if cert and kind.requires_expiry and not cert['expiry_date']:
                health = 'missing'
            # A completed course may satisfy the same explicitly selected type.
            courses = [r for r in training if rid(r['certification_type_id']) == kind.id and as_date(r['date']) <= today]
            current_courses = [r for r in courses if (r['valid_until'] or not kind.requires_expiry) and (not r['valid_until'] or as_date(r['valid_until']) >= today)]
            if health not in ('valid', 'expiring') and current_courses:
                health = 'expiring' if all(r['valid_until'] and (as_date(r['valid_until']) - today).days <= 30 for r in current_courses) else 'valid'
            statuses.append(health)
        if any(s not in ('valid', 'expiring') for s in statuses):
            return _('Non-Compliant / Missing required evidence')
        return _('Expiring') if 'expiring' in statuses else _('Compliant (selected requirements)')

    def _ops_pm_summary(self, rows, meters, readings, today):
        if not rows:
            return _('No Schedule (visible)')
        rank = {'overdue': 0, 'due': 1, 'due_soon': 2, 'not_due': 3, 'inactive': 4}
        # Rank status first; within status use nearest date. Different units are never added.
        candidates = sorted(rows, key=lambda r: (rank.get(r['due_status'], 5), as_date(r['next_due_date']) or as_date('9999-12-31'), r['id']))
        row = candidates[0]
        facts = [row['repair_code'], row['due_status'].replace('_', ' ').title()]
        if row['next_due_date']:
            facts.append(self._ops_date(row['next_due_date']))
        for kind, threshold in [('odometer', 'next_due_miles'), ('hours', 'next_due_hours')]:
            if not row[threshold]:
                continue
            meter = next((m for m in meters if m['meter_type'] == kind), None)
            unit = {'kilometers': 'km', 'miles': 'mi', 'hours': 'h'}.get(meter['uom'], meter['uom']) if meter else _('unit unknown')
            if kind == 'odometer':
                unit = {'kilometers': 'km', 'miles': 'mi'}.get(row['service_distance_uom'], _('unit unknown'))
            text = '%s %s' % (self._ops_num(row[threshold]), unit)
            latest = readings.get(meter['id'], [])[:1] if meter else []
            if latest:
                current = latest[0]['effective_value']
                if kind == 'odometer' and meter['uom'] != row['service_distance_uom']:
                    if meter['uom'] == 'miles' and row['service_distance_uom'] == 'kilometers':
                        current *= 1.609344
                    elif meter['uom'] == 'kilometers' and row['service_distance_uom'] == 'miles':
                        current /= 1.609344
                    else:
                        facts.append(_('Meter unit differs — review PM'))
                        current = None
                if current is not None:
                    text += _(' (remaining %s)') % self._ops_num(row[threshold] - current)
            facts.append(text)
        if row['next_due_fuel']:
            facts.append(_('Fuel threshold %s (see PM)') % self._ops_num(row['next_due_fuel']))
        if row['next_due_other']:
            facts.append(_('Other meter threshold %s (see PM)') % self._ops_num(row['next_due_other']))
        if row['data_quality_state'] != 'ok':
            facts.append(_('Needs data review'))
        if len(rows) > 1:
            facts.append(_('%s active schedules') % len(rows))
        return ' • '.join(facts)

    def _ops_compliance_summary(self, docs, doc_error, rows, policy_map, insurance_error, today):
        # Canonical unit license records only; compatibility facades are not counted twice.
        groups = defaultdict(list)
        for row in docs:
            key = (rid(row['license_type_id']), rid(row['permit_type_id']))
            groups[key].append(row)
        current = [choose_document(group, today) for group in groups.values()]
        health = [document_health(row, today) for row in current if row]
        if doc_error:
            document_text = doc_error
        elif not health:
            document_text = _('Missing / Unknown')
        elif any(s in ('expired', 'suspended', 'missing', 'not_effective') for s in health):
            document_text = _('Expired / Missing / Suspended')
        elif 'expiring' in health:
            document_text = _('Expiring — required scope unverified')
        else:
            document_text = _('Recorded valid — required scope unverified')
        dates = [as_date(r['expiry_date']) for r in current if r and r['expiry_date']]
        if dates:
            document_text += ' • ' + self._ops_date(min(dates))
        # A policy and its Unit coverage period must both cover today.
        valid = []
        ended = []
        for row in rows:
            policy = policy_map.get(rid(row['policy_id']))
            if not policy or rid(policy['company_id']) != self.company_id.id:
                continue
            start = max(as_date(row['date_start']), as_date(policy['date_start']))
            end = min(as_date(row['date_end']), as_date(policy['date_end']))
            if policy['state'] == 'active' and start <= today <= end:
                valid.append((row, policy, end))
            elif end < today or policy['state'] == 'expired':
                ended.append(end)
        if insurance_error:
            insurance_text = insurance_error
        elif valid:
            chosen = sorted(valid, key=lambda x: (not x[0]['is_primary'], x[2], x[0]['id']))[0]
            expiry = chosen[2]
            insurance_text = (_('Expiring') if (expiry - today).days <= chosen[1]['renewal_notice_days'] else _('Valid coverage')) + ' • ' + self._ops_date(expiry)
        else:
            insurance_text = _('Expired') if ended else _('Missing / Inactive coverage')
        return _('Docs: %(docs)s | Insurance: %(insurance)s', docs=document_text, insurance=insurance_text)

    def _ops_location(self, links, device_map, tracker, errors, now, tz):
        eligible = [link for link in links if as_date(link['date_start']) <= local_day(now, tz)[0]]
        if len(eligible) > 1:
            return _('Conflict — multiple active tracking devices')
        if eligible:
            device = device_map.get(rid(eligible[0]['device_id']))
            if device and device['last_ping_datetime'] and as_dt(device['last_ping_datetime']) <= now:
                text = device['last_location_text'] or ('%.6f, %.6f' % (device['last_latitude'], device['last_longitude']))
                # Source has no guaranteed update SLA; always label GPS as last known.
                return _('Last known GPS: %(location)s • %(time)s', location=text, time=self._ops_time(device['last_ping_datetime'], tz))
        if tracker and tracker[0]['current_location_name']:
            return _('Placement: %(location)s • %(time)s', location=tracker[0]['current_location_name'], time=self._ops_time(tracker[0]['current_start_datetime'], tz))
        try:
            base = self.fleetone_location_id.display_name if self.fleetone_location_id else ''
        except AccessError:
            base = ''
        return _('Base: %s') % base if base else errors['tracker'] or errors['device'] or _('No Data')

    def _ops_fuel_summary(self, rows, meters, tz):
        result = weighted_fuel(rows)
        if result is None:
            return _('No Data — no comparable posted tickets (30d)')
        if result == 'mixed':
            return _('Mixed meters / fuel / UoM — review Fuel detail')
        (meter_id, volume_id, _fuel_type), ratio, entries = result
        meter = meters.get(meter_id)
        if not meter or meter['meter_type'] != 'odometer' or meter['uom'] not in ('kilometers', 'miles'):
            return _('Not Applicable / distance unit unverified')
        litre = self.env.ref('uom.product_uom_litre', raise_if_not_found=False)
        if not litre or volume_id != litre.id:
            return _('Volume UoM differs from litre — see Fuel detail')
        # Miles converted explicitly; the historic field name mpg is not a unit guarantee.
        km_per_litre = ratio * (1.609344 if meter['uom'] == 'miles' else 1)
        last = max(as_dt(r['transaction_date']) for r in entries)
        return _('%(value)s km/L • 30d ticket estimate • %(date)s', value=self._ops_num(km_per_litre, 2), date=self._ops_time(last, tz))
