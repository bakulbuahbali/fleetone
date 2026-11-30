"""Side-effect-free snapshot rules. No ORM, writes, or privileged reads."""
from datetime import datetime, time, timedelta
import math
import pytz


def rid(value):
    return value[0] if isinstance(value, (tuple, list)) and value else value or False


def title(value):
    return value[1] if isinstance(value, (tuple, list)) and len(value) > 1 else ''


def as_date(value):
    if not value:
        return None
    return value.date() if isinstance(value, datetime) else datetime.strptime(str(value)[:10], '%Y-%m-%d').date()


def as_dt(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None)
    return datetime.fromisoformat(str(value)).replace(tzinfo=None)


def local_day(now, zone):
    """Local midnight to next local midnight, returned as naive UTC."""
    tz = pytz.timezone(zone or 'UTC')
    day = pytz.UTC.localize(now).astimezone(tz).date()
    start = tz.localize(datetime.combine(day, time.min))
    stop = tz.localize(datetime.combine(day + timedelta(days=1), time.min))
    return day, start.astimezone(pytz.UTC).replace(tzinfo=None), stop.astimezone(pytz.UTC).replace(tzinfo=None)


def merged_hours(intervals, start, stop):
    """Clip to the local day and merge overlapping evidence before summing."""
    clipped = sorted((max(a, start), min(b, stop)) for a, b in intervals if a and b and max(a, start) < min(b, stop))
    total = 0.0
    left = right = None
    for a, b in clipped:
        if right is None or a > right:
            if right is not None:
                total += (right - left).total_seconds()
            left, right = a, b
        else:
            right = max(right, b)
    if right is not None:
        total += (right - left).total_seconds()
    return total / 3600


def document_health(row, today, expiry_key='expiry_date', state_key='state', start_key='effective_date'):
    """Evaluate live dates; never trust yesterday's stored expiry flag."""
    if row.get(state_key) in ('draft', 'cancel', 'cancelled', 'closed'):
        return 'missing'
    if row.get(state_key) == 'suspended':
        return 'suspended'
    effective = as_date(row.get(start_key))
    if effective and effective > today:
        return 'not_effective'
    expiry = as_date(row.get(expiry_key))
    if row.get(state_key) == 'expired' or expiry and expiry < today:
        return 'expired'
    if expiry and (expiry - today).days <= (row.get('reminder_days', 30) or 0):
        return 'expiring'
    return 'valid'


def choose_document(rows, today):
    """Select a current renewal before stale history; class/expiry stay together."""
    rows = [r for r in rows if r.get('state') not in ('cancel', 'cancelled', 'draft')]
    rank = {'valid': 0, 'expiring': 1, 'expired': 2, 'suspended': 3, 'not_effective': 4, 'missing': 5}
    return min(rows, key=lambda r: (rank[document_health(r, today)], -(as_date(r.get('effective_date') or r.get('issue_date')) or today).toordinal(), -r['id'])) if rows else None


def active_trip(row, now):
    if row.get('state') == 'en_route':
        return True
    if row.get('state') != 'planned':
        return False
    start, end = as_dt(row.get('planned_start')), as_dt(row.get('planned_end'))
    return bool(start and start <= now and (not end or now <= end))


def lifecycle_status(lifecycle, trips, repairs, findings, known):
    if lifecycle in ('sold', 'retired', 'out_of_service', 'draft'):
        return {'sold': 'Sold', 'retired': 'Retired', 'out_of_service': 'Out of Service', 'draft': 'Draft'}[lifecycle]
    if any(f.get('di_critical') for f in findings):
        return 'Inspection Safety Hold'
    if any(r.get('unit_down') for r in repairs):
        return 'In Maintenance / Unit Down'
    if len(trips) > 1:
        return 'Conflict — multiple current trips'
    if trips:
        return 'On Trip' if trips[0]['state'] == 'en_route' else 'Assigned to Trip'
    # Active lifecycle alone is not dispatch availability.
    return 'In Service — check dispatch readiness' if known else 'In Service — operational sources unknown'


def medical_status(rows, today):
    """Only whole-driver fitness evidence; screening tests are not fit-to-drive."""
    rows = [r for r in rows if r.get('medical_kind') in ('fit_for_duty', 'dot_physical') and as_date(r.get('issue_date')) and as_date(r['issue_date']) <= today]
    if not rows:
        return 'Unknown — no fitness assessment'
    # Latest result per fitness kind; an unfit result cannot be masked by another kind.
    latest = {}
    for row in sorted(rows, key=lambda r: (as_date(r['issue_date']), r['id']), reverse=True):
        latest.setdefault(row['medical_kind'], row)
    if any(r['result_state'] == 'unfit' for r in latest.values()):
        return 'Unfit'
    if any(r['result_state'] == 'restricted' for r in latest.values()):
        return 'Restricted — review required'
    if any(r['result_state'] != 'fit' for r in latest.values()):
        return 'Unknown — assessment pending'
    if any(as_date(r.get('expiry_date')) and as_date(r['expiry_date']) < today for r in latest.values()):
        return 'Expired'
    if any(as_date(r.get('expiry_date')) and (as_date(r['expiry_date']) - today).days <= (r.get('expiring_threshold_days') or 0) for r in latest.values()):
        return 'Expiring'
    return 'Fit to Drive'


def weighted_fuel(rows):
    """Ticket-based distance/volume, grouped by compatible meter and volume UoM.

    Source has no full-tank flag, so never call this full-to-full consumption.
    Exclude meter changes, missing comparisons, warnings and mixed fuels/UoMs.
    """
    groups = {}
    for r in rows:
        if (r.get('state') != 'posted' or r.get('validation_state') != 'valid' or r.get('efficiency_mode') != 'mpg'
                or not r.get('previous_ticket_id') or r.get('meter_delta', 0) <= 0 or r.get('quantity', 0) <= 0):
            continue
        if not all(math.isfinite(r.get(k, 0)) for k in ('meter_delta', 'quantity')):
            continue
        groups.setdefault((rid(r.get('meter_id')), rid(r.get('uom_id')), rid(r.get('fuel_type_id'))), []).append(r)
    if not groups:
        return None
    if len(groups) != 1:
        return 'mixed'
    key, entries = next(iter(groups.items()))
    return key, sum(r['meter_delta'] for r in entries) / sum(r['quantity'] for r in entries), entries
