"""Generate obligations and findings using actual inspection owner workflows."""
from .foundation import build as foundation


def build(c):
    vehicle, driver, meter = foundation(c)
    repair = c.get('inspection_repair_code', 'fleetone.pm.repair.code', c.company({
        'code': c.code('BRAKE'), 'name': 'Periksa dan Perbaiki Sistem Rem', 'criticality': 'safety',
    }))
    for key, critical in [('critical', True), ('deferred', False)]:
        template = c.get('inspection_template_' + key, 'fleetone.trip.inspection.template', c.company({
            'name': 'Checklist Rem — ' + key, 'code': c.code('TPL' + key),
            'inspection_type': 'pretrip', 'di_vehicle_ids': [(6, 0, vehicle.ids)],
            'line_ids': [(0, 0, {'name': 'Kondisi fungsi rem utama', 'category': 'brakes',
                'required': True, 'repair_code_id': repair.id, 'di_critical': critical,
                'di_comment_on_fail': True, 'di_photo_on_fail': False, 'di_route': 'tickler'})],
        }))
        inspection = c.get('inspection_' + key, 'fleetone.trip.inspection', {
            'vehicle_id': vehicle.id, 'driver_id': driver.id, 'template_id': template.id,
            'inspection_type': 'pretrip', 'inspection_datetime': c.ago(1),
            'di_confirmed': True, 'comment': 'Contoh kondisi pelatihan; unit tidak digunakan di jalan.',
        }, after=lambda r: fail_and_post(r))
        finding = inspection.line_ids.mapped('tickler_id')
        if critical:
            c.condition(118, finding)
        else:
            if finding.di_status == 'open':
                c.env['fleetone.inspection.finding.review'].create({
                    'finding_id': finding.id, 'decision': 'deferred', 'defer_until': c.due(3),
                    'reason': 'Jadwalkan review dalam tiga hari; contoh temuan nonkritis.',
                }).action_apply()
            c.condition(120, finding)
    plan = c.get('inspection_plan', 'fleetone.inspection.plan', c.company({
        'name': 'Inspeksi Harian Armada', 'vehicle_id': vehicle.id, 'template_id': template.id,
        'inspection_type': 'pretrip', 'responsible_id': c.env.user.id,
        'interval_days': 1, 'lead_hours': 0, 'next_due': c.ago(2),
    }), after=lambda r: r.action_generate())
    tasks = c.env['fleetone.inspection.task'].search([('plan_id', '=', plan.id), ('state', '=', 'pending')])
    c.condition(117, tasks)
    lagging = c.get('inspection_plan_lagging', 'fleetone.inspection.plan', c.company({
        'name': 'Inspeksi Mingguan Belum Digenerate', 'vehicle_id': vehicle.id,
        'template_id': template.id, 'inspection_type': 'pretrip', 'responsible_id': c.env.user.id,
        'interval_days': 7, 'lead_hours': 0, 'next_due': c.ago(3),
    }))
    c.condition(123, lagging)
    draft = c.get('inspection_draft', 'fleetone.trip.inspection', {
        'vehicle_id': vehicle.id, 'template_id': template.id, 'inspection_type': 'pretrip',
        'inspection_datetime': c.ago(5), 'comment': 'Checklist belum diselesaikan oleh inspector.',
    })
    c.condition(121, draft)


def fail_and_post(inspection):
    inspection.line_ids.write({'result': 'fail', 'comment': 'Respon pengereman tidak sesuai; perlu perbaikan dan verifikasi.'})
    inspection.action_post()
