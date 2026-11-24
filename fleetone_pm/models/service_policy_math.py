"""Generic maintenance policy math; not manufacturer recommendations."""
import calendar
import math
from datetime import timedelta


def next_calendar_date(anchor, months=0, days=0):
    if months < 0 or days < 0 or (months and days):
        raise ValueError('Use either positive calendar months or days, not both.')
    if not anchor or not (months or days):
        return None
    if days:
        return anchor + timedelta(days=days)
    total = anchor.year * 12 + anchor.month - 1 + months
    year, month0 = divmod(total, 12)
    return anchor.replace(year=year, month=month0 + 1,
                          day=min(anchor.day, calendar.monthrange(year, month0 + 1)[1]))


def quantity_exception(actual, expected, tolerance_percent):
    if any(not math.isfinite(float(v)) or v < 0 for v in (actual, expected, tolerance_percent)):
        raise ValueError('Quantity and tolerance must be finite and non-negative.')
    return bool(expected > 0 and abs(actual - expected) > expected * tolerance_percent / 100.0 + 1e-8)


def attention(base_status, remaining, notice):
    mapped = {'inactive': 'inactive', 'due_soon': 'due_soon', 'due': 'due', 'overdue': 'overdue'}
    if base_status in mapped:
        return mapped[base_status]
    if any(value is not None and limit > 0 and 0 < value <= limit for value, limit in zip(remaining, notice)):
        return 'upcoming'
    return 'normal'


def distance_value(value, source_uom, target_uom):
    if not math.isfinite(value) or value < 0:
        raise ValueError('Distance must be finite and non-negative.')
    if source_uom == target_uom:
        return value
    if {source_uom, target_uom} != {'kilometers', 'miles'}:
        raise ValueError('Unsupported PM distance units.')
    return value / 1.609344 if target_uom == 'miles' else value * 1.609344
