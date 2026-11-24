import re
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .component_lifecycle_common import manager, scope, nonnegative


class ComponentDefinitionControl(models.AbstractModel):
    _name = 'fleetone.component.definition.mixin'
    _description = 'Component Definition Controls'
    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda s:s.env.company)
    active = fields.Boolean(default=True)
    note = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        manager(self.env)
        return super().create([dict(v, code=(v.get('code') or '').strip().upper()) for v in vals_list])

    def write(self, vals):
        manager(self.env)
        if set(vals)-{'active','name','note'}:
            for rec in self:
                target = {'fleetone.component.type':('fleetone.component.specification','type_id'),
                          'fleetone.component.specification':('fleetone.component.template','specification_id'),
                          'fleetone.component.location':('fleetone.component.registry','current_location_id'),
                          'fleetone.component.position':('fleetone.component.installation','position_id')}.get(rec._name)
                if rec._name=='fleetone.component.location' and self.env['fleetone.component.movement'].sudo().search_count(['|',('from_location_id','=',rec.id),('to_location_id','=',rec.id)]):raise UserError(_('Historical custody location identity is frozen.'))
                if target and self.env[target[0]].sudo().with_context(active_test=False).search_count([(target[1],'=',rec.id)]):
                    raise UserError(_('Create a new master revision instead of changing referenced technical/location identity.'))
        if 'code' in vals:
            vals = dict(vals, code=(vals['code'] or '').strip().upper())
        return super().write(vals)

    def unlink(self):
        manager(self.env)
        raise UserError(_('Archive Component definition/location masters instead of deleting them.'))

    @api.constrains('code')
    def _check_code(self):
        for rec in self:
            if not re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,47}',rec.code or ''):
                raise ValidationError(_('Use 1-48 uppercase letters/numbers/hyphen/underscore for the code.'))


class ComponentType(models.Model):
    _name = 'fleetone.component.type'
    _inherit = 'fleetone.component.definition.mixin'
    _description = 'Component Type'
    category_id = fields.Many2one('fleetone.component.category', required=True, ondelete='restrict')
    _unique_code = models.Constraint('UNIQUE(company_id,code)','Type code must be unique per company.')

    @api.constrains('company_id','category_id')
    def _check_scope(self):
        for rec in self:scope(rec,rec.category_id)


class ComponentSpecification(models.Model):
    _name = 'fleetone.component.specification'
    _inherit = 'fleetone.component.definition.mixin'
    _description = 'Component Technical Specification'
    type_id = fields.Many2one('fleetone.component.type', required=True, ondelete='restrict')
    category_id = fields.Many2one(related='type_id.category_id', store=True, readonly=True)
    attribute_ids = fields.One2many('fleetone.component.specification.attribute','specification_id')
    technical_reference = fields.Char()
    _unique_code = models.Constraint('UNIQUE(company_id,code)','Specification code must be unique per company.')

    @api.constrains('type_id','company_id')
    def _check_scope(self):
        for rec in self:scope(rec,rec.type_id)


class ComponentSpecificationAttribute(models.Model):
    _name = 'fleetone.component.specification.attribute'
    _description = 'Component Specification Attribute'
    _order = 'sequence,id'
    specification_id = fields.Many2one('fleetone.component.specification',required=True,ondelete='cascade')
    company_id = fields.Many2one(related='specification_id.company_id',store=True,readonly=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True,string='Attribute')
    value_type = fields.Selection([('text','Text'),('number','Number')],default='text',required=True)
    text_value = fields.Char()
    number_value = fields.Float()
    unit = fields.Char(help='Explicit engineering unit, for example cc, PS, V, A or Ah.')
    reference = fields.Char()

    def _guard(self):
        manager(self.env)
        for rec in self:
            if self.env['fleetone.component.template'].sudo().with_context(active_test=False).search_count([('specification_id','=',rec.specification_id.id)]):
                raise UserError(_('Specification attributes are frozen once a Product/Template references the specification. Create a revision.'))

    @api.model_create_multi
    def create(self, vals_list):
        manager(self.env)
        for v in vals_list:
            spec=self.env['fleetone.component.specification'].browse(v.get('specification_id'))
            if self.env['fleetone.component.template'].sudo().with_context(active_test=False).search_count([('specification_id','=',spec.id)]):
                raise UserError(_('A referenced Specification needs a new revision before adding attributes.'))
            if v.get('value_type')=='number':nonnegative(v.get('number_value',0))
        return super().create(vals_list)

    def write(self, vals):
        self._guard()
        if 'specification_id' in vals:raise UserError(_('Attributes cannot be moved to a different specification.'))
        if 'number_value' in vals:nonnegative(vals['number_value'])
        return super().write(vals)

    def unlink(self):
        self._guard()
        return super().unlink()


class ComponentLocation(models.Model):
    _name = 'fleetone.component.location'
    _inherit = 'fleetone.component.definition.mixin'
    _description = 'Component Physical Location'
    kind = fields.Selection([('warehouse','Warehouse'),('workshop','Workshop'),('vendor','Vendor'),('scrap','Scrap')],required=True,default='warehouse')
    partner_id = fields.Many2one('res.partner',ondelete='restrict',string='Custodian')
    address = fields.Char()
    stock_location_id = fields.Many2one('stock.location',ondelete='restrict',help='Navigation only; placement does not change stock.')
    _unique_code = models.Constraint('UNIQUE(company_id,code)','Location code must be unique per company.')

    @api.constrains('partner_id','stock_location_id','company_id')
    def _check_scope(self):
        for rec in self:scope(rec,rec.partner_id,rec.stock_location_id)


class ComponentPosition(models.Model):
    _name = 'fleetone.component.position'
    _inherit = 'fleetone.component.definition.mixin'
    _description = 'Component Installation Position'
    type_id = fields.Many2one('fleetone.component.type',ondelete='restrict')
    _unique_code = models.Constraint('UNIQUE(company_id,code)','Position code must be unique per company.')

    @api.constrains('type_id','company_id')
    def _check_scope(self):
        for rec in self:scope(rec,rec.type_id)


class ComponentTemplateDefinition(models.Model):
    _inherit = 'fleetone.component.template'
    component_type_id = fields.Many2one('fleetone.component.type',ondelete='restrict',string='Component Type')
    specification_id = fields.Many2one('fleetone.component.specification',ondelete='restrict')
    manufacturer_name = fields.Char()
    expected_life_km = fields.Float()
    expected_life_hours = fields.Float()
    expected_life_cycles = fields.Float()
    datasheet = fields.Binary(attachment=True)
    datasheet_filename = fields.Char()
    compatible_vehicle_model_ids = fields.Many2many('fleet.vehicle.model',string='Compatible Vehicle Models')
    usage_basis = fields.Selection([('vehicle','Vehicle Lifetime Counters'),('component','Own Component Counters')],default='vehicle',required=True)
    track_distance = fields.Boolean(default=True)
    track_hours = fields.Boolean(default=False)
    track_cycles = fields.Boolean(default=False)

    @api.model_create_multi
    def create(self,vals_list):
        normalized=[]
        for vals in vals_list:
            vals=dict(vals)
            if vals.get('specification_id'):
                spec=self.env['fleetone.component.specification'].browse(vals['specification_id'])
                vals.setdefault('component_type_id',spec.type_id.id);vals.setdefault('category_id',spec.category_id.id)
            normalized.append(vals)
        return super().create(normalized)

    @api.constrains('expected_life_km','expected_life_hours','expected_life_cycles')
    def _check_life(self):
        for r in self:nonnegative(r.expected_life_km,r.expected_life_hours,r.expected_life_cycles)

    @api.onchange('specification_id')
    def _onchange_specification(self):
        if self.specification_id:
            self.component_type_id=self.specification_id.type_id
            self.category_id=self.specification_id.category_id

    @api.constrains('specification_id','component_type_id','category_id','company_id')
    def _check_definition_chain(self):
        for rec in self:
            scope(rec,rec.specification_id,rec.component_type_id)
            if rec.specification_id and (rec.component_type_id!=rec.specification_id.type_id or rec.category_id!=rec.specification_id.category_id):
                raise ValidationError(_('Template Type and Category must match Specification.'))
            if rec.component_type_id and rec.category_id!=rec.component_type_id.category_id:
                raise ValidationError(_('Template Category must match Component Type.'))

    def write(self, vals):
        identity={'company_id','category_id','component_type_id','specification_id','brand_id','model_id','product_id','usage_basis','track_distance','track_hours','track_cycles'}
        if identity.intersection(vals) and self.env['fleetone.component.registry'].sudo().with_context(active_test=False).search_count([('template_id','in',self.ids)]):
            raise UserError(_('Create a new Product/Template revision after physical instances reference it.'))
        return super().write(vals)


