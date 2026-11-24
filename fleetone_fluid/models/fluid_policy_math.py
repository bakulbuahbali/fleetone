"""Pure fluid due calculations; canonical distance is kilometres."""
import calendar
import math
from datetime import timedelta


def finite_nonnegative(value):
    return math.isfinite(float(value)) and float(value) >= 0


def calendar_due(anchor, months=0, days=0):
    if months < 0 or days < 0 or (months and days):
        raise ValueError('Choose calendar months OR days, both nonnegative.')
    if not anchor or not (months or days):
        return None
    if months:
        total = anchor.year * 12 + anchor.month - 1 + months
        year, month = divmod(total, 12)
        return anchor.replace(year=year, month=month + 1,
                              day=min(anchor.day, calendar.monthrange(year, month + 1)[1]))
    return anchor + timedelta(days=days)


def kilometres(value, uom):
    if not finite_nonnegative(value) or uom not in ('kilometers', 'miles'):
        raise ValueError('Invalid distance or distance UoM.')
    return float(value) * (1.609344 if uom == 'miles' else 1)


def quantity_outlier(actual, capacity, tolerance):
    if not all(finite_nonnegative(v) for v in (actual, capacity, tolerance)):
        raise ValueError('Quantity, capacity and tolerance must be finite and nonnegative.')
    return capacity > 0 and abs(actual - capacity) > capacity * tolerance / 100 + 1e-8


def due_status(remaining, soon, upcoming):
    values = [(v, s, u) for v, s, u in zip(remaining, soon, upcoming) if v is not None]
    if any(v < -1e-6 for v, _, _ in values):
        return 'overdue'
    if any(abs(v) <= 1e-6 for v, _, _ in values):
        return 'due'
    if any(v <= s for v, s, _ in values):
        return 'due_soon'
    if any(v <= u for v, _, u in values):
        return 'upcoming'
    return 'normal'
