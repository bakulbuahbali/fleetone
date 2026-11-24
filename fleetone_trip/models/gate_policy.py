



"""Pure checkpoint policy; no ORM and no ownership bypass."""
import math


def physical_value(lifetime, offset, unit_uom='kilometers', meter_uom='kilometers'):
    if not all(math.isfinite(float(v)) for v in (lifetime, offset)) or lifetime < 0:
        raise ValueError('Meter values must be finite; lifetime must be non-negative.')
    if unit_uom != meter_uom:
        if {unit_uom, meter_uom} != {'kilometers', 'miles'}:
            raise ValueError('Unsupported meter unit conversion.')
        lifetime = lifetime / 1.609344 if meter_uom == 'miles' else lifetime * 1.609344
    value = lifetime - offset
    if value < -0.000001:
        raise ValueError('Lifetime value is below the selected meter continuity offset.')
    return max(value, 0.0)


def phase_for(state, enabled, departed=False, checked_in=False):
    if state == 'draft':
        return 'draft'
    if state == 'planned':
        return 'assigned'
    if state in ('completed', 'cancelled'):
        return state
    if enabled and checked_in:
        return 'checked_in'
    if enabled and not departed:
        return 'checked_out'
    return 'in_transit'




