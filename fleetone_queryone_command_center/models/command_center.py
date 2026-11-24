"""FO_AD_02: real source records and owner engines, no fabricated KPI evidence."""
import hashlib
import re
from datetime import timedelta
from odoo import fields, models
from odoo.exceptions import AccessError, UserError

NAMESPACE = '__fleetone_ad02__'
ROLES = (
    'base.group_system', 'queryone.group_queryone_admin',
    'queryone.group_queryone_operator', 'fleetone_base.group_fleetone_manager',
    'fleetone_driver.group_driver_manager', 'fleetone_repair.group_fleetone_repair_manager',
    'hr.group_hr_user', 'fleetone_pm.group_fleetone_pm_manager',
    'fleetone_reporting.group_fleetone_reporting_manager',
    'fleetone_alerts.group_fleetone_alerts_manager',
    'fleetone_dashboard.group_fleetone_dashboard_manager',
)


class CommandCenterRegistry(models.AbstractModel):
    _inherit = 'queryone.handler.registry'

    def _get_handlers(self):
        result = super()._get_handlers()
        result['fleetone.ads.command_center'] = {
            'model': 'fleetone.ads.command.center',
            'method': '_queryone_handler_build', 'reset_safe': False,
        }
        return result


class Dataset:
    """Company/batch identities make repeat execution reuse owned sources."""
    def __init__(self, env, batch):
        self.env, self.batch = env, batch
        self.provenance = []

    def identity(self, key):
        return 'c%s_%s_%s' % (self.env.company.id, self.batch.lower(), key)

    def code(self, key):
        token = '%s:%s:%s' % (self.env.company.id, self.batch, key)
        return 'AD02-' + hashlib.sha256(token.encode()).hexdigest()[:12].upper()

    def unit_id(self, index):
        # 12 characters; include the vehicle ordinal to separate this batch's units.
        return 'AD' + self.code('UNIT_BATCH')[5:13] + '%02d' % index

    def get(self, key, model, values, after=None):
        name = self.identity(key)
        record = self.env.ref(NAMESPACE + '.' + name, raise_if_not_found=False)
        ownership = 'reused'
        if record:
            if record._name != model or not record.exists():
                raise UserError('Identitas data tidak cocok: ' + name)
            record.check_access('read')
            if 'company_id' in record._fields and record.company_id and record.company_id != self.env.company:
                raise AccessError('Company record tidak cocok: ' + name)
        else:
            if len(self.provenance) >= 100:
                raise UserError('Dataset melebihi batas 100 record utama.')
            record = self.env[model].create(values)
            self.env['ir.model.data'].create({
                'module': NAMESPACE, 'name': name, 'model': model,
                'res_id': record.id, 'noupdate': True,
            })
            ownership = 'created'
            if after:
                after(record)
        self.provenance.append({'model_name': model, 'res_id': record.id,
                                'external_key': name, 'ownership_type': ownership})
        return record

    def company(self, values):
        return dict(values, company_id=self.env.company.id)


class CommandCenterService(models.AbstractModel):
    _name = 'fleetone.ads.command.center'
    _description = 'FleetOne Ads Command Center Dataset Service'

    def _preflight(self, parameters, max_rows):
        if self.env['queryone.policy.service']._environment() not in ('development', 'test', 'demo'):
            raise UserError('Dataset iklan hanya untuk Development/Test/Demo.')
        missing = [role for role in ROLES if not self.env.user.has_group(role)]
        if missing:
            raise AccessError('Hak akses belum lengkap: ' + ', '.join(missing))
        if self.env.user.share or self.env.company not in self.env.user.company_ids:
            raise AccessError('Pilih company yang diizinkan untuk user internal.')
        if parameters.get('confirm_demo') != 'DEMO':
            raise UserError('Isi parameter confirm_demo dengan DEMO pada database demo.')
        batch = str(parameters.get('batch') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9_]{1,24}', batch):
            raise UserError('Batch wajib 1–24 huruf/angka/underscore.')
        if max_rows < 500:
            raise UserError('Row limit efektif minimal 500 untuk source dan evidence owner engine.')
        workspaces = self.env['fleetone.dashboard.workspace'].search([
            ('code', 'in', ['EXECUTIVE', 'OPERATIONS']), ('state', '=', 'active'),
            '|', ('company_id', '=', False), ('company_id', '=', self.env.company.id),
        ])
        if set(workspaces.mapped('code')) != {'EXECUTIVE', 'OPERATIONS'}:
            raise UserError('Workspace EXECUTIVE/OPERATIONS aktif belum lengkap. Periksa Dashboard Governance.')
        if len(workspaces) != 2:
            raise UserError('Workspace ambigu: pilih/perbaiki scope company sebelum menyiapkan dataset.')
        reports = {}
        for code in ('unit_overview', 'driver_overview', 'cost_analytics'):
            report = self.env['fleetone.reporting.report'].search([
                ('code', '=', code), ('state', '=', 'active'),
                '|', ('company_id', '=', False), ('company_id', '=', self.env.company.id),
            ], limit=2)
            if len(report) != 1:
                raise UserError('Report aktif hilang/ambigu: ' + code)
            reports[code] = report
        if not self.env['fleet.vehicle.state'].search_count([('fleetone_stage_code', '=', 'registered')]):
            raise UserError('Stage kendaraan Registered belum dipetakan.')
        return batch, workspaces, reports

    def _onboard(self, vehicle):
        stage = self.env['fleet.vehicle.state'].search([('fleetone_stage_code', '=', 'registered')], limit=1)
        Wizard = self.env['fleetone.vehicle.governance.wizard']
        Wizard.create({'vehicle_id': vehicle.id, 'operation': 'stage',
                       'target_state_id': stage.id, 'correction': True,
                       'reason': 'Onboarding dataset iklan FO_AD_02',
                       'reference': 'FO_AD_02', 'confirmed': True}).action_confirm()
        Wizard.create({'vehicle_id': vehicle.id, 'operation': 'lifecycle',
                       'target_lifecycle': 'active', 'reason': 'Unit demo aktif',
                       'confirmed': True}).action_confirm()

    def _queryone_handler_build(self, *, parameters, preview, max_rows):
        env = self.with_context(allowed_company_ids=[self.env.company.id],
                                tz='Asia/Makassar', mail_notify_force_send=False,
                                mail_create_nosubscribe=True, tracking_disable=True).env
        service = self.with_env(env)
        batch, workspaces, reports = service._preflight(parameters, max_rows)
        if preview:
            return {'affected_rows': 0, 'row_count': 1,
                    'columns': [{'name': 'company_id'}, {'name': 'batch'}, {'name': 'plan'}],
                    'rows': [[env.company.id, batch, '8 unit; 4 driver; 1 mechanic; 3 RO + labor/history; 2 PM; FleetOne alerts; 3 report runs; 2 dashboard refresh']],
                    'message': 'Preflight lulus; preview tidak menulis data. Workflow runtime diperiksa saat Execute.'}
        env.cr.execute('SELECT pg_advisory_xact_lock(hashtext(%s), %s)', ('fleetone.ads.command_center', env.company.id))
        with env.cr.savepoint():
            return service._build(batch, workspaces, reports)

    def _build(self, batch, workspaces, reports):
        env = self.env
        d = Dataset(env, batch)
        today, now = fields.Date.context_today(self), fields.Datetime.now()
        brand = d.get('brand', 'fleet.vehicle.model.brand', {'name': 'Nusantara Demo Mobility'})
        vehicle_model = d.get('model', 'fleet.vehicle.model', {'name': 'Logistics 500 Demo', 'brand_id': brand.id})
        vehicles = env['fleet.vehicle']
        for index in range(1, 9):
            vehicle = d.get('vehicle_%s' % index, 'fleet.vehicle', d.company({
                'model_id': vehicle_model.id, 'fleetone_unit_id': d.unit_id(index),
                'license_plate': 'DEMO ' + d.code('PLATE%s' % index)[5:13],
                'odometer_unit': 'kilometers',
            }), after=self._onboard)
            vehicles |= vehicle
        drivers = env['fleetone.driver']
        for index, name in enumerate(('Surya Pratama', 'Wayan Aditya', 'Kadek Mahendra', 'Made Wirawan', 'Budi Mekanik'), 1):
            employee = d.get('employee_%s' % index, 'hr.employee', d.company({'name': name + ' — Demo ' + batch}))
            partner = d.get('contact_%s' % index, 'res.partner', d.company({'name': name + ' — Demo ' + batch}))
            profile = d.get('driver_%s' % index, 'fleetone.driver', d.company({
                'name': name + ' — Demo ' + batch, 'code': d.code('DR%s' % index),
                'employee_id': employee.id, 'partner_id': partner.id,
                'is_driver': index <= 4, 'is_mechanic': index == 5,
                'ro_billing_rate': 175000 if index == 5 else 0,
            }), after=lambda record: record.action_activate())
            if index <= 4:
                drivers |= profile
            else:
                mechanic = profile
        if any(not driver.operational_eligible for driver in drivers):
            raise UserError('Driver demo belum eligible; record yang diubah manual tidak diaktifkan ulang otomatis.')
        location = d.get('workshop', 'fleetone.location', d.company({
            'name': 'Bengkel Internal Demo ' + batch, 'code': d.code('LOC'),
            'location_type': 'workshop', 'is_workshop': True,
        }))
        repair_code = d.get('repair_code', 'fleetone.pm.repair.code', d.company({
            'name': 'Pemeriksaan dan Perawatan Armada Demo', 'code': d.code('RC'),
        }))
        orders = env['fleetone.repair.order']
        for index, vehicle in enumerate(vehicles[:3], 1):
            order = d.get('ro_%s' % index, 'fleetone.repair.order', d.company({
                'vehicle_id': vehicle.id, 'repair_type': 'inside', 'location_id': location.id,
                'open_date': now - timedelta(days=6 + index),
                'scheduled_date': now - timedelta(days=4),
                'estimated_completion_date': now - timedelta(days=1),
            }))
            job = d.get('job_%s' % index, 'fleetone.repair.job', {
                'repair_order_id': order.id, 'repair_code_id': repair_code.id,
                'repair_type': 'inside', 'repair_location_id': location.id,
            })
            d.get('labor_%s' % index, 'fleetone.repair.labor', {
                'repair_order_id': order.id, 'job_id': job.id,
                'work_type': 'employee', 'mechanic_id': mechanic.id,
                'hours': float(index + 2), 'rate': 175000,
                'work_date': today, 'note': 'Pekerjaan demo FO_AD_02; biaya belum merupakan invoice pelanggan.',
            })
            orders |= order
        history = env['fleetone.maintenance.history'].sync_from_repair_orders(orders)
        if sum(history.mapped('total_amount')) <= 0:
            raise UserError('Biaya RO belum masuk Maintenance History; seluruh dataset di-rollback.')
        for index, vehicle in enumerate(vehicles[3:5], 1):
            pm = d.get('pm_%s' % index, 'fleetone.vehicle.pm.schedule', d.company({
                'vehicle_id': vehicle.id, 'repair_code_id': repair_code.id,
                'repair_code': repair_code.code, 'interval_days': 30,
                'history_confirmed': True, 'last_service_date': today - timedelta(days=35 + index),
                'responsible_user_id': False,
            }))
            if pm.state == 'draft':
                raise UserError('PM source dibuat Draft. Perlu kontrak aktivasi owner; rollback tanpa melewati state.')
        rule = d.get('repair_alert_rule', 'fleetone.alert.rule', d.company({
            'name': 'FO_AD_02 — Repair Triage — ' + batch,
            'code': d.code('ALERT'), 'source_type': 'repair_order',
            'stale_hours': 48, 'default_severity': 'warning', 'channel_ids': [(6, 0, [])],
            'responsible_user_id': False,
            'description': 'Demo FO_AD_02; evaluasi company; tanpa channel pengiriman.',
        }))
        env['fleetone.alert.run.rules.wizard'].create({
            'company_id': env.company.id, 'rule_ids': [(6, 0, rule.ids)], 'notify': False,
        }).action_run()
        if rule.last_run_state != 'done':
            raise UserError('Evaluasi rule belum Done: ' + (rule.last_run_message or ''))
        events = env['fleetone.alert.event'].search([('rule_id', '=', rule.id), ('company_id', '=', env.company.id), ('state', 'in', ['open', 'acknowledged'])])
        if not events:
            raise UserError('Rule selesai tetapi tidak menghasilkan Alert Event terbuka; rollback.')
        for code, report in reports.items():
            run = d.get('report_' + code, 'fleetone.reporting.run', {
                'report_id': report.id, 'company_id': env.company.id,
                'date_from': today.replace(day=1), 'date_to': today,
                'vehicle_ids': [(6, 0, vehicles.ids)], 'driver_ids': [(6, 0, drivers.ids)],
                'repair_state_scope': 'active', 'repair_date_basis': 'open_date',
                'notes': 'FO_AD_02 ' + batch,
            }, after=lambda record: record.action_execute())
            if run.state != 'done':
                raise UserError('Report belum Done: ' + run.display_name + ': ' + (run.error_message or ''))
        # Refresh through owner engines; dates/snapshot values are never fabricated.
        for workspace in workspaces:
            workspace._refresh_workspace(env.company, period='mtd', persist_snapshot=True)
        rows = [['company_id', env.company.id], ['batch', batch],
                ['owned_units', len(vehicles)], ['eligible_drivers', len(drivers)],
                ['open_repair_orders', len(orders)],
                ['maintenance_history_cost', sum(history.mapped('total_amount'))],
                ['open_events_for_rule', len(events)],
                ['critical_events_for_rule', len(events.filtered(lambda e: e.severity == 'critical'))],
                ['report_runs', 3], ['dashboard_workspaces_refreshed', len(workspaces)]]
        return {'affected_rows': len(d.provenance), 'row_count': len(rows),
                'columns': [{'name': 'metric'}, {'name': 'value'}], 'rows': rows,
                'provenance': d.provenance,
                'message': 'Dataset FO_AD_02 selesai. KPI mencakup seluruh company. Inventory/Tracker/Insurance opsional tidak dibuat. Tidak ada pengiriman alert eksternal.'}
