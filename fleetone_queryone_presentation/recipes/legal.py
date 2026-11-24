"""SIM and unit-document fixtures are activated through their existing actions."""
from .foundation import build as foundation


def activate(c, record):
    c.evidence(record)
    record.action_activate_record()


def build(c):
    vehicle, driver, meter = foundation(c)
    for suffix, day, number, model in [
        ('sim', 3, 1, 'fleetone.driver.license'),
        ('cert', 15, 2, 'fleetone.driver.certification'),
    ]:
        values = c.company({'name': 'SIM B II Umum' if suffix == 'sim' else 'Defensive Driving',
            'driver_id': driver.id, 'employee_id': driver.employee_id.id,
            'issue_date': c.due(-360), 'effective_date': c.due(-360), 'expiry_date': c.due(day),
            'reference': c.code(suffix)})
        rec = c.get(suffix, model, values, after=lambda r: activate(c, r))
        c.condition(number, rec)
    for number, title, days in [(5, 'STNK', 3), (6, 'Pajak Tahunan', 15), (7, 'KIR', 0), (8, 'Izin Operasi', 5)]:
        kind = c.get('license_type_' + str(number), 'fleetone.license.type', c.company({
            'name': title, 'code': c.code('LT' + str(number)), 'category': 'vehicle',
            'requires_attachment': True,
        }))
        rec = c.get('license_' + str(number), 'fleetone.unit.license', c.company({
            'name': title + ' — ' + vehicle.license_plate, 'vehicle_id': vehicle.id,
            'license_type_id': kind.id, 'license_number': c.code('DOC' + str(number)),
            'issue_date': c.due(-360), 'effective_date': c.due(-360), 'expiry_date': c.due(days),
        }), after=lambda r: activate(c, r))
        c.condition(number, rec, license_type_ids=[(6, 0, kind.ids)])
    return vehicle, driver, meter
