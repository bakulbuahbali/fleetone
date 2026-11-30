from odoo import fields, models, _
from odoo.exceptions import ValidationError


class VehicleGovernanceWizard(models.TransientModel):
    _name = 'fleetone.vehicle.governance.wizard'
    _description = 'Kontrol Tahap dan Lifecycle Kendaraan'

    vehicle_id = fields.Many2one('fleet.vehicle', required=True, readonly=True)
    operation = fields.Selection([('stage', 'Ubah Tahap'), ('lifecycle', 'Lifecycle'), ('plate', 'Nomor Polisi')], required=True, readonly=True)
    current_lifecycle = fields.Selection(related='vehicle_id.fleetone_vehicle_lifecycle_state')
    current_state_id = fields.Many2one(related='vehicle_id.state_id')
    current_plate = fields.Char(related='vehicle_id.license_plate')
    target_lifecycle = fields.Selection([('active', 'In Service'), ('out_of_service', 'Out of Service'), ('retired', 'Retired'), ('sold', 'Sold')], readonly=True)
    target_state_id = fields.Many2one('fleet.vehicle.state', string='Tahap Tujuan', domain="[('fleetone_stage_code','!=',False)]")
    new_plate = fields.Char(string='Nomor Polisi Baru')
    reason = fields.Text(string='Alasan', required=True)
    reference = fields.Char(string='Referensi Bukti / Insiden')
    correction = fields.Boolean(string='Koreksi / Onboarding Khusus (Administrator)')
    emergency = fields.Boolean(string='Out of Service Darurat')
    confirmed = fields.Boolean(string='Saya mengonfirmasi perubahan ini')
    buyer_id = fields.Many2one('res.partner', string='Pembeli')
    sale_date = fields.Date(string='Tanggal Penjualan', default=fields.Date.context_today)

    def action_confirm(self):
        self.ensure_one()
        if self.operation not in ('stage', 'lifecycle', 'plate'):
            raise ValidationError(_('Operasi tidak valid.'))
        with self.env.cr.savepoint():
            self.vehicle_id._fleetone_commit_governance(self)
        return {'type': 'ir.actions.act_window_close'}


