from odoo import api, models


class NativeContract(models.Model):
    _inherit = 'fleet.vehicle.log.contract'

    @api.model_create_multi
    def create(self, vals_list):
        default = self.default_get(['vehicle_id']).get('vehicle_id')
        self.env['fleet.vehicle'].browse([v.get('vehicle_id') or default for v in vals_list if v.get('vehicle_id') or default])._fleetone_require_not_sold()
        return super().create(vals_list)

    def write(self, vals):
        if 'vehicle_id' in vals or vals.get('state') in ('open', 'futur'):
            (self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id')))._fleetone_require_not_sold()
        return super().write(vals)


class NativeService(models.Model):
    _inherit = 'fleet.vehicle.log.services'

    @api.model_create_multi
    def create(self, vals_list):
        default = self.default_get(['vehicle_id']).get('vehicle_id')
        self.env['fleet.vehicle'].browse([v.get('vehicle_id') or default for v in vals_list if v.get('vehicle_id') or default])._fleetone_require_not_sold()
        return super().create(vals_list)

    def write(self, vals):
        if 'vehicle_id' in vals:
            (self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id')))._fleetone_require_not_sold()
        return super().write(vals)


