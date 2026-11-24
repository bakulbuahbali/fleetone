# -*- coding: utf-8 -*-
"""Human-readable Compliance Category master."""
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import require_compliance_manager

class FleetOneComplianceCategory(models.Model):
    _name = 'fleetone.compliance.category'
    _description = 'FleetOne Compliance Category'
    _order = 'sequence, code, name'
    name = fields.Char(required=True, translate=True, index="trigram")
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one('res.company', index=True, help='Leave empty to share across companies.')
    active = fields.Boolean(default=True)
    category_type = fields.Selection([('regulatory', 'Regulatory'), ('safety', 'Safety'), ('maintenance', 'Maintenance'), ('operational', 'Operational'), ('contractual', 'Contractual / SLA'), ('insurance', 'Insurance'), ('environmental', 'Environmental'), ('documentary', 'Documentary'), ('other', 'Other')], required=True, default='regulatory', index=True)
    criticality = fields.Selection([('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], default='medium', required=True, index=True)
    description = fields.Text()
    requirement_count = fields.Integer(compute='_compute_requirement_count')
    _uniq_category_code_company = models.Constraint('UNIQUE(code, company_id)', 'Compliance Category code must be unique inside its company scope.')

    @api.depends()
    def _compute_requirement_count(self):
        Requirement = self.env['fleetone.compliance.requirement']
        for rec in self:
            rec.requirement_count = Requirement.search_count([('category_id', '=', rec.id)])

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_manager(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            vals['code'] = (vals.get('code') or '').strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        require_compliance_manager(self.env)
        vals = dict(vals)
        if 'code' in vals:
            vals['code'] = (vals.get('code') or '').strip().upper()
        if {'code', 'company_id'}.intersection(vals):
            for rec in self:
                if self.env['fleetone.compliance.requirement'].search_count([('category_id', '=', rec.id)]):
                    raise UserError(_('Referenced Compliance Categories cannot change Code or Company. Archive them instead.'))
        return super().write(vals)

    @api.constrains('code')
    def _check_code(self):
        for rec in self:
            if not rec.code:
                raise ValidationError(_('Compliance Category Code is required.'))

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if self.env['fleetone.compliance.requirement'].search_count([('category_id', '=', rec.id)]):
                raise UserError(_('Referenced Compliance Categories cannot be deleted. Archive them instead.'))
        return super().unlink()

    def action_open_requirements(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Requirements'), 'res_model': 'fleetone.compliance.requirement', 'view_mode': 'list,form', 'domain': [('category_id', '=', self.id)], 'context': {'default_category_id': self.id}}
