from odoo import api, models


class VehiclePicture(models.Model):
    _inherit = 'fleetone.vehicle.picture'

    @api.model_create_multi
    def create(self, vals_list):
        defaults = self.default_get(['vehicle_id'])
        self.env['fleet.vehicle'].browse([v.get('vehicle_id') or defaults.get('vehicle_id') for v in vals_list if v.get('vehicle_id') or defaults.get('vehicle_id')])._fleetone_require_not_sold()
        return super().create(vals_list)

    def write(self, vals):
        (self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id')))._fleetone_require_not_sold()
        return super().write(vals)

    def unlink(self):
        self.vehicle_id._fleetone_require_not_sold()
        return super().unlink()


