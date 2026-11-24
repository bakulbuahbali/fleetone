"""Product-to-asset defaults and current physical custody (one placement owner)."""
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import get_vehicle_distance_snapshot
from .tire_catalogue import same_company


class TireAssetCatalogue(models.Model):
    _inherit = 'fleetone.tire'

    tire_product_id = fields.Many2one('fleetone.tire.product', ondelete='restrict', tracking=True,
        domain="[('company_id','=',company_id),('active','=',True)]", string='Tire Product')
    tire_category_id = fields.Many2one(related='tire_product_id.category_id', store=True, readonly=True)
    tire_type_id = fields.Many2one(related='tire_product_id.type_id', store=True, readonly=True)
    tire_specification_id = fields.Many2one(related='tire_product_id.specification_id', store=True, readonly=True)
    tire_brand_id = fields.Many2one(related='tire_product_id.brand_id', store=True, readonly=True)
    tire_pattern_id = fields.Many2one(related='tire_product_id.pattern_id', store=True, readonly=True)
    installation_meter_lifetime = fields.Float(readonly=True, copy=False, string='Latest Mount Lifetime Reading')
    installation_meter_uom = fields.Selection([('kilometers', 'Kilometers'), ('miles', 'Miles')], readonly=True, copy=False)
    installation_date = fields.Datetime(readonly=True, copy=False)
    current_unit_meter_value = fields.Float(compute='_compute_current_unit_meter', string='Current Unit Lifetime Reading')
    current_unit_meter_uom = fields.Selection([('kilometers', 'Kilometers'), ('miles', 'Miles')], compute='_compute_current_unit_meter')

    @api.depends('vehicle_id', 'state', 'mount_meter_lifetime_value', 'distance_accumulated')
    def _compute_current_unit_meter(self):
        for rec in self:
            meter, value, date, uom = get_vehicle_distance_snapshot(self.env, rec.vehicle_id)
            rec.current_unit_meter_value = value if meter else 0.0
            rec.current_unit_meter_uom = uom or False

    @api.model
    def _protected_placement_fields(self):
        return super()._protected_placement_fields() | {'installation_meter_lifetime', 'installation_meter_uom', 'installation_date'}

    manufacturer_serial = fields.Char(index=True, copy=False, tracking=True)
    dot_code = fields.Char(string='Full DOT / Factory Mark', copy=False)
    manufacturing_week = fields.Integer(copy=False)
    manufacturing_year = fields.Integer(copy=False)
    warranty_start = fields.Date(copy=False)
    warranty_end = fields.Date(copy=False)
    custody_vendor_id = fields.Many2one(related='location_id.custody_vendor_id', store=True, readonly=True)
    custody_address = fields.Char(related='location_id.address', readonly=True)
    placement_kind = fields.Selection(related='location_id.location_kind', store=True, readonly=True)
    current_axle = fields.Integer(related='location_id.axle_number', readonly=True)
    custody_status = fields.Selection([('mounted', 'Mounted'), ('inventory', 'Warehouse'), ('spare', 'Spare'),
        ('repair', 'Repair / Retread Location'), ('other', 'Other Location'), ('scrapped', 'Scrapped')],
        compute='_compute_custody_status', store=True, index=True)
    _manufacturer_serial_unique = models.Constraint('UNIQUE(company_id, manufacturer_serial)',
        'Manufacturer serial must be unique per company when provided.')

    @api.depends('state', 'location_id.location_kind')
    def _compute_custody_status(self):
        for rec in self:
            rec.custody_status = rec.state if rec.state in ('mounted', 'scrapped') else (
                rec.location_id.location_kind if rec.location_id.location_kind in ('inventory', 'spare', 'repair') else 'other')

    @api.model
    def _catalogue_asset_defaults(self, product):
        return {'definition_id': product.definition_id.id, 'manufacturer_id': product.manufacturer_id.id,
                'part_id': product.part_id.id or False, 'distance_uom': 'kilometers',
                'anticipated_distance': product.expected_life_km, 'tread_uom': 'mm',
                'original_tread_depth': product.original_tread_depth,
                'current_tread_depth': product.original_tread_depth,
                'minimum_tread_depth': product.minimum_tread_depth}

    @api.onchange('tire_product_id')
    def _onchange_tire_product(self):
        for rec in self:
            if rec.tire_product_id and not rec._origin.id:
                rec.update(rec._catalogue_asset_defaults(rec.tire_product_id))

    @api.model_create_multi
    def create(self, vals_list):
        cleaned = []
        for source in vals_list:
            vals = dict(source)
            if 'manufacturer_serial' in vals:
                vals['manufacturer_serial'] = (vals['manufacturer_serial'] or '').strip().upper() or False
            if vals.get('tire_product_id'):
                p = self.env['fleetone.tire.product'].browse(vals['tire_product_id']).exists()
                if not p or not p.active:
                    raise ValidationError(_('Select an active Tire Product.'))
                vals.setdefault('company_id', p.company_id.id)
                for field, value in self._catalogue_asset_defaults(p).items():
                    vals.setdefault(field, value)
            cleaned.append(vals)
        return super().create(cleaned)

    def copy(self, default=None):
        self.ensure_one()
        values = dict(default or {})
        if self.tire_product_id:
            for field, value in self._catalogue_asset_defaults(self.tire_product_id).items():
                values.setdefault(field, value)
        return super().copy(values)

    def write(self, vals):
        if vals.get('active') is False and self.filtered(lambda r: r.state == 'mounted'):
            raise UserError(_('Dismount or scrap a Mounted Tire before archiving it, so mileage tracking remains visible.'))
        if {'tire_product_id', 'manufacturer_serial', 'dot_code', 'manufacturing_week', 'manufacturing_year'}.intersection(vals):
            for rec in self:
                if rec.move_ids or rec.flat_ids or rec.retread_ids or rec.inspection_ids or rec.purchase_order_line_id:
                    raise UserError(_('Product and physical identification are locked after lifecycle/purchase evidence. Capture identity before posting operations.'))
        if 'manufacturer_serial' in vals:
            vals = dict(vals, manufacturer_serial=(vals['manufacturer_serial'] or '').strip().upper() or False)
        result = super().write(vals)
        if {'tire_product_id', 'definition_id', 'manufacturer_id', 'part_id', 'company_id'}.intersection(vals):
            self._check_catalogue_identity()
        return result

    @api.constrains('tire_product_id', 'definition_id', 'manufacturer_id', 'part_id', 'company_id')
    def _check_catalogue_identity(self):
        for rec in self.filtered('tire_product_id'):
            p = rec.tire_product_id
            same_company(rec, [p])
            if rec.definition_id != p.definition_id or rec.manufacturer_id != p.manufacturer_id or rec.part_id != p.part_id:
                raise ValidationError(_('Tire Definition, Manufacturer and Part must match its Tire Product.'))

    @api.constrains('manufacturing_week', 'manufacturing_year', 'warranty_start', 'warranty_end')
    def _check_physical_dates(self):
        for rec in self:
            if bool(rec.manufacturing_week) != bool(rec.manufacturing_year):
                raise ValidationError(_('Enter manufacturing week and year together, or leave both empty.'))
            if rec.manufacturing_year and (not 1 <= rec.manufacturing_week <= 53 or not 1900 <= rec.manufacturing_year <= 9999):
                raise ValidationError(_('Manufacturing week must be 1-53 and year must have four digits.'))
            if rec.warranty_start and rec.warranty_end and rec.warranty_end < rec.warranty_start:
                raise ValidationError(_('Warranty end cannot precede warranty start.'))

    def _apply_placement(self, target_vehicle, target_location, operation, event_date=None, note=None):
        self.ensure_one()
        if not target_location.active or target_location.company_id != self.company_id:
            raise ValidationError(_('Select an active Tire Location in the asset company.'))
        if target_location.is_mounted:
            if not target_vehicle or target_vehicle.company_id != self.company_id:
                raise ValidationError(_('Mounted placement requires a Unit in the asset company.'))
        if target_location.is_mounted and self.tire_product_id:
            meter, value, date, uom = get_vehicle_distance_snapshot(self.env, target_vehicle)
            if not meter or not date:
                raise UserError(_('Post an authoritative Unit odometer reading before mounting a catalogue Tire.'))
        if target_location.is_mounted and self.tire_product_id and not self.tire_product_id.active:
            raise UserError(_('An archived Tire Product cannot be newly mounted.'))
        result = super()._apply_placement(target_vehicle, target_location, operation, event_date, note)
        if target_location.is_mounted and operation in ('mount', 'transfer'):
            self._internal_write({'installation_meter_lifetime': self.mount_meter_lifetime_value,
                                  'installation_meter_uom': self.mount_meter_uom,
                                  'installation_date': event_date or fields.Datetime.now()})
        return result

    def _checkpoint_distance(self, event_date=None, source_reference=None):
        if self.ids:
            self.env.cr.execute('SELECT id FROM fleetone_tire WHERE id IN %s ORDER BY id FOR UPDATE', [tuple(sorted(self.ids))])
            self.invalidate_recordset()
        return super()._checkpoint_distance(event_date=event_date, source_reference=source_reference)


class TireLocationCustody(models.Model):
    _inherit = 'fleetone.tire.location'
    custody_vendor_id = fields.Many2one('fleetone.vendor', string='Repair / Retread Custodian', ondelete='restrict', tracking=True)
    address = fields.Char(string='Physical Address / Rack')
    contact_name = fields.Char()
    contact_phone = fields.Char()

    @api.constrains('custody_vendor_id', 'company_id', 'is_mounted', 'location_kind')
    def _check_custody(self):
        for rec in self:
            same_company(rec, [rec.custody_vendor_id])
            if rec.custody_vendor_id and (rec.is_mounted or rec.location_kind != 'repair'):
                raise ValidationError(_('A repair custodian belongs only on a non-mounted Repair / Retread Location.'))

    def write(self, vals):
        if 'company_id' in vals and self.env['fleetone.tire'].sudo().with_context(active_test=False).search_count([('location_id', 'in', self.ids)]):
            raise UserError(_('An occupied Tire Location cannot change company.'))
        if {'custody_vendor_id', 'address', 'company_id', 'is_mounted', 'location_kind', 'axle_number', 'side', 'wheel_position'}.intersection(vals):
            for rec in self:
                if self.env['fleetone.tire.move'].sudo().search_count([
                    '|', ('from_location_id', '=', rec.id), ('to_location_id', '=', rec.id)]):
                    raise UserError(_('Create a new Location instead of changing custody/address on movement evidence.'))
        return super().write(vals)


class TireDefinitionCatalogueLock(models.Model):
    _inherit = 'fleetone.tire.definition'

    def write(self, vals):
        if 'company_id' in vals and self.env['fleetone.tire'].sudo().with_context(active_test=False).search_count([('definition_id', 'in', self.ids)]):
            raise UserError(_('A used Tire Definition cannot change company.'))
        if set(vals) - {'name', 'note', 'active'}:
            if self.env['fleetone.tire.product'].sudo().with_context(active_test=False).search_count([('definition_id', 'in', self.ids)]):
                raise UserError(_('Create a new Definition revision once it is linked to a Tire Product.'))
        return super().write(vals)


class TireBrandManufacturerLock(models.Model):
    _inherit = 'fleetone.tire.manufacturer'

    def write(self, vals):
        if 'company_id' in vals and self.env['fleetone.tire'].sudo().with_context(active_test=False).search_count([('manufacturer_id', 'in', self.ids)]):
            raise UserError(_('A used Tire Manufacturer cannot change company.'))
        if {'company_id', 'code'}.intersection(vals):
            if self.env['fleetone.tire.brand'].sudo().with_context(active_test=False).search_count([('manufacturer_id', 'in', self.ids)]):
                raise UserError(_('Create a new Manufacturer instead of changing referenced company/code.'))
        return super().write(vals)


class TireRetreadPolicy(models.Model):
    _inherit = 'fleetone.tire.retread'

    def action_post(self):
        for rec in self:
            tire = rec.tire_id
            # Serialize policy checks with other retreads on this same casing.
            self.env.cr.execute('SELECT id FROM fleetone_tire WHERE id = %s FOR UPDATE', [tire.id])
            tire.invalidate_recordset()
            if tire.state == 'scrapped':
                raise UserError(_('A scrapped Tire cannot be retreaded.'))
            p = tire.tire_product_id
            if p:
                if tire.state == 'mounted':
                    raise UserError(_('Dismount the Tire before posting a catalogue Tire retread.'))
                count = self.search_count([('tire_id', '=', tire.id), ('state', '=', 'posted')])
                if not p.retreadable or count >= p.maximum_retread_count:
                    raise UserError(_('Product retread policy does not allow another retread.'))
            super(TireRetreadPolicy, rec).action_post()
        return True
