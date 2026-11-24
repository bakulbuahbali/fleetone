"""Six-level fluid catalogue. Existing Type.category remains a legacy classification."""
import re
import math

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError, UserError


def require_manager(env):
    if not env.is_superuser() and not env.user.has_group('fleetone_fluid.group_fleetone_fluid_manager'):
        raise AccessError(_('Fluid Manager access is required for fluid master changes.'))


def scope(record, linked):
    if linked and linked.company_id and linked.company_id != record.company_id:
        raise ValidationError(_('Linked fluid master must be shared or belong to the same company.'))


class FluidMaster(models.AbstractModel):
    _name = 'fleetone.fluid.master.mixin'
    _description = 'Fluid Catalogue Master Controls'
    name = fields.Char(required=True, index=True)
    code = fields.Char(required=True, index=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company, index=True)
    notes = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        return super().create([dict(v, code=(v.get('code') or '').strip().upper()) for v in vals_list])

    def write(self, values):
        require_manager(self.env)
        values = dict(values)
        if 'code' in values:
            values['code'] = (values['code'] or '').strip().upper()
        return super().write(values)

    def unlink(self):
        require_manager(self.env)
        raise UserError(_("Archive fluid catalogue masters instead of deleting audit references."))

    @api.constrains('code', 'company_id')
    def _check_catalogue_code(self):
        for rec in self:
            if not re.fullmatch(r'[A-Z0-9][A-Z0-9_-]{0,47}', rec.code or ''):
                raise ValidationError(_('Catalogue code must use 1-48 uppercase letters, numbers, underscore or hyphen.'))
            if self.with_context(active_test=False).search_count([
                ('id', '!=', rec.id), ('code', '=', rec.code), ('company_id', '=', rec.company_id.id or False)]):
                raise ValidationError(_('Catalogue code already exists in this company/shared scope.'))


class FluidCategory(models.Model):
    _name = 'fleetone.fluid.category'
    _inherit = 'fleetone.fluid.master.mixin'
    _description = 'Fluid Category'
    _order = 'code, id'
    _catalogue_code_unique = models.Constraint("UNIQUE(company_id, code)", "Fluid catalogue code must be unique within the company.")


class FluidTypeCatalogue(models.Model):
    _inherit = 'fleetone.fluid.type'
    category_id = fields.Many2one('fleetone.fluid.category', string='Fluid Category', ondelete='restrict')
    require_catalogue = fields.Boolean(string='Require Product and Requirement', default=False,
        help='Enable after configuring the six-level catalogue. Legacy tickets remain usable when disabled.')

    @api.constrains('category_id', 'company_id', 'require_catalogue')
    def _check_category_scope(self):
        for rec in self:
            scope(rec, rec.category_id)
            if rec.require_catalogue and not rec.category_id:
                raise ValidationError(_('A Fluid Category is required before enabling catalogue control.'))

    @api.model_create_multi
    def create(self, vals_list):
        require_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_manager(self.env)
        # A type must not silently move existing specifications into a different family.
        if {'company_id', 'category_id'}.intersection(vals):
            for rec in self:
                if any(rec[field].id != (vals[field] or False) for field in ('company_id', 'category_id') if field in vals):
                    if self.env['fleetone.fluid.specification'].with_context(active_test=False).search_count([('fluid_type_id', '=', rec.id)]):
                        raise UserError(_('Create a new Fluid Type instead of changing the category/company of a type with specifications.'))
        return super().write(vals)


class FluidSpecification(models.Model):
    _name = 'fleetone.fluid.specification'
    _inherit = 'fleetone.fluid.master.mixin'
    _description = 'Fluid Specification'
    _order = 'code, id'
    _catalogue_code_unique = models.Constraint("UNIQUE(company_id, code)", "Fluid catalogue code must be unique within the company.")
    fluid_type_id = fields.Many2one('fleetone.fluid.type', required=True, ondelete='restrict')
    category_id = fields.Many2one(related='fluid_type_id.category_id', readonly=True)
    viscosity = fields.Char(string='SAE / Viscosity Grade')
    api_classification = fields.Char(string='API Classification')
    acea_classification = fields.Char(string='ACEA Classification')
    iso_grade = fields.Char(string='ISO Grade')
    oem_approval = fields.Text(string='OEM Approval / Requirement')
    technical_reference = fields.Char(string='Technical Document Reference')
    effective_date = fields.Date()

    @api.constrains('fluid_type_id', 'company_id')
    def _check_type(self):
        for rec in self:
            scope(rec, rec.fluid_type_id)
            if not rec.fluid_type_id.category_id:
                raise ValidationError(_('Assign a Fluid Category to this Type first.'))

    def write(self, values):
        # Once approved on a product, technical changes require a new spec revision.
        technical = {'company_id', 'fluid_type_id', 'viscosity', 'api_classification', 'acea_classification', 'iso_grade', 'oem_approval'}
        if technical.intersection(values) and self.env['fleetone.fluid.product'].with_context(active_test=False).search_count([('specification_ids', 'in', self.ids)]):
            raise UserError(_('Create a new Specification revision for technical changes after product approval.'))
        return super().write(values)


class FluidProduct(models.Model):
    _name = 'fleetone.fluid.product'
    _inherit = 'fleetone.fluid.master.mixin'
    _description = 'Fluid Product'
    _order = 'code, id'
    _catalogue_code_unique = models.Constraint("UNIQUE(company_id, code)", "Fluid catalogue code must be unique within the company.")
    fluid_type_id = fields.Many2one('fleetone.fluid.type', required=True, ondelete='restrict')
    category_id = fields.Many2one(related='fluid_type_id.category_id', readonly=True)
    specification_ids = fields.Many2many('fleetone.fluid.specification', string='Approved Specifications')
    brand = fields.Char(string='Manufacturer / Brand')
    supplier_id = fields.Many2one('res.partner', ondelete='restrict')
    uom_id = fields.Many2one('uom.uom', required=True, ondelete='restrict', string='Consumption UoM')
    pack_quantity = fields.Float(default=1, string='Pack Quantity in Consumption UoM')
    part_id = fields.Many2one('fleetone.part', ondelete='restrict', string='Inventory Part')
    approval_reference = fields.Char(string='Approval / TDS Evidence Reference')
    approved = fields.Boolean(default=False, string='Approved for Use')

    @api.constrains('fluid_type_id', 'company_id', 'specification_ids', 'part_id', 'uom_id', 'pack_quantity', 'approved', 'approval_reference', 'supplier_id')
    def _check_product(self):
        for rec in self:
            scope(rec, rec.fluid_type_id)
            scope(rec, rec.supplier_id)
            if not rec.fluid_type_id.category_id:
                raise ValidationError(_('Fluid Product requires a classified Fluid Type.'))
            if not math.isfinite(rec.pack_quantity) or rec.pack_quantity <= 0:
                raise ValidationError(_('Pack Quantity must be positive and finite.'))
            if not rec.uom_id._has_common_reference(rec.fluid_type_id.uom_id):
                raise ValidationError(_('Product and Type consumption UoMs must be compatible.'))
            for spec in rec.specification_ids:
                scope(rec, spec)
                if spec.fluid_type_id != rec.fluid_type_id:
                    raise ValidationError(_('All approved specifications must belong to this Fluid Type.'))
            if rec.approved and (not rec.specification_ids or not (rec.approval_reference or '').strip()):
                raise ValidationError(_('Approval requires at least one Specification and an evidence reference.'))
            if rec.part_id:
                if not rec.company_id or rec.part_id.company_id != rec.company_id:
                    raise ValidationError(_('An inventory-linked product must have the same company as its Part.'))
                if rec.part_id.uom_id != rec.uom_id:
                    raise ValidationError(_('Product consumption UoM must equal the Inventory Part stock UoM.'))

    def write(self, values):
        if {'fluid_type_id', 'company_id', 'part_id', 'uom_id'}.intersection(values):
            if self.env['fleetone.fluid.ticket'].with_context(active_test=False).search_count([('fluid_product_id', 'in', self.ids)]):
                raise UserError(_('Create a new Fluid Product instead of changing the identity/UoM of a used product.'))
        return super().write(values)
