"""Bounded QueryOne orchestration. This addon creates source data, never fake alerts."""
import json
import re
from ast import literal_eval
from odoo import models
from odoo.exceptions import AccessError, UserError
from ..recipes import PROFILES
from ..recipes.context import RecipeContext, MODULE


class PresentationService(models.AbstractModel):
    _name = 'fleetone.presentation.service'
    _description = 'FleetOne Source-backed QueryOne Presentation Recipes'

    def _guard(self):
        # Deliberately no sudo here. QueryOne policy remains an independent gate.
        for group in ('base.group_system', 'queryone.group_queryone_admin',
                      'queryone.group_queryone_operator', 'fleetone_alertone_bridge.group_bridge_manager'):
            if not self.env.user.has_group(group):
                raise AccessError('Perlu hak akses: ' + group)
        if self.env['queryone.policy.service']._environment() not in ('development', 'test', 'demo'):
            raise UserError('Paket presentasi hanya berjalan pada environment Development, Test atau Demo.')
        if self.env.user.share or self.env.company not in self.env.user.company_ids:
            raise AccessError('Pilih company yang diizinkan untuk user internal ini.')

    def _queryone_handler_foundation(self, **kwargs):
        return self._execute_recipe('foundation', **kwargs)

    def _queryone_handler_legal(self, **kwargs):
        return self._execute_recipe('legal', **kwargs)

    def _queryone_handler_fluid(self, **kwargs):
        return self._execute_recipe('fluid', **kwargs)

    def _queryone_handler_maintenance(self, **kwargs):
        return self._execute_recipe('maintenance', **kwargs)

    def _queryone_handler_inspections(self, **kwargs):
        return self._execute_recipe('inspections', **kwargs)

    def _queryone_handler_commercial(self, **kwargs):
        return self._execute_recipe('commercial', **kwargs)

    def _queryone_handler_tires(self, **kwargs):
        return self._execute_recipe('tires', **kwargs)

    def _queryone_handler_operations(self, **kwargs):
        return self._execute_recipe('operations', **kwargs)

    def _execute_recipe(self, profile, *, parameters, preview, max_rows):
        self._guard()
        batch = str(parameters.get('batch') or 'KLIEN01').strip().upper()
        if not re.fullmatch(r'[A-Z][A-Z0-9]{0,11}', batch):
            raise UserError('Batch harus 1–12 huruf/angka, diawali huruf, contoh KLIEN01.')
        if int(max_rows) < 100:
            raise UserError('Gunakan Row Limit minimal 100 untuk satu profil presentasi.')
        role_sets = {'foundation': (),
         'legal': ('fleetone_license_cert.group_license_cert_officer',
                   'fleetone_license.group_vehicle_license_officer'),
         'fluid': ('fleetone_fluid.group_fleetone_fluid_manager',),
         'maintenance': ('fleetone_pm.group_fleetone_pm_manager',),
         'inspections': ('fleetone_trip.group_fleetone_trip_manager',
                         'fleetone_tickler.group_fleetone_tickler_manager',
                         'fleetone_pm.group_fleetone_pm_user'),
         'commercial': ('fleetone_insurance.group_fleetone_insurance_manager',
                        'fleetone_contract.group_fleetone_contract_manager'),
         'operations': ('fleetone_trip.group_fleetone_trip_user',
                        'fleetone_tickler.group_fleetone_tickler_user',
                        'fleetone_pm.group_fleetone_pm_user',
                        'fleetone_repair.group_fleetone_repair_user',
                        'fleetone_tool_inventory.group_tool_inventory_user',
                        'fleetone_compliance.group_fleetone_compliance_manager',
                        'fleetone_payroll_time.group_fleetone_payroll_time_user',
                        'fleetone_tracker.group_fleetone_tracker_manager'),
         'tires': ('fleetone_tire.group_fleetone_tire_manager',)}
        required_roles = ('fleetone_base.group_fleetone_manager', 'fleetone_driver.group_driver_manager', 'fleetone_meter.group_fleetone_meter_manager') + role_sets[profile]
        missing = [role for role in required_roles if not self.env.user.has_group(role)]
        if missing:
            raise AccessError('Tambahkan hak akses user sebelum Execute: ' + ', '.join(missing))
        if preview:
            return {'message': 'Preflight hak akses dan environment lulus. Preview tidak membuat data; '
                    'validasi transaksi dan kandidat alert dilakukan saat Execute, dengan rollback jika gagal.',
                'affected_rows': 0, 'row_count': 1, 'columns': [{'name': 'profile'}, {'name': 'batch'}, {'name': 'company_id'}],
                'rows': [[profile, batch, self.env.company.id]], 'provenance': []}
        # Serialise company presentation runs so XML IDs / bindings cannot race.
        self.env.cr.execute('SELECT pg_advisory_xact_lock(hashtext(%s), %s)',
                            ('fleetone.presentation', self.env.company.id))
        c = RecipeContext(self.with_context(allowed_company_ids=[self.env.company.id], tz='Asia/Makassar').env, batch, max_rows)
        with self.env.cr.savepoint():
            PROFILES[profile][1](c)
            for code, (records, settings) in sorted(c.conditions.items()):
                if not records:
                    raise UserError('Tidak ada sumber kondisi: ' + code)
                binding = self._prepare_binding(c, code, records, settings)
                # Preview owner decisions before activating; a source/config error
                # stops this profile instead of silently dropping a reminder.
                preview_action = binding.action_preview()
                preview_run = self.env['fleetone.alertone.run'].browse(preview_action['res_id'])
                if preview_run.state != 'done' or preview_run.error_count or not preview_run.candidate_count:
                    raise UserError('%s: Preview tidak menghasilkan kandidat bersih. %s' % (code, preview_run.message or ''))
                if binding.state != 'active':
                    binding.action_activate()
                live_action = binding.action_run_now()
                run = self.env['fleetone.alertone.run'].browse(live_action['res_id'])
                if run.state != 'done' or run.error_count:
                    raise UserError('%s: Evaluasi reminder gagal. Periksa odoo.log; profil ini dibatalkan.' % code)
                episodes = self.env['fleetone.alertone.episode'].search([
                    ('binding_id', '=', binding.id), ('source_res_id', 'in', records.ids), ('state', '=', 'open')])
                alerts = episodes.mapped('current_alert_id').filtered(lambda a: a.state not in ('resolved', 'abandoned'))
                if not alerts:
                    raise UserError('%s: Tidak ada alert terbuka. Bila sebelumnya ditutup manual, '
                                    'gunakan Reopen melalui AlertOne; data tidak diduplikasi.' % code)
                deliveries = alerts.mapped('delivery_ids')
                c.rows.append([code, records._name, ','.join(map(str, records.ids)),
                    len(alerts), ','.join(sorted(set(alerts.mapped('severity_code')))),
                    len(deliveries.filtered(lambda d: d.state == 'delivered')),
                    len(deliveries.filtered(lambda d: d.state == 'failed'))])
            c.env.flush_all()
        return {
            'affected_rows': sum(item['ownership_type'] == 'created' for item in c.provenance),
            'row_count': len(c.rows), 'truncated': False,
            'columns': [{'name': k} for k in ('reminder', 'source_model', 'source_ids', 'open_alerts', 'severity', 'delivered', 'failed_delivery')],
            'rows': c.rows, 'provenance': c.provenance,
            'message': '%s selesai. %s kondisi diperiksa. Buka Home → AlertOne → My Alerts, company %s. '
                       'Popup bergantung setting dan sesi browser; email tidak diaktifkan paket ini.'
                       % (PROFILES[profile][0], len(c.rows), self.env.company.display_name),
        }

    def _prepare_binding(self, c, code, records, settings):
        Binding = c.env['fleetone.alertone.binding']
        catalogue = c.env['fleetone.alertone.catalogue'].search([('code', '=', code)], limit=1)
        if not catalogue or catalogue.source_model != records._name:
            raise UserError('Kontrak katalog tidak cocok: ' + code)
        name = 'c%s_binding_%s' % (c.env.company.id, code.replace('-', '_').lower())
        xmlid = MODULE + '.' + name
        binding = c.env.ref(xmlid, raise_if_not_found=False)
        conflict = Binding.search([('company_id', '=', c.env.company.id), ('catalogue_id', '=', catalogue.id)], limit=1)
        if conflict and conflict != binding:
            raise UserError('%s sudah mempunyai binding di company ini. Paket tidak menimpa konfigurasi Anda. '
                            'Gunakan company development khusus presentasi tanpa binding tersebut.' % code)
        values = {
            'name': 'Presentasi — ' + catalogue.name, 'catalogue_id': catalogue.id,
            'company_id': c.env.company.id, 'timezone': 'Asia/Makassar',
            'evaluator_id': c.env.user.id, 'assigned_user_id': c.env.user.id,
            'recipient_user_ids': [(6, 0, c.env.user.ids)],
            'channel_ids': [(6, 0, [c.env.ref('alertone.channel_in_app').id, c.env.ref('alertone.channel_popup').id])],
            'selector_domain': repr([('id', 'in', records.ids)]),
            'lead_days': 30, 'soon_days': 7, 'sla_hours': 24, 'evaluation_minutes': 15,
            'external_reminder_reviewed': True,
            'overlap_note': 'Sumber dibatasi ID fixture milik paket presentasi. Reminder native tetap dipertahankan.',
            **settings,
        }
        if binding:
            binding.check_access('write')
            if binding._name != Binding._name or binding.company_id != c.env.company:
                raise UserError('Identitas binding presentasi tidak sesuai.')
            old_domain = literal_eval(binding.selector_domain or '[]')
            if len(old_domain) != 1 or old_domain[0][:2] != ('id', 'in'):
                # literal_eval may preserve lists from a manually edited domain.
                if len(old_domain) != 1 or list(old_domain[0][:2]) != ['id', 'in']:
                    raise UserError('Scope binding presentasi telah diubah manual: ' + code)
            all_ids = sorted(set(old_domain[0][2]) | set(records.ids))
            values['selector_domain'] = repr([('id', 'in', all_ids)])
            # Multiple batches have distinct license/repair masters. The ID scope
            # remains exact; typed filters must include both batches' masters.
            for key in ('license_type_ids', 'repair_code_ids'):
                if key in values:
                    values[key] = [(6, 0, sorted(set(binding[key].ids) | set(values[key][0][2])))]
            # Preserve manual recipient/channel/threshold choices on repeat.
            # Only fixture identity scope may expand for a new owned batch.
            values = {key: value for key, value in values.items()
                      if key in ('selector_domain', 'license_type_ids', 'repair_code_ids')}
            if binding.state == 'active':
                binding.action_pause()
            binding.write(values)
        else:
            binding = Binding.create(values)
            c.env['ir.model.data'].create({'module': MODULE, 'name': name,
                'model': Binding._name, 'res_id': binding.id, 'noupdate': True})
        binding.action_validate()
        if binding.state != 'validated':
            raise UserError('%s: %s' % (code, binding.validation_message or 'Validasi binding gagal.'))
        return binding
