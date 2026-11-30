from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError

UNIT = 'FO-TRK-001'
TARGET = 125640.0
REFERENCE = 'OD-FO-TRK-001'
LEGACY_REFERENCE = 'DEMO-OD-FO-TRK-001'


class HandlerRegistry(models.AbstractModel):
    _inherit = 'queryone.handler.registry'

    def _get_handlers(self):
        handlers = super()._get_handlers()
        handlers['fleetone.ad04.vehicle_detail_v1'] = {
            'model': 'fleetone.queryone.ad04.builder',
            'method': '_queryone_handler_ad04',
            'risk_level': 'medium', 'reset_safe': False,
        }
        return handlers


class Builder(models.AbstractModel):
    _name = 'fleetone.queryone.ad04.builder'
    _description = 'FleetOne AD04 Vehicle Detail Builder'

    def _ref(self, model, code):
        M = self.env[model]
        for company in (self.env.company.id, False):
            rows = M.search([('code', '=', code), ('company_id', '=', company), ('active', '=', True)], limit=2)
            if len(rows) > 1:
                raise UserError(_('Ambiguous master: %s / %s') % (model, code))
            if rows:
                return rows
        raise UserError(_('Missing master: %s / %s') % (model, code))

    def _plan(self):
        V = self.env['fleet.vehicle'].with_context(active_test=False)
        v = V.search([('company_id', '=', self.env.company.id), ('fleetone_unit_id', '=', UNIT)], limit=2)
        if len(v) != 1 or not v.active:
            raise UserError(_('AD04 requires exactly one active AD03 unit FO-TRK-001 in the current company.'))
        if not v.license_plate:
            raise UserError(_('FO-TRK-001 has no plate. Run AD03 or fill it in the vehicle form.'))
        if (v.model_id.brand_id.name or '').strip().casefold() != 'hino' or (v.model_id.name or '').strip().casefold() not in ('500', 'hino 500'):
            raise UserError(_('Existing unit is not the expected Hino 500; inspect AD03 before continuing.'))
        if v.fleetone_vehicle_lifecycle_state != 'active' or v.state_id.fleetone_stage_code != 'registered':
            raise UserError(_('Complete the AD03 governance workflow (Register and In Service) first.'))
        vals = {}
        for f, model, code in (
            ('fleetone_class_id', 'fleetone.class.code', 'HD'),
            ('fleetone_department_id', 'fleetone.department', 'OPS'),
            ('fleetone_location_id', 'fleetone.location', 'YARD'),
            ('fleetone_vehicle_condition_id', 'fleetone.vehicle.condition', 'GOOD'),
            ('fleetone_pm_group_id', 'fleetone.pm.group', 'A'),
        ):
            if not v[f]:
                vals[f] = self._ref(model, code).id
        if v.fleetone_vehicle_condition_id.blocks_operation:
            raise UserError(_('Existing condition blocks operation. Review vehicle before seeding.'))
        for f, value in [('model_year', '2022'), ('fleetone_gvw', 16000), ('fleetone_axle_count', 2), ('fleetone_tank_capacity', 200)]:
            if not v[f]:
                vals[f] = value
        if v.fleetone_unit_type != 'vehicle' or v.fleetone_primary_meter_type != 'odometer':
            raise UserError(_('Existing vehicle type or primary meter type differs from AD04. Review manually.'))
        M = self.env['fleetone.vehicle.meter'].with_context(active_test=False)
        meters = M.search([('vehicle_id', '=', v.id)])
        primary = meters.filtered(lambda m: m.active and m.state == 'active' and m.is_primary)
        if len(primary) > 1 or (meters and not primary):
            raise UserError(_('Ambiguous meter history or missing active primary. Resolve using Meter Master workflow.'))
        if primary and (primary.meter_type != 'odometer' or primary.uom != 'kilometers' or primary.reading_offset or not primary.sync_to_fleet_odometer):
            raise UserError(_('Existing primary meter has incompatible type, unit, offset or sync policy. Review manually; no history changed.'))
        if v.odometer_unit != 'kilometers':
            raise UserError(_('Native vehicle odometer is not kilometers. Review manually.'))
        R = self.env['fleetone.vehicle.meter.line']
        latest = R.search([('meter_id', '=', primary.id), ('state', '=', 'posted')], order='date desc,id desc', limit=1) if primary else R.browse()
        marker = R.search([('vehicle_id', '=', v.id), ('reference', 'in', [REFERENCE, LEGACY_REFERENCE])], limit=2)
        if marker and (len(marker) != 1 or marker.state != 'posted' or marker.meter_id != primary or marker.value != TARGET):
            raise UserError(_('AD04 reading reference collision or incomplete prior reading; review manually.'))
        native = self.env['fleet.vehicle.odometer'].search([('vehicle_id', '=', v.id)], order='value desc,id desc', limit=1)
        if native and native.value > 0 and (not latest or latest.value < native.value) and (native.value > TARGET or latest):
            raise UserError(_('Native odometer exceeds demo target without matching posted meter evidence. Reconcile before continuing.'))
        if latest and latest.date > fields.Datetime.now():
            raise UserError(_('Latest meter reading is in the future. Review dates.'))
        # Retain any established posted history; never add a fabricated jump.
        # Only an empty/zero-opening meter is seeded automatically.
        if latest and latest.value > 0:
            if latest.validation_state != 'valid' or not latest.fleet_odometer_id:
                raise UserError(_('Existing posted reading lacks valid synchronized evidence. Review it manually.'))
            reading_action = 'REUSE EXISTING POSTED HISTORY'
        elif marker:
            raise UserError(_('AD04 marker exists but latest posted history is inconsistent.'))
        else:
            reading_action = 'CREATE AND POST'
        return v, vals, primary, latest, reading_action

    def _queryone_handler_ad04(self, *, parameters, preview, max_rows):
        if self.env['queryone.policy.service']._environment() not in {'demo', 'test', 'development'}:
            raise AccessError(_('AD04 requires an isolated Demo, Test or Development database.'))
        for group in ('queryone.group_queryone_operator', 'fleetone_base.group_fleetone_manager', 'fleetone_meter.group_fleetone_meter_manager', 'fleetone_meter.group_fleetone_meter_user'):
            if not self.env.user.has_group(group):
                raise AccessError(_('Required group: %s') % group)
        if parameters:
            raise UserError(_('AD04 accepts no runtime parameters.'))
        if max_rows < 10:
            raise UserError(_('AD04 requires a row limit of at least 10.'))
        v, vals, meter, latest, action = self._plan()
        columns = [{'name': n, 'type_code': 'char'} for n in ('Item', 'Current', 'Action / result')]
        rows = [[UNIT, v.display_name, 'REUSE VEHICLE'], ['License Plate', v.license_plate, 'ACTUAL / PRESERVED'], ['Lifecycle', v.fleetone_vehicle_lifecycle_state, 'PRESERVE'], ['PM Group', v.fleetone_pm_group_id.display_name or '-', 'PRESERVE / FILL IF EMPTY'], ['Master fields', ', '.join(vals) or '-', 'FILL EMPTY ONLY'], ['Primary Meter', meter.display_name if meter else '-', 'REUSE' if meter else 'CREATE'], ['Reading km', str(latest.value) if latest else '-', action], ['Driver / photo', '-', 'OPTIONAL MANUAL; NOT CREATED']]
        if preview:
            return {'affected_rows': 0, 'row_count': len(rows), 'columns': columns, 'rows': rows, 'message': _('AD04 preview; no business changes.')}
        # Serialize against concurrent edits to the same vehicle using the owner's lock.
        v._fleetone_lock_identity()
        v.invalidate_recordset()
        v, vals, meter, latest, action = self._plan()
        provenance = []
        def evidence(rec, key, ownership):
            provenance.append({'model_name': rec._name, 'res_id': rec.id, 'external_key': 'FOAD04:C%s:%s' % (self.env.company.id, key), 'ownership_type': ownership})
        affected = 0
        if vals:
            v.write(vals)
            affected += 1
        evidence(v, 'VEHICLE', 'updated' if vals else 'reused')
        if not meter:
            meter = self.env['fleetone.vehicle.meter'].create({'vehicle_id': v.id, 'name': 'Primary Odometer', 'meter_type': 'odometer', 'uom': 'kilometers', 'is_primary': True, 'sync_to_fleet_odometer': True})
            affected += 1
            evidence(meter, 'METER', 'created')
        else:
            evidence(meter, 'METER', 'reused')
        meter._lock_for_operation()
        # Recheck the chain after acquiring the meter lock.
        v, unused, meter, latest, action = self._plan()
        if action == 'CREATE AND POST':
            latest = self.env['fleetone.vehicle.meter.line'].create({'meter_id': meter.id, 'value': TARGET, 'date': fields.Datetime.now(), 'source': 'opening' if not latest else 'manual', 'reference': REFERENCE, 'note': 'Synthetic AD04 demo reading; not real fleet evidence.'})
            latest.action_post()
            if latest.state != 'posted' or latest.validation_state != 'valid' or not latest.fleet_odometer_id:
                raise UserError(_('AD04 reading did not post as valid synchronized evidence. Transaction rolled back.'))
            affected += 2
            evidence(latest.fleet_odometer_id, 'NATIVE_ODOMETER', 'created' if latest.fleet_odometer_created_by_meter else 'reused')
            evidence(latest, 'READING', 'created')
        else:
            if not latest or latest.state != 'posted' or latest.validation_state != 'valid' or not latest.fleet_odometer_id:
                raise UserError(_('Existing posted reading lacks valid synchronized evidence. Review it manually.'))
            # Key includes actual reading ID because later genuine readings may supersede it.
            evidence(latest, 'READING:%s' % latest.id, 'reused')
        rows = [[UNIT, v.display_name, 'REUSED'], ['License Plate', v.license_plate, 'ACTUAL / PRESERVED'], ['Lifecycle', v.fleetone_vehicle_lifecycle_state, 'PRESERVED'], ['PM Group', v.fleetone_pm_group_id.display_name, 'ACTUAL'], ['Primary Meter', meter.display_name, 'ACTIVE'], ['Reading km', str(latest.value), 'POSTED'], ['Reference', latest.reference or '-', 'ACTUAL'], ['Native Odometer', str(latest.fleet_odometer_id.value), 'LINKED']]
        return {'affected_rows': affected, 'row_count': len(rows), 'columns': columns, 'rows': rows, 'provenance': provenance, 'message': _('AD04 completed. Review actual reading and open FO-TRK-001 form.')}
