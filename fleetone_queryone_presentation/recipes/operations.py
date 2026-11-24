"""Operational deadlines are created as open work, not simulated closed evidence."""
from .foundation import build as foundation


def build(c):
    vehicle, driver, meter = foundation(c)
    repair_code = c.get('operational_repair_code', 'fleetone.pm.repair.code', c.company({
        'name': 'Perbaikan Lampu dan Kelistrikan', 'code': c.code('ELEC')}))
    tickler = c.get('tickler', 'fleetone.vehicle.tickler', c.company({
        'name': 'Lampu belakang kanan perlu diganti', 'vehicle_id': vehicle.id,
        'repair_code_id': repair_code.id, 'due_date': c.due(-1),
    }), after=lambda r: r.action_open())
    c.condition(58, tickler)
    repair_location = c.get('operational_repair_location', 'fleetone.location', c.company({
        'name': 'Bengkel Internal Presentasi — ' + c.batch,
        'code': c.code('REPAIRLOC'),
        'location_type': 'workshop',
        'is_workshop': True,
    }))
    order = c.get('repair_order', 'fleetone.repair.order', c.company({
        'vehicle_id': vehicle.id, 'repair_type': 'inside', 'open_date': c.ago(5),
        'location_id': repair_location.id,
        'scheduled_date': c.ago(4), 'estimated_completion_date': c.ago(1),
    }))
    c.condition(53, order)
    c.condition(54, order)
    trip = c.get('trip_waiting', 'fleetone.trip', c.company({
        'title': 'Trip Menunggu Keberangkatan — ' + c.batch,
        'vehicle_id': vehicle.id, 'driver_id': driver.id,
        'planned_start': c.ago(2), 'planned_end': c.ago(1),
    }))
    c.condition(61, trip)
    tool = c.get('tool', 'fleetone.tool.inventory', c.company({
        'name': 'Torque Wrench 1/2 inch', 'serial_number': c.code('TORQUE'),
        'category': 'measurement', 'tool_type': 'meter',
        'purchase_date': c.due(-360), 'calibration_due_date': c.due(3),
        'maintenance_due_date': c.due(-1), 'warranty_expiry_date': c.due(3),
    }), after=lambda r: r.action_set_available())
    c.condition(87, tool)
    c.condition(88, tool)
    c.condition(92, tool)
    cat = c.get('compliance_category', 'fleetone.compliance.category', c.company({
        'name': 'Keselamatan Armada', 'code': c.code('COMP'), 'category_type': 'safety'}))
    requirement = c.get('compliance_requirement', 'fleetone.compliance.requirement', c.company({
        'name': 'Pemeriksaan Kelengkapan Safety Kit', 'code': c.code('REQ'),
        'category_id': cat.id, 'target_scope': 'vehicle', 'evidence_source': 'manual',
    }))
    task = c.get('compliance_task', 'fleetone.compliance.task', c.company({
        'title': 'Lengkapi APAR, P3K dan segitiga pengaman', 'vehicle_id': vehicle.id,
        'requirement_id': requirement.id, 'due_date': c.due(1),
    }))
    c.condition(93, task)
    audit = c.get('compliance_audit', 'fleetone.compliance.audit', c.company({
        'title': 'Audit Kesiapan Armada Bulanan', 'planned_date': c.due(-1),
        'scope': 'company', 'audit_type': 'safety',
    }), after=lambda r: r.action_plan())
    c.condition(95, audit)
    period = c.get('payroll_period', 'fleetone.payroll.period', c.company({
        'date_start': c.due(-30), 'date_end': c.due(-1),
        'note': 'Rekonsiliasi jam kerja pengemudi belum ditutup; bukan jadwal pembayaran gaji.',
    }))
    c.condition(98, period)
    tracker = c.get('tracker_device', 'fleetone.vehicle.tracker.device', c.company({
        'name': 'GPS Armada Denpasar', 'code': c.code('GPS'), 'warranty_end_date': c.due(3),
    }))
    c.condition(103, tracker)
