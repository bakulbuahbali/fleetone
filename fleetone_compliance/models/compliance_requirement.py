# -*- coding: utf-8 -*-
"""Compliance Requirement master: what must be satisfied and how it is evidenced."""
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from .common import require_compliance_manager

class FleetOneComplianceRequirement(models.Model):
    _name = 'fleetone.compliance.requirement'
    _description = 'FleetOne Compliance Requirement'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, code, name'
    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one('res.company', index=True, tracking=True, help='Leave empty to share across companies.')
    active = fields.Boolean(default=True, tracking=True)
    category_id = fields.Many2one('fleetone.compliance.category', required=True, ondelete='restrict', tracking=True, domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    target_scope = fields.Selection([('organization', 'Organization / Company'), ('vehicle', 'Unit / Vehicle'), ('driver', 'Driver'), ('employee', 'Employee'), ('contract', 'Contract')], required=True, default='vehicle', tracking=True, index=True)
    evidence_source = fields.Selection([('manual', 'Manual Review'), ('vehicle_license', 'Vehicle License / Permit'), ('driver_license_cert', 'Driver License / Certification'), ('document', 'Document Governance'), ('insurance', 'Insurance'), ('pm', 'Preventive Maintenance'), ('repair', 'Repair / Open Work'), ('recall', 'Recall'), ('traffic_violation', 'Traffic Violation'), ('contract', 'Contract / SLA')], required=True, default='manual', tracking=True, index=True)
    review_frequency_days = fields.Integer(default=30, tracking=True)
    lead_days = fields.Integer(default=30, tracking=True, help='Days before Due Date when the requirement enters warning attention.')
    critical = fields.Boolean(default=False, tracking=True)
    blocking = fields.Boolean(default=False, tracking=True, help='A failed blocking requirement is an operational compliance blocker.')
    legal_reference = fields.Char(tracking=True)
    authority = fields.Char(tracking=True)
    responsible_user_id = fields.Many2one('res.users', tracking=True, domain="[('share','=',False)]", string='Compliance Requirement Owner')
    description = fields.Text()
    checklist_ids = fields.One2many('fleetone.compliance.checklist', 'requirement_id', string='Checklist', copy=True)
    checklist_count = fields.Integer(compute='_compute_counts')
    task_count = fields.Integer(compute='_compute_counts')
    _uniq_requirement_code_company = models.Constraint('UNIQUE(code, company_id)', 'Compliance Requirement code must be unique inside its company scope.')

    @api.depends('checklist_ids')
    def _compute_counts(self):
        Task = self.env['fleetone.compliance.task']
        for rec in self:
            rec.checklist_count = len(rec.checklist_ids)
            rec.task_count = Task.search_count([('requirement_id', '=', rec.id)])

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
        if {'code', 'company_id', 'target_scope', 'evidence_source'}.intersection(vals):
            for rec in self:
                if self.env['fleetone.compliance.task'].search_count([('requirement_id', '=', rec.id)]):
                    raise UserError(_('A Requirement already used by Compliance Tasks cannot change Code, Company, Target Scope, or Evidence Source. Archive and replace it instead.'))
        return super().write(vals)

    @api.constrains('review_frequency_days', 'lead_days')
    def _check_days(self):
        for rec in self:
            if rec.review_frequency_days < 0 or rec.lead_days < 0:
                raise ValidationError(_('Review Frequency and Lead Days cannot be negative.'))

    @api.constrains('category_id', 'company_id')
    def _check_company(self):
        for rec in self:
            if rec.category_id.company_id and rec.category_id.company_id != rec.company_id:
                raise ValidationError(_('Requirement and Category must use the same company scope.'))

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if self.env['fleetone.compliance.task'].search_count([('requirement_id', '=', rec.id)]):
                raise UserError(_('Requirements referenced by Compliance Tasks cannot be deleted. Archive them instead.'))
        return super().unlink()

    def action_open_tasks(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': _('Requirement Tasks'), 'res_model': 'fleetone.compliance.task', 'view_mode': 'list,kanban,form,calendar', 'domain': [('requirement_id', '=', self.id)], 'context': {'default_requirement_id': self.id}}
