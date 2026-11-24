


from odoo import fields, models


class FleetVehiclePhoto(models.Model):
    _inherit = 'fleet.vehicle'

    fleetone_image_1920 = fields.Image(
        string='Foto Utama Kendaraan', max_width=1920, max_height=1920,
        copy=False, help='Foto unit individual. Tidak mengubah logo merek/model atau galeri kendaraan.')



