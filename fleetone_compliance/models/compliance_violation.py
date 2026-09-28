# -*- coding: utf-8 -*-
"""Compliance finding / non-conformity with corrective-action lifecycle."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_manager, require_compliance_officer, require_compliance_viewer

class FleetOneComplianceViolation(models.Model):
    _name = 'fleetone.compliance.violation'
    _description = 'FleetOne Compliance Finding'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'detected_date desc, severity desc, id desc'
    name = fields.Char(string='Finding No.', required=True, default='New', readonly=True, copy=False, index=True, tracking=True)
    title = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True, tracking=True)
    active = fields.Boolean(default=True, tracking=True)
    requirement_id = fields.Many2one('fleetone.compliance.requirement', ondelete='restrict', index=True, tracking=True)
    task_id = fields.Many2one('fleetone.compliance.task', ondelete='set null', index=True, tracking=True)
    audit_id = fields.Many2one('fleetone.compliance.audit', ondelete='set null', index=True, tracking=True)
    audit_line_id = fields.Many2one('fleetone.compliance.audit.line', ondelete='set null', index=True, readonly=True, copy=False)
    vehicle_id = fields.Many2one('fleet.vehicle', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    employee_id = fields.Many2one('hr.employee', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    contract_id = fields.Many2one('fleetone.contract', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    detected_date = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    due_date = fields.Date(tracking=True, index=True)
    severity = fields.Selection([('minor', 'Minor'), ('major', 'Major'), ('critical', 'Critical')], required=True, default='major', tracking=True, index=True)
    owner_user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, tracking=True, domain="[('share','=',False)]")
    state = fields.Selection([('open', 'Open'), ('investigating', 'Investigating'), ('action_plan', 'Corrective Action'), ('verification', 'Verification'), ('closed', 'Closed'), ('waived', 'Waived')], required=True, default='open', readonly=True, copy=False, tracking=True, index=True)
    description = fields.Text(required=True)
    root_cause = fields.Text()
    corrective_action = fields.Text()
    verification_note = fields.Text(readonly=True, copy=False)
    resolution_note = fields.Text(readonly=True, copy=False)
    closed_at = fields.Datetime(readonly=True, copy=False)
    closed_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    waiver_reason = fields.Text(readonly=True, copy=False)
    attachment_ids = fields.Many2many('ir.attachment', 'fo_comp_find_attach_rel', 'finding_id', 'attachment_id', string='Evidence')
    event_ids = fields.One2many('fleetone.compliance.event', 'violation_id', readonly=True, copy=False)
    event_count = fields.Integer(compute='_compute_event_count')
    is_overdue = fields.Boolean(compute='_compute_is_overdue')
    _uniq_finding_name_company = models.Constraint('UNIQUE(name, company_id)', 'Compliance Finding Number must be unique per company.')

    @api.depends('event_ids')
    def _compute_event_count(self):
        for rec in self:
            rec.event_count = len(rec.event_ids)

    @api.depends('due_date', 'state')
    def _compute_is_overdue(self):
        today = fields.Date.context_today(self)
        for rec in self:
            rec.is_overdue = bool(rec.due_date and rec.due_date < today and (rec.state not in ('closed', 'waived')))

    @api.onchange('task_id')
    def _onchange_task(self):
        for rec in self:
            if rec.task_id:
                rec.requirement_id = rec.requirement_id or rec.task_id.requirement_id
                rec.vehicle_id = rec.vehicle_id or rec.task_id.vehicle_id
                rec.driver_id = rec.driver_id or rec.task_id.driver_id
                rec.employee_id = rec.employee_id or rec.task_id.employee_id
                rec.contract_id = rec.contract_id or rec.task_id.contract_id
                rec.company_id = rec.task_id.company_id

    @api.constrains('company_id', 'task_id', 'audit_id', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id')
    def _check_company(self):
        for rec in self:
            for target in (rec.task_id, rec.audit_id, rec.vehicle_id, rec.driver_id, rec.employee_id, rec.contract_id):
                if target and 'company_id' in target._fields and target.company_id and (target.company_id != rec.company_id):
                    raise ValidationError(_('Finding source/target must belong to the same company.'))

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_officer(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get('state', 'open') != 'open':
                raise AccessError(_('Compliance Findings must be created Open.'))
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('fleetone.compliance.violation') or 'New'
            if vals.get('task_id'):
                task = self.env['fleetone.compliance.task'].browse(vals['task_id'])
                vals.setdefault('company_id', task.company_id.id)
                vals.setdefault('requirement_id', task.requirement_id.id)
                vals.setdefault('vehicle_id', task.vehicle_id.id if task.vehicle_id else False)
                vals.setdefault('driver_id', task.driver_id.id if task.driver_id else False)
                vals.setdefault('employee_id', task.employee_id.id if task.employee_id else False)
                vals.setdefault('contract_id', task.contract_id.id if task.contract_id else False)
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company()
        for rec in records:
            rec._event(_('Compliance Finding created.'))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal:
            require_compliance_officer(self.env)
            if {'state', 'verification_note', 'resolution_note', 'closed_at', 'closed_by_id', 'waiver_reason'}.intersection(vals):
                raise AccessError(_('Finding lifecycle/evidence fields can only be changed through actions.'))
            if any((rec.state in ('closed', 'waived') for rec in self)) and set(vals) - {'active', 'attachment_ids'}:
                raise AccessError(_('Closed/Waived Findings are locked.'))
        result = super().write(vals)
        self._check_company()
        return result

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'open' or rec.event_ids.filtered(lambda e: e.message != _('Compliance Finding created.')):
                raise UserError(_('Only new Open Findings without lifecycle evidence may be deleted.'))
        return super().unlink()

    def _iw(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _event(self, message, detail=None):
        self.ensure_one()
        return self.env['fleetone.compliance.event'].sudo().with_context(**internal_context()).create({'company_id': self.company_id.id, 'event_type': 'finding', 'violation_id': self.id, 'event_datetime': fields.Datetime.now(), 'user_id': self.env.user.id, 'message': message, 'detail': detail or False})

    def action_investigate(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state != 'open':
                raise UserError(_('Only Open Findings can enter Investigation.'))
            rec._iw({'state': 'investigating'})
            rec._event(_('Finding investigation started.'))
        return True

    def action_action_plan(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state not in ('open', 'investigating'):
                raise UserError(_('Finding cannot enter Corrective Action from this state.'))
            if not (rec.corrective_action or '').strip():
                raise ValidationError(_('Document the Corrective Action first.'))
            rec._iw({'state': 'action_plan'})
            rec._event(_('Corrective Action plan recorded.'), rec.corrective_action)
        return True

    def action_verify(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state != 'action_plan':
                raise UserError(_('Only Findings in Corrective Action can enter Verification.'))
            rec._iw({'state': 'verification'})
            rec._event(_('Finding moved to Verification.'))
        return True

    def action_close(self):
        require_compliance_manager(self.env)
        note = (self.env.context.get('compliance_resolution_note') or '').strip()
        if not note:
            raise ValidationError(_('A verification / resolution note is required.'))
        for rec in self:
            if rec.state != 'verification':
                raise UserError(_('Only Verified Findings can be closed.'))
            rec._iw({'state': 'closed', 'verification_note': note, 'resolution_note': note, 'closed_at': fields.Datetime.now(), 'closed_by_id': self.env.user.id})
            rec._event(_('Compliance Finding closed.'), note)
        return True

    def action_waive(self):
        require_compliance_manager(self.env)
        reason = (self.env.context.get('compliance_waiver_reason') or '').strip()
        if not reason:
            raise ValidationError(_('A waiver reason is required.'))
        for rec in self:
            if rec.state in ('closed', 'waived'):
                raise UserError(_('Terminal Findings cannot be waived again.'))
            rec._iw({'state': 'waived', 'waiver_reason': reason, 'closed_at': fields.Datetime.now(), 'closed_by_id': self.env.user.id})
            rec._event(_('Compliance Finding waived.'), reason)
        return True

    def action_open_close_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Close Compliance Finding'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'finding_close', 'default_violation_id': self.id}}

    def action_open_waive_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Waive Compliance Finding'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'finding_waive', 'default_violation_id': self.id}}

    def action_open_task(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        if not self.task_id:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Task'), 'res_model': 'fleetone.compliance.task', 'res_id': self.task_id.id, 'view_mode': 'form', 'target': 'current'}

    def action_open_audit(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        if not self.audit_id:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Audit'), 'res_model': 'fleetone.compliance.audit', 'res_id': self.audit_id.id, 'view_mode': 'form', 'target': 'current'}

    def action_open_events(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Finding Events'), 'res_model': 'fleetone.compliance.event', 'view_mode': 'list,form', 'domain': [('violation_id', '=', self.id)]}

