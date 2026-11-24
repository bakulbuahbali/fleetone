"""Shared capabilities, scope and arithmetic; no successor-module dependency."""
import math
from odoo import _
from odoo.exceptions import AccessError, ValidationError

CAPABILITY = object()
TOKEN_KEY = '_component_enterprise_capability'


def trusted(env):
    return env.context.get(TOKEN_KEY) is CAPABILITY


def manager(env):
    if not env.user.has_group('fleetone_component.group_fleetone_component_manager'):
        raise AccessError(_('Component Manager access is required.'))


def installer(env):
    if not env.user.has_group('fleetone_component.group_fleetone_component_installer'):
        raise AccessError(_('Component Installer access is required.'))


def scope(record, *links):
    for link in links:
        if link and link.company_id and link.company_id != record.company_id:
            raise ValidationError(_('Component references must use the same company or a shared master.'))


def nonnegative(*values):
    if any(not math.isfinite(float(v)) or v < 0 for v in values):
        raise ValidationError(_('Values must be finite and nonnegative.'))


def counter_delta(start, end):
    nonnegative(start, end)
    if end + 0.000001 < start:
        raise ValidationError(_('Lifetime counter cannot be lower than its installation baseline. Review meter continuity.'))
    return max(0.0, end-start)


def union_hours(intervals):
    """Elapsed downtime without double-counting overlapping work periods."""
    merged = []
    for start, end in sorted(intervals):
        if end < start:
            raise ValidationError(_('Work end must not precede work start.'))
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return sum((end-start).total_seconds()/3600.0 for start, end in merged)


def unit_snapshot(env, vehicle):
    """Read the installed owner dynamically; never writes/duplicates vehicle meters."""
    result = {}
    if not vehicle:
        return result
    if 'fleetone.vehicle.meter' in env:
        meters = env['fleetone.vehicle.meter'].search([
            ('vehicle_id','=',vehicle.id), ('company_id','=',vehicle.company_id.id),
            ('active','=',True), ('state','=','active')], order='is_primary desc, sequence, id')
        for axis, kind in [('km','odometer'),('hours','hours'),('cycles','cycles')]:
            meter = meters.filtered(lambda m: m.meter_type == kind)[:1]
            if meter and meter.current_date:
                value = meter.current_effective_value
                if axis == 'km' and meter.uom == 'miles':
                    value *= 1.609344
                result[axis] = (value, 'fleetone:%s' % meter.id)
    if 'km' not in result:
        reading = env['fleet.vehicle.odometer'].search([('vehicle_id','=',vehicle.id)], order='date desc,id desc', limit=1)
        if reading:
            factor = 1.609344 if vehicle.odometer_unit == 'miles' else 1.0
            result['km'] = (reading.value*factor, 'native')
    return result


