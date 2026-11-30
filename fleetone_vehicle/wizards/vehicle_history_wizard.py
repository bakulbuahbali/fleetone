from odoo import fields, models, _
from odoo.exceptions import ValidationError
from ..models.vehicle_governance import history_context


class VehicleHistoryWizard(models.TransientModel):
    _name = 'fleetone.vehicle.history.wizard'
    _description = 'Pencatatan/Koreksi Histori Driver Lama'

    vehicle_id = fields.Many2one('fleet.vehicle', readonly=True, required=True)
    log_id = fields.Many2one('fleet.vehicle.assignation.log', string='Histori yang Dikoreksi (kosong untuk baru)', domain="[('vehicle_id','=',vehicle_id)]")
    driver_id = fields.Many2one('res.partner', required=True, string='Driver Contact')
    date_start = fields.Date(required=True, string='Tanggal Mulai')
    date_end = fields.Date(required=True, string='Tanggal Akhir')
    reason = fields.Text(required=True, string='Alasan dan Referensi Bukti')

    def action_confirm(self):
        self.ensure_one()
        vehicle = self.vehicle_id
        vehicle.check_access('write')
        vehicle._fleetone_vehicle_require_manager()
        vehicle._fleetone_require_not_sold()
        if not (self.reason or '').strip():
            raise ValidationError(_('Alasan wajib diisi.'))
        if self.log_id and self.log_id.vehicle_id != vehicle:
            raise ValidationError(_('Histori yang dipilih bukan milik kendaraan ini.'))
        if self.log_id and not self.log_id.date_end:
            raise ValidationError(_('Periode terbuka dikendalikan Current Driver. Tutup melalui pergantian driver, bukan koreksi histori lama.'))
        values = {'vehicle_id': vehicle.id, 'driver_id': self.driver_id.id,
                  'date_start': self.date_start, 'date_end': self.date_end,
                  'fleetone_entry_source': 'legacy', 'fleetone_correction_reason': self.reason.strip()}
        Log = self.env['fleet.vehicle.assignation.log'].with_context(**history_context())
        old = self.log_id.read(['driver_id', 'date_start', 'date_end']) if self.log_id else []
        with self.env.cr.savepoint():
            if self.log_id:
                log = self.log_id.with_context(**history_context())
                log.write(values)
            else:
                log = Log.create(values)
            vehicle.message_post(body=_('Histori driver lama dicatat/dikoreksi. Alasan: %s') % self.reason)
            vehicle._log_security_event(name='Native Driver History Correction', event_type='config_change', severity='high',
                                       summary=self.reason, old_values={'history': str(old)},
                                       new_values={'log_id': log.id, 'driver_id': self.driver_id.id,
                                                   'start': str(self.date_start), 'end': str(self.date_end)})
        return {'type': 'ir.actions.act_window_close'}


