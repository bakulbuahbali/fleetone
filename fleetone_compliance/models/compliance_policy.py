# -*- coding: utf-8 -*-
"""Controlled compliance policy/SOP publication lifecycle."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_manager, require_compliance_viewer

class FleetOneCompliancePolicy(models.Model):
    _name = 'fleetone.compliance.policy'
    _description = 'FleetOne Compliance Policy / SOP'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'code, version desc, id desc'
    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    version = fields.Char(required=True, default='1.0', tracking=True, index=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True, tracking=True)
    active = fields.Boolean(default=True)
    category_id = fields.Many2one('fleetone.compliance.category', ondelete='restrict', tracking=True, domain="['|',('company_id','=',False),('company_id','=',company_id)]")
    policy_type = fields.Selection([('policy', 'Policy'), ('sop', 'Standard Operating Procedure'), ('standard', 'Standard'), ('regulation', 'Internal Regulation'), ('guideline', 'Guideline')], default='policy', required=True, tracking=True)
    owner_user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, tracking=True, domain="[('share','=',False)]")
    approver_user_id = fields.Many2one('res.users', readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    effective_date = fields.Date(tracking=True, index=True)
    review_date = fields.Date(tracking=True, index=True)
    state = fields.Selection([('draft', 'Draft'), ('approved', 'Approved'), ('active', 'Active'), ('superseded', 'Superseded'), ('retired', 'Retired')], required=True, default='draft', readonly=True, copy=False, tracking=True, index=True)
    purpose = fields.Text()
    content = fields.Html(sanitize=True)
    change_summary = fields.Text()
    attachment_ids = fields.Many2many('ir.attachment', 'fo_comp_policy_attach_rel', 'policy_id', 'attachment_id', string='Controlled Attachments')
    event_ids = fields.One2many('fleetone.compliance.event', 'policy_id', readonly=True, copy=False)
    event_count = fields.Integer(compute='_compute_event_count')
    _uniq_policy_code_version_company = models.Constraint('UNIQUE(code, version, company_id)', 'Policy Code + Version must be unique per company.')

    @api.depends('event_ids')
    def _compute_event_count(self):
        for rec in self:
            rec.event_count = len(rec.event_ids)

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_manager(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            vals['code'] = (vals.get('code') or '').strip().upper()
            if vals.get('state', 'draft') != 'draft':
                raise AccessError(_('Policies must be created Draft.'))
            prepared.append(vals)
        records = super().create(prepared)
        for rec in records:
            rec._event(_('Compliance Policy / SOP created.'))
        return records

    def write(self, vals):
        require_compliance_manager(self.env)
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal and {'state', 'approver_user_id', 'approved_at'}.intersection(vals):
            raise AccessError(_('Policy lifecycle fields can only be changed through actions.'))
        if not internal and any((rec.state in ('active', 'superseded', 'retired') for rec in self)) and set(vals) - {'active', 'review_date', 'attachment_ids'}:
            raise AccessError(_('Published Policy versions are locked. Create a new version instead.'))
        if 'code' in vals:
            vals['code'] = (vals.get('code') or '').strip().upper()
        return super().write(vals)

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'draft' or len(rec.event_ids) > 1:
                raise UserError(_('Only newly Draft Policies may be deleted.'))
        return super().unlink()

    def _iw(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _event(self, message, detail=None):
        self.ensure_one()
        return self.env['fleetone.compliance.event'].sudo().with_context(**internal_context()).create({'company_id': self.company_id.id, 'event_type': 'policy', 'policy_id': self.id, 'event_datetime': fields.Datetime.now(), 'user_id': self.env.user.id, 'message': message, 'detail': detail or False})

    def action_approve(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only Draft Policies can be approved.'))
            if not (rec.content or rec.attachment_ids):
                raise ValidationError(_('Provide Policy content or a controlled attachment before approval.'))
            rec._iw({'state': 'approved', 'approver_user_id': self.env.user.id, 'approved_at': fields.Datetime.now()})
            rec._event(_('Compliance Policy approved.'))
        return True

    def action_activate(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'approved':
                raise UserError(_('Only Approved Policies can be activated.'))
            rec._iw({'state': 'active', 'effective_date': rec.effective_date or fields.Date.context_today(rec)})
            rec._event(_('Compliance Policy activated.'))
        return True

    def action_supersede(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'active':
                raise UserError(_('Only Active Policies can be superseded.'))
            rec._iw({'state': 'superseded'})
            rec._event(_('Compliance Policy superseded.'))
        return True

    def action_retire(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state not in ('approved', 'active', 'superseded'):
                raise UserError(_('Policy cannot be retired from this state.'))
            rec._iw({'state': 'retired'})
            rec._event(_('Compliance Policy retired.'))
        return True

    def action_new_version(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('New Policy Version'), 'res_model': 'fleetone.compliance.policy', 'view_mode': 'form', 'target': 'current', 'context': {'default_name': self.name, 'default_code': self.code, 'default_company_id': self.company_id.id, 'default_category_id': self.category_id.id if self.category_id else False, 'default_policy_type': self.policy_type, 'default_purpose': self.purpose}}

