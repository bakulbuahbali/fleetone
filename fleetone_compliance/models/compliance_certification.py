# -*- coding: utf-8 -*-
"""Formal Compliance Certificate issued from verified evidence/audit."""
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_manager, require_compliance_viewer

class FleetOneComplianceCertification(models.Model):
    _name = 'fleetone.compliance.certification'
    _description = 'FleetOne Compliance Certification'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_end desc, id desc'
    name = fields.Char(required=True, tracking=True, index=True)
    certificate_number = fields.Char(required=True, default='New', readonly=True, copy=False, index=True, tracking=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True, tracking=True)
    active = fields.Boolean(default=True)
    category_id = fields.Many2one('fleetone.compliance.category', ondelete='restrict', tracking=True, domain="['|',('company_id','=',False),('company_id','=',company_id)]")
    audit_id = fields.Many2one('fleetone.compliance.audit', ondelete='set null', tracking=True, index=True)
    vehicle_id = fields.Many2one('fleet.vehicle', ondelete='restrict', tracking=True, index=True, domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', ondelete='restrict', tracking=True, index=True, domain="[('company_id','=',company_id)]")
    employee_id = fields.Many2one('hr.employee', ondelete='restrict', tracking=True, index=True, domain="[('company_id','=',company_id)]")
    contract_id = fields.Many2one('fleetone.contract', ondelete='restrict', tracking=True, index=True, domain="[('company_id','=',company_id)]")
    issuer = fields.Char(tracking=True)
    issue_date = fields.Date(readonly=True, copy=False, index=True)
    date_start = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    date_end = fields.Date(required=True, default=lambda self: fields.Date.context_today(self) + timedelta(days=365), tracking=True, index=True)
    state = fields.Selection([('draft', 'Draft'), ('issued', 'Issued'), ('suspended', 'Suspended'), ('revoked', 'Revoked'), ('expired', 'Expired')], required=True, default='draft', readonly=True, copy=False, tracking=True, index=True)
    certificate_scope = fields.Text()
    note = fields.Text()
    suspension_reason = fields.Text(readonly=True, copy=False)
    revocation_reason = fields.Text(readonly=True, copy=False)
    attachment_ids = fields.Many2many('ir.attachment', 'fo_comp_cert_attach_rel', 'cert_id', 'attachment_id', string='Certificate Evidence')
    event_ids = fields.One2many('fleetone.compliance.event', 'certification_id', readonly=True, copy=False)
    is_expired = fields.Boolean(compute='_compute_expiry')
    days_to_expire = fields.Integer(compute='_compute_expiry')
    event_count = fields.Integer(compute='_compute_event_count')
    _uniq_certificate_number_company = models.Constraint('UNIQUE(certificate_number, company_id)', 'Compliance Certificate Number must be unique per company.')

    @api.depends('date_end', 'state')
    def _compute_expiry(self):
        today = fields.Date.context_today(self)
        for rec in self:
            rec.days_to_expire = (rec.date_end - today).days if rec.date_end else 0
            rec.is_expired = bool(rec.date_end and rec.date_end < today)

    @api.depends('event_ids')
    def _compute_event_count(self):
        for rec in self:
            rec.event_count = len(rec.event_ids)

    @api.constrains('date_start', 'date_end')
    def _check_dates(self):
        for rec in self:
            if rec.date_end < rec.date_start:
                raise ValidationError(_('Certificate End Date cannot be before Start Date.'))

    @api.constrains('company_id', 'audit_id', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id')
    def _check_company(self):
        for rec in self:
            for target in (rec.audit_id, rec.vehicle_id, rec.driver_id, rec.employee_id, rec.contract_id):
                if target and 'company_id' in target._fields and target.company_id and (target.company_id != rec.company_id):
                    raise ValidationError(_('Certificate source/target must belong to the same company.'))

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_manager(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get('state', 'draft') != 'draft':
                raise AccessError(_('Certificates must be created Draft.'))
            if vals.get('certificate_number', 'New') == 'New':
                vals['certificate_number'] = self.env['ir.sequence'].next_by_code('fleetone.compliance.certification') or 'New'
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company()
        for rec in records:
            rec._event(_('Compliance Certificate draft created.'))
        return records

    def write(self, vals):
        require_compliance_manager(self.env)
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal and {'state', 'issue_date', 'suspension_reason', 'revocation_reason'}.intersection(vals):
            raise AccessError(_('Certificate lifecycle fields can only be changed through actions.'))
        if not internal and any((rec.state in ('revoked', 'expired') for rec in self)) and set(vals) - {'active', 'attachment_ids', 'note'}:
            raise AccessError(_('Revoked/Expired Certificates are locked.'))
        result = super().write(vals)
        self._check_company()
        return result

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'draft' or len(rec.event_ids) > 1:
                raise UserError(_('Only newly Draft Certificates may be deleted.'))
        return super().unlink()

    def _iw(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _event(self, message, detail=None):
        self.ensure_one()
        return self.env['fleetone.compliance.event'].sudo().with_context(**internal_context()).create({'company_id': self.company_id.id, 'event_type': 'certificate', 'certification_id': self.id, 'event_datetime': fields.Datetime.now(), 'user_id': self.env.user.id, 'message': message, 'detail': detail or False})

    def action_issue(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only Draft Certificates can be issued.'))
            if rec.audit_id and rec.audit_id.state != 'completed':
                raise ValidationError(_('The linked Audit must be Completed before issuing this Certificate.'))
            rec._iw({'state': 'issued', 'issue_date': fields.Date.context_today(rec)})
            rec._event(_('Compliance Certificate issued.'))
        return True

    def action_suspend(self):
        require_compliance_manager(self.env)
        reason = (self.env.context.get('compliance_suspension_reason') or '').strip()
        if not reason:
            raise ValidationError(_('A suspension reason is required.'))
        for rec in self:
            if rec.state != 'issued':
                raise UserError(_('Only Issued Certificates can be suspended.'))
            rec._iw({'state': 'suspended', 'suspension_reason': reason})
            rec._event(_('Compliance Certificate suspended.'), reason)
        return True

    def action_resume(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'suspended':
                raise UserError(_('Only Suspended Certificates can be resumed.'))
            if rec.is_expired:
                raise UserError(_('An expired Certificate cannot be resumed.'))
            rec._iw({'state': 'issued', 'suspension_reason': False})
            rec._event(_('Compliance Certificate resumed.'))
        return True

    def action_revoke(self):
        require_compliance_manager(self.env)
        reason = (self.env.context.get('compliance_revocation_reason') or '').strip()
        if not reason:
            raise ValidationError(_('A revocation reason is required.'))
        for rec in self:
            if rec.state not in ('issued', 'suspended'):
                raise UserError(_('Only Issued/Suspended Certificates can be revoked.'))
            rec._iw({'state': 'revoked', 'revocation_reason': reason})
            rec._event(_('Compliance Certificate revoked.'), reason)
        return True

    def action_open_suspend_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Suspend Compliance Certificate'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'certificate_suspend', 'default_certification_id': self.id}}

    def action_open_revoke_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Revoke Compliance Certificate'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'certificate_revoke', 'default_certification_id': self.id}}

    def action_open_audit(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        if not self.audit_id:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Audit'), 'res_model': 'fleetone.compliance.audit', 'res_id': self.audit_id.id, 'view_mode': 'form', 'target': 'current'}

    def action_print_certificate(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return self.env.ref('fleetone_compliance.action_report_compliance_certificate').report_action(self)

    @api.model
    def _cron_expire_certificates(self):
        today = fields.Date.context_today(self)
        expired = self.search([('state', 'in', ('issued', 'suspended')), ('date_end', '<', today)])
        for rec in expired:
            rec._iw({'state': 'expired'})
            rec._event(_('Compliance Certificate expired automatically.'))
        return True

