"""Six-level commercial catalogue, bridged to the existing lifecycle owners.

Brand is independent of specification. Product joins those two branches.
No master creates stock, purchase receipts or serialized assets implicitly.
"""
import math
import re
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import require_tire_manager


APPLICATIONS = [('steer', 'Steer'), ('drive', 'Drive'), ('trailer', 'Trailer'),
                ('all_position', 'All Position'), ('other', 'Other')]


def same_company(record, links):
    for linked in links:
        if linked and linked.company_id != record.company_id:
            raise ValidationError(_('Catalogue references must belong to the same company.'))


class TireCatalogueMaster(models.AbstractModel):
    _name = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Catalogue Controls'
    _inherit = ['mail.thread']
    _order = 'code, id'

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True)
    active = fields.Boolean(default=True, tracking=True)
    note = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        require_tire_manager(self.env)
        vals_list = [dict(v, code=(v.get('code') or '').strip().upper()) for v in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        require_tire_manager(self.env)
        # Referenced technical identities are immutable; create a revision instead.
        protected = set(vals) - {'name', 'note', 'active', 'image_1920', 'datasheet', 'datasheet_filename'}
        if protected:
            for rec in self:
                if rec._has_catalogue_usage():
                    raise UserError(_('Create a new catalogue revision instead of changing a referenced technical identity.'))
        if 'code' in vals:
            vals = dict(vals, code=(vals['code'] or '').strip().upper())
        return super().write(vals)

    def unlink(self):
        require_tire_manager(self.env)
        raise UserError(_('Archive Tire catalogue records instead of deleting them.'))

    @api.constrains('code', 'company_id')
    def _check_catalogue_code(self):
        for rec in self:
            if not re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,47}', rec.code or ''):
                raise ValidationError(_('Use a 1-48 character uppercase catalogue code: letters, numbers, hyphen or underscore.'))

    def _has_catalogue_usage(self):
        self.ensure_one()
        relations = {
            'fleetone.tire.category': [('fleetone.tire.type', 'category_id')],
            'fleetone.tire.type': [('fleetone.tire.specification', 'type_id')],
            'fleetone.tire.specification': [('fleetone.tire.product', 'specification_id')],
            'fleetone.tire.brand': [('fleetone.tire.pattern', 'brand_id')],
            'fleetone.tire.pattern': [('fleetone.tire.product', 'pattern_id')],
            'fleetone.tire.product': [('fleetone.tire', 'tire_product_id')],
        }
        return any(self.env[m].sudo().with_context(active_test=False).search_count([(f, '=', self.id)])
                   for m, f in relations[self._name])


class TireCategory(models.Model):
    _name = 'fleetone.tire.category'
    _inherit = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Category'
    _code_unique = models.Constraint('UNIQUE(company_id, code)', 'Category code must be unique per company.')


class TireType(models.Model):
    _name = 'fleetone.tire.type'
    _inherit = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Type'
    category_id = fields.Many2one('fleetone.tire.category', required=True, ondelete='restrict')
    application = fields.Selection(APPLICATIONS, required=True, default='all_position')
    _code_unique = models.Constraint('UNIQUE(company_id, code)', 'Type code must be unique per company.')

    @api.constrains('category_id', 'company_id')
    def _check_links(self):
        for rec in self:
            same_company(rec, [rec.category_id])


class TireSpecification(models.Model):
    _name = 'fleetone.tire.specification'
    _inherit = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Specification'
    type_id = fields.Many2one('fleetone.tire.type', required=True, ondelete='restrict')
    category_id = fields.Many2one(related='type_id.category_id', store=True, readonly=True)
    size = fields.Char(required=True, help='Commercial size; numeric dimensions may be omitted for non-metric industrial sizes.')
    width_mm = fields.Float(string='Section Width (mm)')
    aspect_ratio = fields.Float()
    construction = fields.Selection([('radial', 'Radial'), ('bias', 'Bias'), ('solid', 'Solid'), ('other', 'Other')], required=True, default='radial')
    rim_diameter_inch = fields.Float(string='Rim Diameter (inch)')
    load_index = fields.Char(help='Single/dual load index as stated on the technical document.')
    speed_rating = fields.Char()
    ply_rating = fields.Char()
    load_range = fields.Char()
    tube_type = fields.Selection([('tubeless', 'Tubeless'), ('tube', 'Tube Type'), ('solid', 'Solid'), ('other', 'Other')], required=True, default='tubeless')
    recommended_rim = fields.Char()
    maximum_load_single_kg = fields.Float()
    maximum_load_dual_kg = fields.Float()
    maximum_pressure_kpa = fields.Float(help='Reference limit from verified technical documentation; not an automatic inflation recommendation.')
    technical_reference = fields.Char()
    _code_unique = models.Constraint('UNIQUE(company_id, code)', 'Specification code must be unique per company.')

    @api.constrains('type_id', 'company_id', 'width_mm', 'aspect_ratio', 'rim_diameter_inch', 'maximum_load_single_kg', 'maximum_load_dual_kg', 'maximum_pressure_kpa')
    def _check_links(self):
        for rec in self:
            same_company(rec, [rec.type_id])
            nums = [rec.width_mm, rec.aspect_ratio, rec.rim_diameter_inch, rec.maximum_load_single_kg,
                    rec.maximum_load_dual_kg, rec.maximum_pressure_kpa]
            if any(not math.isfinite(v) or v < 0 for v in nums) or rec.aspect_ratio > 100:
                raise ValidationError(_('Technical dimensions/limits must be finite and nonnegative; aspect ratio cannot exceed 100.'))


class TireBrand(models.Model):
    _name = 'fleetone.tire.brand'
    _inherit = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Brand'
    manufacturer_id = fields.Many2one('fleetone.tire.manufacturer', required=True, ondelete='restrict')
    country_id = fields.Many2one('res.country', ondelete='restrict', string='Brand Origin')
    website = fields.Char()
    _code_unique = models.Constraint('UNIQUE(company_id, code)', 'Brand code must be unique per company.')

    @api.constrains('manufacturer_id', 'company_id')
    def _check_links(self):
        for rec in self:
            same_company(rec, [rec.manufacturer_id])


class TirePattern(models.Model):
    _name = 'fleetone.tire.pattern'
    _inherit = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Model / Pattern'
    brand_id = fields.Many2one('fleetone.tire.brand', required=True, ondelete='restrict')
    application = fields.Selection(APPLICATIONS, required=True, default='all_position')
    terrain = fields.Char(string='Road / Terrain Application')
    _code_unique = models.Constraint('UNIQUE(company_id, code)', 'Pattern code must be unique per company.')

    @api.constrains('brand_id', 'company_id')
    def _check_links(self):
        for rec in self:
            same_company(rec, [rec.brand_id])


class TireProduct(models.Model):
    _name = 'fleetone.tire.product'
    _inherit = 'fleetone.tire.catalogue.mixin'
    _description = 'Tire Commercial Product'
    specification_id = fields.Many2one('fleetone.tire.specification', required=True, ondelete='restrict')
    type_id = fields.Many2one(related='specification_id.type_id', store=True, readonly=True)
    category_id = fields.Many2one(related='specification_id.category_id', store=True, readonly=True)
    pattern_id = fields.Many2one('fleetone.tire.pattern', required=True, ondelete='restrict')
    brand_id = fields.Many2one(related='pattern_id.brand_id', store=True, readonly=True)
    manufacturer_id = fields.Many2one(related='brand_id.manufacturer_id', store=True, readonly=True)
    definition_id = fields.Many2one('fleetone.tire.definition', required=True, ondelete='restrict', string='Lifecycle Definition')
    part_id = fields.Many2one('fleetone.part', ondelete='restrict', string='Inventory Tire Part')
    vendor_sku = fields.Char()
    country_id = fields.Many2one('res.country', ondelete='restrict', string='Manufacturing Origin')
    purchase_uom_id = fields.Many2one('uom.uom', required=True, default=lambda self: self.env.ref('uom.product_uom_unit'), ondelete='restrict')
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    standard_cost = fields.Monetary()
    last_purchase_price = fields.Monetary(help='Reference only; actual received unit cost remains owned by Purchase.')
    warranty_months = fields.Integer(default=12)
    warranty_terms = fields.Text()
    expected_life_km = fields.Float()
    expected_life_hours = fields.Float(help='Planning metadata; this release accumulates distance, not engine hours, on assets.')
    original_tread_depth = fields.Float(string='Original Tread Depth (mm)')
    minimum_tread_depth = fields.Float(string='Minimum Tread Depth (mm)')
    retreadable = fields.Boolean(default=True)
    maximum_retread_count = fields.Integer(default=2)
    image_1920 = fields.Image(max_width=1920, max_height=1920)
    datasheet = fields.Binary(attachment=True)
    datasheet_filename = fields.Char()
    evidence_reference = fields.Char()
    tire_count = fields.Integer(compute='_compute_tire_count')
    _code_unique = models.Constraint('UNIQUE(company_id, code)', 'Product code must be unique per company.')

    @api.constrains('company_id', 'specification_id', 'pattern_id', 'definition_id', 'part_id', 'purchase_uom_id',
                    'standard_cost', 'last_purchase_price', 'warranty_months', 'expected_life_km', 'expected_life_hours',
                    'original_tread_depth', 'minimum_tread_depth', 'retreadable', 'maximum_retread_count')
    def _check_links(self):
        for rec in self:
            same_company(rec, [rec.specification_id, rec.pattern_id, rec.definition_id, rec.part_id])
            app = rec.type_id.application
            if rec.pattern_id.application not in ('all_position', 'other', app) and app != 'other':
                raise ValidationError(_('Pattern application must match Type application or be All Position / Other.'))
            if rec.definition_id.size.strip().upper() != rec.specification_id.size.strip().upper():
                raise ValidationError(_('Lifecycle Definition size must match Specification commercial size.'))
            if rec.definition_id.application != app:
                raise ValidationError(_('Lifecycle Definition application must match Tire Type application.'))
            unit = self.env.ref('uom.product_uom_unit')
            if rec.purchase_uom_id != unit:
                raise ValidationError(_('Serialized Tire Products use Units as Purchase UoM.'))
            if rec.part_id and (not rec.part_id.fleetone_is_tire_part or rec.part_id.uom_id != unit):
                raise ValidationError(_('Select a Tire Part with Units stock UoM.'))
            nums = [rec.standard_cost, rec.last_purchase_price, rec.expected_life_km, rec.expected_life_hours,
                    rec.original_tread_depth, rec.minimum_tread_depth, rec.warranty_months, rec.maximum_retread_count]
            if any(not math.isfinite(v) or v < 0 for v in nums):
                raise ValidationError(_('Product cost, life, warranty, tread and retread limits must be finite and nonnegative.'))
            if rec.original_tread_depth and rec.minimum_tread_depth > rec.original_tread_depth:
                raise ValidationError(_('Minimum tread cannot exceed original tread.'))
            if not rec.retreadable and rec.maximum_retread_count:
                raise ValidationError(_('A non-retreadable Product must have maximum retread count zero.'))

    def _compute_tire_count(self):
        for rec in self:
            rec.tire_count = self.env['fleetone.tire'].with_context(active_test=False).search_count([('tire_product_id', '=', rec.id)])

    def action_view_assets(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': _('Tire Assets'), 'res_model': 'fleetone.tire',
                'view_mode': 'list,form', 'domain': [('tire_product_id', '=', self.id)], 'context': {'active_test': False}}

    def action_create_assets(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': _('Register Opening Tire Assets'),
                'res_model': 'fleetone.tire.asset.batch.wizard', 'view_mode': 'form', 'target': 'new',
                'context': {'default_tire_product_id': self.id}}
