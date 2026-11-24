"""PM due values remain computed by fleetone_pm, never written as a status."""
from .foundation import build as foundation

SERVICES = [(29, 'PM Berkala'), (30, 'Oil Filter'), (31, 'Fuel Filter'),
            (32, 'Air Filter'), (33, 'Timing Belt'), (34, 'Brake Pad'), (35, 'Tire Rotation')]


def build(c):
    vehicle, driver, meter = foundation(c)
    for number, title in SERVICES:
        repair = c.get('pm_code_' + str(number), 'fleetone.pm.repair.code', c.company({
            'code': c.code('RC' + str(number)), 'name': title,
        }))
        rec = c.get('pm_schedule_' + str(number), 'fleetone.vehicle.pm.schedule', c.company({
            'vehicle_id': vehicle.id, 'repair_code_id': repair.id, 'repair_code': repair.code,
            'interval_days': 180, 'interval_miles': 10000,
            'history_confirmed': True, 'last_service_date': c.due(-181),
            'last_service_miles': 115587.0,
            'responsible_user_id': False,
        }))
        if number == 29:
            # Only the general PM row belongs to the generic category. Specific
            # repair-code rows must not be swallowed by the generic binding.
            c.condition(number, rec)
        else:
            c.condition(number, rec, repair_code_ids=[(6, 0, repair.ids)])
    c.condition(37, rec)
    review_code = c.get('pm_review_code', 'fleetone.pm.repair.code', c.company({
        'code': c.code('PMREV'), 'name': 'Review Baseline PM'}))
    review = c.get('pm_review_schedule', 'fleetone.vehicle.pm.schedule', c.company({
        'vehicle_id': vehicle.id, 'repair_code_id': review_code.id, 'repair_code': review_code.code,
        'interval_days': 180, 'history_confirmed': False, 'responsible_user_id': False,
    }))
    c.condition(36, review)
