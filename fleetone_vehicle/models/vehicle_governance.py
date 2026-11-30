"""FO-001..004: authoritative identity, lifecycle, stage and native history guards."""
from psycopg2 import IntegrityError
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .governance_policy import STAGES, plate_key, transition_allowed

_GOVERNANCE_TOKEN = object()
_HISTORY_TOKEN = object()
_INDEX = 'fleetone_vehicle_plate_company_normalized_uniq'
_KEY_SQL = "upper(regexp_replace(coalesce(license_plate, ''), '[[:space:]]+', '', 'g'))"



def _sold_business_fields(vals, model_fields):
    """Separate read-time cache assignments from persistent business changes.

    Nonstored, readonly computed fields without an inverse cannot change the
    vehicle master. Native Fleet computes contract reminders through assignment
    during list reads, which passes through write(). Never exempt writable,
    stored, inverse-enabled, or unknown fields.
    """
    business = set()
    for name in vals:
        if name.startswith('message_') or name in ('activity_ids', 'activity_state'):
            continue
        field = model_fields.get(name)
        if (field and field.compute and not field.store
                and field.readonly and not field.inverse):
            continue
        business.add(name)
    return business


def history_context():
    return {'_fleetone_native_history_token': _HISTORY_TOKEN}


class FleetVehicleState(models.Model):
    _inherit = 'fleet.vehicle.state'

    fleetone_stage_code = fields.Selection(STAGES, string='FleetOne Stage Code', copy=False)

    def init(self):
        # One-time migration of known native XML identities, then exact legacy names.
        # The runtime transition engine uses the stored code, never translated names.
        known = {'new_request': 'new_request', 'to_order': 'to_order',
                 'registered': 'registered', 'downgraded': 'downgraded',
                 'ordered': 'ordered', 'reserve': 'reserve', 'waiting_list': 'waiting_list'}
        for suffix, code in known.items():
            self.env.cr.execute('''UPDATE fleet_vehicle_state s SET fleetone_stage_code=%s
                FROM ir_model_data d WHERE d.module='fleet' AND d.name=%s
                AND d.model='fleet.vehicle.state' AND d.res_id=s.id
                AND s.fleetone_stage_code IS NULL''', [code, 'fleet_vehicle_state_' + suffix])
        aliases = {'new request': 'new_request', 'to order': 'to_order', 'ordered': 'ordered',
                   'registered': 'registered', 'register': 'registered', 'downgraded': 'downgraded',
                   'reserve': 'reserve', 'waiting list': 'waiting_list'}
        # name is translated JSONB in Odoo 19; use en_US only, no fuzzy matching.
        for label, code in aliases.items():
            self.env.cr.execute('''UPDATE fleet_vehicle_state SET fleetone_stage_code=%s
                WHERE fleetone_stage_code IS NULL AND lower(name->>'en_US')=%s''', [code, label])

        self.invalidate_model(['fleetone_stage_code'])

    @api.model_create_multi
    def create(self, vals_list):
        if any(v.get('fleetone_stage_code') for v in vals_list) and not self.env.user.has_group('base.group_system'):
            raise AccessError(_('Hanya administrator dapat menetapkan Stage Code.'))
        return super().create(vals_list)

    def write(self, vals):
        if 'fleetone_stage_code' in vals and not self.env.user.has_group('base.group_system'):
            raise AccessError(_('Hanya administrator dapat mengubah pemetaan Stage Code.'))
        if 'fleetone_stage_code' in vals:
            used = self.env['fleet.vehicle'].sudo().with_context(active_test=False).search_count([('state_id', 'in', self.ids)])
            if used and any(s.fleetone_stage_code and s.fleetone_stage_code != vals['fleetone_stage_code'] for s in self):
                raise UserError(_('Kode tahap yang sudah digunakan tidak boleh diganti. Buat pemetaan baru melalui migrasi terkontrol.'))
        return super().write(vals)

    def unlink(self):
        if self.env['fleet.vehicle'].sudo().with_context(active_test=False).search_count([('state_id', 'in', self.ids)]):
            raise UserError(_('Tahap yang sudah digunakan kendaraan tidak boleh dihapus.'))
        return super().unlink()


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    fleetone_sold = fields.Boolean(compute='_compute_fleetone_sold')
    fleetone_sale_reference = fields.Char(string='Referensi Penjualan', readonly=True, copy=False)
    fleetone_sale_date = fields.Date(string='Tanggal Penjualan', readonly=True, copy=False)
    fleetone_sale_buyer_id = fields.Many2one('res.partner', string='Pembeli', readonly=True, copy=False)

    @api.depends('fleetone_vehicle_lifecycle_state')
    def _compute_fleetone_sold(self):
        for vehicle in self:
            vehicle.fleetone_sold = vehicle.fleetone_vehicle_lifecycle_state == 'sold'

    def init(self):
        self.env.cr.execute('SELECT to_regclass(%s)', [_INDEX])
        if not self.env.cr.fetchone()[0]:
            self.env.cr.execute(f'''SELECT coalesce(company_id,0), {_KEY_SQL}, array_agg(id)
                FROM fleet_vehicle WHERE {_KEY_SQL} <> ''
                GROUP BY coalesce(company_id,0), {_KEY_SQL} HAVING count(*)>1 LIMIT 20''')
            duplicates = self.env.cr.fetchall()
            if duplicates:
                raise UserError(_('Upgrade dihentikan: nomor polisi duplikat. Periksa preflight dan selesaikan data dahulu. ID: %s') % str(duplicates))
            self.env.cr.execute(f'''CREATE UNIQUE INDEX {_INDEX} ON fleet_vehicle
                ((coalesce(company_id,0)), ({_KEY_SQL})) WHERE {_KEY_SQL} <> '' ''')

    def _fleetone_lock_identity(self):
        ids = sorted(self.ids)
        if ids:
            self.env.cr.execute('SELECT id FROM fleet_vehicle WHERE id IN %s ORDER BY id FOR UPDATE', [tuple(ids)])
            self.invalidate_recordset(['fleetone_vehicle_lifecycle_state', 'state_id', 'license_plate'])
        return True

    def _fleetone_require_not_sold(self):
        self._fleetone_lock_identity()
        if any(v.fleetone_vehicle_lifecycle_state == 'sold' for v in self):
            raise UserError(_('Kendaraan SOLD terkunci dan tidak dapat digunakan untuk operasi baru.'))
        return True

    def _fleetone_check_plate(self):
        self.flush_recordset(['license_plate', 'company_id'])
        for vehicle in self:
            if not plate_key(vehicle.license_plate):
                continue
            self.env.cr.execute(f'''SELECT id FROM fleet_vehicle WHERE id<>%s
                AND coalesce(company_id,0)=coalesce(%s,0)
                AND {_KEY_SQL}=(SELECT {_KEY_SQL} FROM fleet_vehicle WHERE id=%s) LIMIT 1''',
                [vehicle.id, vehicle.company_id.id or None, vehicle.id])
            if self.env.cr.fetchone():
                raise ValidationError(_('Nomor polisi sudah digunakan kendaraan lain pada company ini.'))

    @api.model_create_multi
    def create(self, vals_list):
        defaults = self.default_get(['fleetone_vehicle_lifecycle_state', 'state_id'])
        for vals in vals_list:
            if vals.get('fleetone_vehicle_lifecycle_state', defaults.get('fleetone_vehicle_lifecycle_state', 'draft')) != 'draft':
                raise ValidationError(_('Kendaraan baru harus Draft; gunakan wizard lifecycle setelah disimpan.'))
            if any(vals.get(f) or self.env.context.get('default_' + f) for f in ('fleetone_sale_reference', 'fleetone_sale_date', 'fleetone_sale_buyer_id')):
                raise AccessError(_('Bukti penjualan hanya diisi melalui Mark Sold.'))
            state = self.env['fleet.vehicle.state'].browse(vals.get('state_id') or defaults.get('state_id'))
            if state and state.fleetone_stage_code != 'new_request':
                raise ValidationError(_('Buat kendaraan pada New Request; gunakan wizard onboarding untuk kendaraan lama.'))
        try:
            with self.env.cr.savepoint():
                records = super().create(vals_list)
                records._fleetone_check_plate()
                return records
        except IntegrityError as exc:
            if exc.diag.constraint_name == _INDEX:
                raise ValidationError(_('Nomor polisi sudah digunakan kendaraan lain pada company ini.')) from exc
            raise

    def write(self, vals):
        self._fleetone_lock_identity()
        trusted = self.env.context.get('_fleetone_governance_token') is _GOVERNANCE_TOKEN
        business = _sold_business_fields(vals, self._fields)
        if business and any(v.fleetone_vehicle_lifecycle_state == 'sold' for v in self):
            raise UserError(_('Data kendaraan SOLD terkunci. Histori tetap dapat dibaca; perubahan master dan reaktivasi ditolak.'))
        if not trusted and 'fleetone_vehicle_lifecycle_state' in vals and any(v.fleetone_vehicle_lifecycle_state != vals['fleetone_vehicle_lifecycle_state'] for v in self):
            raise AccessError(_('Gunakan wizard lifecycle; penulisan langsung ditolak.'))
        if not trusted and set(vals) & {'fleetone_sale_reference', 'fleetone_sale_date', 'fleetone_sale_buyer_id'}:
            raise AccessError(_('Bukti penjualan hanya dapat diubah melalui Mark Sold.'))
        if not trusted and 'state_id' in vals and any(v.state_id.id != vals['state_id'] for v in self):
            raise AccessError(_('Gunakan wizard Ubah Tahap.'))
        if not trusted and 'license_plate' in vals:
            if any(v.license_plate and plate_key(v.license_plate) != plate_key(vals['license_plate']) for v in self):
                raise UserError(_('Gunakan wizard Ubah Nomor Polisi dan isi alasan agar histori tetap tercatat.'))
        try:
            with self.env.cr.savepoint():
                result = super(FleetVehicle, self.with_context(**history_context())).write(vals)
                if 'driver_id' in vals and not vals['driver_id']:
                    logs = self.env['fleet.vehicle.assignation.log'].sudo().search([('vehicle_id', 'in', self.ids), ('date_end', '=', False)])
                    if logs:
                        logs.with_context(**history_context()).write({'date_end': fields.Date.today()})
                if set(vals) & {'license_plate', 'company_id'}:
                    self._fleetone_check_plate()
                return result
        except IntegrityError as exc:
            if exc.diag.constraint_name == _INDEX:
                raise ValidationError(_('Nomor polisi sudah digunakan kendaraan lain pada company ini.')) from exc
            raise

    def copy(self, default=None):
        self.ensure_one()
        self._fleetone_require_not_sold()
        values = dict(default or {})
        values.setdefault('license_plate', False)
        values.setdefault('driver_id', False)
        values.setdefault('future_driver_id', False)
        values.setdefault('state_id', self.env.ref('fleet.fleet_vehicle_state_new_request').id)
        values.setdefault('fleetone_vehicle_lifecycle_state', 'draft')
        return super(FleetVehicle, self.with_context(fleetone_vehicle_master_action=False)).copy(values)

    def unlink(self):
        self._fleetone_require_not_sold()
        return super().unlink()

    def _fleetone_blockers(self, terminal=False):
        self.ensure_one()
        checks = [('fleetone.trip', 'vehicle_id', [('state', 'not in', ['completed', 'cancelled'])]),
                  ('fleetone.assignment.line', 'vehicle_id', [('state', 'in', ['planned', 'active']), ('assignment_id.state', 'not in', ['done', 'cancelled'])])]
        if terminal:
            checks += [('fleet.vehicle.assignation.log', 'vehicle_id', [('date_end', '=', False)]),
                       ('fleetone.driver.assignment', 'vehicle_id', [('stop_datetime', '=', False)]),
                       ('fleetone.repair.order', 'vehicle_id', [('state', 'not in', ['closed', 'cancelled'])]),
                       ('fleetone.contract.vehicle', 'vehicle_id', [('active', '=', True), ('contract_id.state', 'in', ['active', 'on_hold']), '|', ('date_end', '=', False), ('date_end', '>=', fields.Date.context_today(self))]),
                       ('fleet.vehicle.log.contract', 'vehicle_id', [('state', 'in', ['open', 'futur'])])]
        found = []
        for model, field, domain in checks:
            if self.env.registry.get(model) and field in self.env[model]._fields:
                if self.env[model].sudo().with_context(active_test=False).search_count([(field, '=', self.id)] + domain):
                    found.append(model)
        return found

    def _fleetone_governance_action(self, operation, target=False):
        self.ensure_one()
        self.check_access('write')
        self._fleetone_vehicle_require_manager()
        self._fleetone_require_not_sold()
        return {'type': 'ir.actions.act_window', 'name': _('Kontrol Kendaraan'),
                'res_model': 'fleetone.vehicle.governance.wizard', 'view_mode': 'form', 'target': 'new',
                'context': {'default_vehicle_id': self.id, 'default_operation': operation, 'default_target_lifecycle': target}}

    def action_fleetone_change_stage(self):
        return self._fleetone_governance_action('stage')

    def action_fleetone_change_plate(self):
        return self._fleetone_governance_action('plate')

    def action_fleetone_put_in_service(self):
        return self._fleetone_governance_action('lifecycle', 'active')

    def action_fleetone_out_of_service(self):
        return self._fleetone_governance_action('lifecycle', 'out_of_service')

    def action_fleetone_retire(self):
        return self._fleetone_governance_action('lifecycle', 'retired')

    def action_fleetone_mark_sold(self):
        return self._fleetone_governance_action('lifecycle', 'sold')

    def action_fleetone_reactivate(self):
        return self._fleetone_governance_action('lifecycle', 'active')

    def _fleetone_vehicle_internal_write(self, values):
        values = dict(values)
        if values.get('fleetone_vehicle_lifecycle_state') == 'sold':
            self.ensure_one()
            values['fleetone_disposal_date'] = self.fleetone_sale_date
        return super()._fleetone_vehicle_internal_write(values)

    def _fleetone_vehicle_apply_transition(self, target_state, status_category, note=None):
        # All predecessor calls now require the wizard's unforgeable capability.
        if self.env.context.get('_fleetone_governance_token') is not _GOVERNANCE_TOKEN:
            raise AccessError(_('Perubahan lifecycle harus dikonfirmasi melalui wizard.'))
        return super()._fleetone_vehicle_apply_transition(target_state, status_category, note=note)

    def _fleetone_commit_governance(self, wizard):
        self.ensure_one()
        self.check_access('write')
        self._fleetone_vehicle_require_manager()
        self._fleetone_require_not_sold()
        reason = (wizard.reason or '').strip()
        if not reason:
            raise ValidationError(_('Alasan wajib diisi.'))
        source_lifecycle = self.fleetone_vehicle_lifecycle_state
        target = wizard.target_lifecycle
        source_stage = self.state_id.fleetone_stage_code
        old = {'lifecycle': source_lifecycle, 'state': self.state_id.id, 'plate': self.license_plate}
        trusted = self.with_context(_fleetone_governance_token=_GOVERNANCE_TOKEN)
        if wizard.operation == 'plate':
            if plate_key(wizard.new_plate) == plate_key(self.license_plate):
                raise ValidationError(_('Nomor polisi baru harus berbeda.'))
            trusted.write({'license_plate': (wizard.new_plate or '').strip().upper() or False})
        elif wizard.operation == 'stage':
            target_stage = wizard.target_state_id.fleetone_stage_code
            if wizard.correction and not self.env.user.has_group('base.group_system'):
                raise AccessError(_('Koreksi/onboarding tahap memerlukan administrator.'))
            if not transition_allowed(source_stage, target_stage, 'stage', wizard.correction):
                raise ValidationError(_('Transisi tahap tidak diperbolehkan atau Stage Code belum dipetakan.'))
            if target_stage in ('ordered', 'registered') or wizard.correction:
                if not (wizard.reference or '').strip():
                    raise ValidationError(_('Referensi persetujuan/penerimaan/koreksi wajib diisi.'))
            if source_lifecycle == 'active' and target_stage != 'registered':
                raise ValidationError(_('Jalankan Out of Service dahulu sebelum meninggalkan tahap Register.'))
            if target_stage in ('reserve', 'downgraded'):
                if source_lifecycle == 'active':
                    raise ValidationError(_('Jalankan Out of Service dahulu sebelum Reserve/Downgraded.'))
                if self._fleetone_blockers():
                    raise ValidationError(_('Masih ada Trip atau Assignment belum selesai.'))
            trusted.write({'state_id': wizard.target_state_id.id})
        else:
            if not transition_allowed(source_lifecycle, target):
                raise ValidationError(_('Perpindahan lifecycle dari %s ke %s tidak diperbolehkan.') % (source_lifecycle, target))
            if not wizard.confirmed:
                raise ValidationError(_('Centang konfirmasi sebelum melanjutkan.'))
            if target == 'active':
                if source_lifecycle == 'retired' and (not wizard.correction or not self.env.user.has_group('base.group_system')):
                    raise AccessError(_('Reaktivasi Retired memerlukan administrator dan konfirmasi koreksi.'))
                if self.state_id.fleetone_stage_code != 'registered':
                    raise ValidationError(_('Tahap kendaraan harus Register sebelum In Service.'))
            blockers = self._fleetone_blockers(terminal=target in ('retired', 'sold')) if target != 'active' else []
            emergency = wizard.emergency and target == 'out_of_service'
            if blockers and not emergency:
                raise ValidationError(_('Selesaikan komitmen aktif dahulu: %s') % ', '.join(blockers))
            if emergency and not (wizard.reference or '').strip():
                raise ValidationError(_('Referensi insiden wajib untuk Out of Service darurat.'))
            if target == 'sold':
                if not wizard.buyer_id or not wizard.sale_date or not (wizard.reference or '').strip():
                    raise ValidationError(_('Pembeli, tanggal, dan referensi bukti penjualan wajib diisi.'))
                wizard.buyer_id.check_access('read')
                if wizard.buyer_id.company_id and wizard.buyer_id.company_id != self.company_id:
                    raise ValidationError(_('Contact pembeli harus shared atau sesuai company kendaraan.'))
                if wizard.sale_date > fields.Date.context_today(self):
                    raise ValidationError(_('Tanggal penjualan tidak boleh di masa depan.'))
                if self.fleetone_out_of_service_date and wizard.sale_date < self.fleetone_out_of_service_date:
                    raise ValidationError(_('Tanggal penjualan tidak boleh mendahului tanggal Out of Service.'))
                trusted.write({'fleetone_sale_reference': wizard.reference.strip(),
                               'fleetone_sale_date': wizard.sale_date, 'fleetone_sale_buyer_id': wizard.buyer_id.id})
            category = {'active': 'active', 'out_of_service': 'out_of_service', 'retired': 'out_of_service', 'sold': 'sold'}[target]
            trusted._fleetone_vehicle_apply_transition(target, category, note=reason)
            if target == 'active' and source_lifecycle == 'retired':
                trusted.write({'fleetone_disposal_date': False})
            if target == 'sold':
                # Values were written before the terminal lock is established.
                pass
        self.message_post(body=_('Kontrol kendaraan: %s. Alasan: %s. Referensi: %s') % (wizard.operation, reason, wizard.reference or '-'))
        self._log_security_event(name='FleetOne Vehicle Governance', event_type='config_change', severity='high',
                                 summary=reason, old_values=old,
                                 new_values={'lifecycle': self.fleetone_vehicle_lifecycle_state, 'state': self.state_id.id,
                                             'plate': self.license_plate, 'reference': wizard.reference or '', 'emergency': bool(wizard.emergency)})
        return True

    def create_driver_history(self, vals):
        self._fleetone_require_not_sold()
        self.env['fleet.vehicle.assignation.log'].flush_model()
        for vehicle in self:
            open_logs = self.env['fleet.vehicle.assignation.log'].sudo().search([
                ('vehicle_id', '=', vehicle.id), ('date_end', '=', False)])
            if open_logs:
                open_logs.with_context(**history_context()).write({'date_end': fields.Date.today()})
        return super(FleetVehicle, self.with_context(**history_context())).create_driver_history(vals)

    def action_accept_driver_change(self):
        self._fleetone_require_not_sold()
        return super(FleetVehicle, self.with_context(**history_context())).action_accept_driver_change()


