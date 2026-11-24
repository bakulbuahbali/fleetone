from odoo import api, models


class ContractVehicle(models.Model):
    _inherit = 'fleetone.contract.vehicle'

    @api.model_create_multi
    def create(self, vals_list):
        default = self.default_get(['vehicle_id']).get('vehicle_id')
        self.env['fleet.vehicle'].browse([v.get('vehicle_id') or default for v in vals_list if v.get('vehicle_id') or default])._fleetone_require_not_sold()
        return super().create(vals_list)

    def write(self, vals):
        if set(vals) & {'vehicle_id', 'active', 'is_primary', 'date_start', 'date_end'}:
            (self.vehicle_id | self.env['fleet.vehicle'].browse(vals.get('vehicle_id')))._fleetone_require_not_sold()
        return super().write(vals)

    def _validate_coverage(self):
        self.filtered('active').vehicle_id._fleetone_require_not_sold()
        return super()._validate_coverage()
