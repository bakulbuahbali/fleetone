import math
from odoo import fields, models, _
from odoo.exceptions import ValidationError
from odoo.addons.fleetone_tire.models.common import require_tire_user


class TireOpeningAssetBatch(models.TransientModel):
    _name = 'fleetone.tire.asset.batch.wizard'
    _description = 'Register Opening Serialized Tire Assets'
    tire_product_id = fields.Many2one('fleetone.tire.product', required=True)
    company_id = fields.Many2one(related='tire_product_id.company_id', readonly=True)
    quantity = fields.Integer(required=True, default=1)
    location_id = fields.Many2one('fleetone.tire.location', required=True,
        domain="[('company_id','=',company_id),('active','=',True),('is_mounted','=',False)]")
    purchase_date = fields.Date()
    unit_cost = fields.Float(string='Opening Unit Cost')
    vendor_id = fields.Many2one('fleetone.vendor', domain="[('company_id','=',company_id)]")
    note = fields.Text(required=True, help='Opening balance / migration reference; this does not create a receipt.')
    created_tire_ids = fields.Many2many('fleetone.tire', readonly=True)

    def action_confirm(self):
        self.ensure_one()
        require_tire_user(self.env)
        # Same wizard cannot be double-submitted and create duplicate batches.
        self.env.cr.execute('SELECT id FROM fleetone_tire_asset_batch_wizard WHERE id = %s FOR UPDATE', [self.id])
        self.invalidate_recordset()
        if not self.created_tire_ids:
            if not 1 <= self.quantity <= 500 or not math.isfinite(self.unit_cost) or self.unit_cost < 0:
                raise ValidationError(_('Register 1-500 Tires with a nonnegative opening unit cost.'))
            if self.location_id.company_id != self.company_id or self.location_id.is_mounted or not self.location_id.active:
                raise ValidationError(_('Opening Tires require an active non-mounted Location in the Product company.'))
            if self.vendor_id and self.vendor_id.company_id != self.company_id:
                raise ValidationError(_('Vendor must belong to the Product company.'))
            tires = self.env['fleetone.tire'].with_company(self.company_id).create([{
                'tire_product_id': self.tire_product_id.id, 'company_id': self.company_id.id,
                'location_id': self.location_id.id, 'purchase_date': self.purchase_date,
                'purchase_cost': self.unit_cost, 'purchase_vendor_id': self.vendor_id.id or False,
                'note': self.note,
            } for _ in range(self.quantity)])
            self.created_tire_ids = tires
        return {'type': 'ir.actions.act_window', 'name': _('Registered Tire Assets'), 'res_model': 'fleetone.tire',
                'view_mode': 'list,form', 'domain': [('id', 'in', self.created_tire_ids.ids)]}
