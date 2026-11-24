
"""Native history is a dated legacy log, never a second FleetOne assignment engine."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .vehicle_governance import _HISTORY_TOKEN, history_context


class VehicleAssignationLog(models.Model):
    _inherit = 'fleet.vehicle.assignation.log'

    fleetone_entry_source = fields.Selection([('automatic', 'Pergantian Driver Otomatis'), ('legacy', 'Histori Lama / Koreksi')],
                                             string='Sumber Histori', readonly=True, copy=False)
    fleetone_correction_reason = fields.Text(string='Alasan / Bukti', readonly=True)

    def _require_history_capability(self):
        if self.env.context.get('_fleetone_native_history_token') is not _HISTORY_TOKEN:
            raise AccessError(_('Histori driver tidak diedit langsung. Gunakan Pencatatan/Koreksi Histori oleh Manager.'))

    def _validate_history(self):
        for log in self:
            if not log.date_start:
                raise ValidationError(_('Tanggal mulai histori wajib diisi.'))
            if log.date_end and log.date_end < log.date_start:
                raise ValidationError(_('Tanggal akhir tidak boleh sebelum tanggal mulai.'))
            partner = log.driver_id
            if log.vehicle_id.fleetone_unit_id and self.env.registry.get('fleetone.driver'):
                profiles = self.env['fleetone.driver'].sudo().with_context(active_test=False).search_count([
                    ('partner_id', '=', partner.id), ('company_id', '=', log.vehicle_id.company_id.id)])
                if profiles != 1:
                    raise ValidationError(_('Contact histori harus terhubung ke satu Driver FleetOne pada company kendaraan.'))
            if partner.company_id and partner.company_id != log.vehicle_id.company_id:
                raise ValidationError(_('Contact driver dan kendaraan harus sesuai company.'))
            if 'driver_employee_id' in log._fields and log.driver_employee_id:
                employee = log.driver_employee_id
                if employee.company_id != log.vehicle_id.company_id or employee.work_contact_id != partner:
                    raise ValidationError(_('Employee harus satu company dan work contact-nya sesuai Driver Contact.'))
            if log.fleetone_entry_source == 'legacy':
                if not log.date_end or log.date_end > fields.Date.context_today(log):
                    raise ValidationError(_('Input histori lama harus mempunyai tanggal akhir yang tidak di masa depan.'))
                if not (log.fleetone_correction_reason or '').strip():
                    raise ValidationError(_('Alasan pencatatan/koreksi wajib.'))
                # Half-open intervals permit a same-day handover boundary.
                start = log.date_start
                end = log.date_end
                others = self.sudo().search([('vehicle_id', '=', log.vehicle_id.id), ('id', '!=', log.id)])
                if any((x.date_start == start and x.date_end == end) or ((not x.date_end or x.date_end > start) and (not x.date_start or x.date_start < end)) for x in others):
                    raise ValidationError(_('Periode histori kendaraan bertumpang tindih dengan histori lain.'))

    @api.model_create_multi
    def create(self, vals_list):
        self._require_history_capability()
        defaults = self.default_get(['vehicle_id'])
        vehicles = self.env['fleet.vehicle'].browse([v.get('vehicle_id') or defaults.get('vehicle_id') for v in vals_list if v.get('vehicle_id') or defaults.get('vehicle_id')])
        vehicles._fleetone_require_not_sold()
        clean = [dict(v, fleetone_entry_source=v.get('fleetone_entry_source') or 'automatic') for v in vals_list]
        with self.env.cr.savepoint():
            records = super().create(clean)
            records._validate_history()
        return records

    def write(self, vals):
        self._require_history_capability()
        vehicles = self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id'))
        vehicles._fleetone_require_not_sold()
        with self.env.cr.savepoint():
            result = super().write(vals)
            self._validate_history()
        return result

    def unlink(self):
        raise AccessError(_('Histori driver tidak boleh dihapus. Gunakan koreksi beralasan.'))


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    def open_assignation_logs(self):
        self.ensure_one()
        self.check_access('read')
        return {'type': 'ir.actions.act_window', 'name': _('Histori Driver Odoo (Bukan Assignment FleetOne)'),
                'res_model': 'fleet.vehicle.assignation.log', 'view_mode': 'list,form',
                'views': [(self.env.ref('fleetone_vehicle.view_native_driver_history_list').id, 'list'),
                          (self.env.ref('fleetone_vehicle.view_native_driver_history_form').id, 'form')],
                'domain': [('vehicle_id', '=', self.id)],
                'context': dict(self.env.context, default_vehicle_id=self.id, create=False, edit=False, delete=False)}

    def action_fleetone_history_correction(self):
        self.ensure_one()
        self.check_access('write')
        self._fleetone_vehicle_require_manager()
        self._fleetone_require_not_sold()
        return {'type': 'ir.actions.act_window', 'name': _('Pencatatan/Koreksi Histori Lama'),
                'res_model': 'fleetone.vehicle.history.wizard', 'view_mode': 'form', 'target': 'new',
                'context': {'default_vehicle_id': self.id}}

