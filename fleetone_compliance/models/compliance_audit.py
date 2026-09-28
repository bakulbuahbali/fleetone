# -*- coding: utf-8 -*-
"""Planned Compliance Audit and controlled audit lifecycle."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_auditor, require_compliance_manager, require_compliance_viewer

class FleetOneComplianceAudit(models.Model):
    _name = 'fleetone.compliance.audit'
    _description = 'FleetOne Compliance Audit'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'planned_date desc, id desc'
    name = fields.Char(string='Audit No.', required=True, default='New', readonly=True, copy=False, index=True, tracking=True)
    title = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True, tracking=True)
    active = fields.Boolean(default=True, tracking=True)
    audit_type = fields.Selection([('internal', 'Internal Audit'), ('regulatory', 'Regulatory Audit'), ('safety', 'Safety Audit'), ('maintenance', 'Maintenance Audit'), ('document', 'Document Audit'), ('contract', 'Contract / SLA Audit'), ('other', 'Other')], default='internal', required=True, tracking=True, index=True)
    scope = fields.Selection([('company', 'Company'), ('vehicle', 'Unit / Vehicle'), ('driver', 'Driver'), ('employee', 'Employee'), ('contract', 'Contract'), ('mixed', 'Mixed Scope')], default='company', required=True, tracking=True)
    vehicle_id = fields.Many2one('fleet.vehicle', ondelete='restrict', tracking=True, domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', ondelete='restrict', tracking=True, domain="[('company_id','=',company_id)]")
    employee_id = fields.Many2one('hr.employee', ondelete='restrict', tracking=True, domain="[('company_id','=',company_id)]")
    contract_id = fields.Many2one('fleetone.contract', ondelete='restrict', tracking=True, domain="[('company_id','=',company_id)]")
    lead_auditor_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, tracking=True, domain="[('share','=',False)]")
    auditor_ids = fields.Many2many('res.users', 'fo_comp_audit_user_rel', 'audit_id', 'user_id', string='Audit Team', domain="[('share','=',False)]")
    planned_date = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    actual_start = fields.Datetime(readonly=True, copy=False, tracking=True)
    actual_end = fields.Datetime(readonly=True, copy=False, tracking=True)
    state = fields.Selection([('draft', 'Draft'), ('planned', 'Planned'), ('in_progress', 'In Progress'), ('completed', 'Completed'), ('cancelled', 'Cancelled')], required=True, default='draft', readonly=True, copy=False, tracking=True, index=True)
    objective = fields.Text()
    scope_note = fields.Text()
    conclusion = fields.Text(readonly=True, copy=False)
    score = fields.Float(compute='_compute_results', store=True)
    pass_count = fields.Integer(compute='_compute_results', store=True)
    fail_count = fields.Integer(compute='_compute_results', store=True)
    observation_count = fields.Integer(compute='_compute_results', store=True)
    pending_count = fields.Integer(compute='_compute_results', store=True)
    line_ids = fields.One2many('fleetone.compliance.audit.line', 'audit_id', string='Audit Checklist', copy=True)
    violation_ids = fields.One2many('fleetone.compliance.violation', 'audit_id', string='Findings', readonly=True)
    certification_ids = fields.One2many('fleetone.compliance.certification', 'audit_id', string='Certificates', readonly=True)
    event_ids = fields.One2many('fleetone.compliance.event', 'audit_id', string='Immutable Events', readonly=True, copy=False)
    violation_count = fields.Integer(compute='_compute_counts')
    certification_count = fields.Integer(compute='_compute_counts')
    event_count = fields.Integer(compute='_compute_counts')
    _uniq_audit_name_company = models.Constraint('UNIQUE(name, company_id)', 'Compliance Audit Number must be unique per company.')

    @api.depends('line_ids.result')
    def _compute_results(self):
        for rec in self:
            lines = rec.line_ids
            rec.pass_count = len(lines.filtered(lambda l: l.result == 'pass'))
            rec.fail_count = len(lines.filtered(lambda l: l.result == 'fail'))
            rec.observation_count = len(lines.filtered(lambda l: l.result == 'observation'))
            rec.pending_count = len(lines.filtered(lambda l: l.result == 'pending'))
            scored = lines.filtered(lambda l: l.result not in ('pending', 'not_applicable'))
            rec.score = sum((l.score for l in scored)) / len(scored) if scored else 0.0

    @api.depends('violation_ids', 'certification_ids', 'event_ids')
    def _compute_counts(self):
        for rec in self:
            rec.violation_count = len(rec.violation_ids)
            rec.certification_count = len(rec.certification_ids)
            rec.event_count = len(rec.event_ids)

    @api.constrains('scope', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id', 'company_id')
    def _check_scope(self):
        """Keep single-target scopes unambiguous and company-safe."""
        for rec in self:
            target_by_scope = {'vehicle': rec.vehicle_id, 'driver': rec.driver_id, 'employee': rec.employee_id, 'contract': rec.contract_id}
            if rec.scope in target_by_scope and (not target_by_scope[rec.scope]):
                labels = {'vehicle': _('Unit'), 'driver': _('Driver'), 'employee': _('Employee'), 'contract': _('Contract')}
                raise ValidationError(_('%(scope)s Scope requires a %(scope)s target.', scope=labels[rec.scope]))
            selected = {'vehicle': bool(rec.vehicle_id), 'driver': bool(rec.driver_id), 'employee': bool(rec.employee_id), 'contract': bool(rec.contract_id)}
            if rec.scope == 'company' and any(selected.values()):
                raise ValidationError(_('Company Scope cannot carry a specific Unit, Driver, Employee, or Contract target.'))
            if rec.scope in selected and any((value for key, value in selected.items() if key != rec.scope)):
                raise ValidationError(_('A single-target Audit Scope cannot include other target types. Use Mixed Scope instead.'))
            for target in (rec.vehicle_id, rec.driver_id, rec.employee_id, rec.contract_id):
                if target and 'company_id' in target._fields and target.company_id and (target.company_id != rec.company_id):
                    raise ValidationError(_('Audit targets must belong to the Audit company.'))

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_auditor(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get('state', 'draft') != 'draft':
                raise AccessError(_('Compliance Audits must be created in Draft.'))
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('fleetone.compliance.audit') or 'New'
            prepared.append(vals)
        records = super().create(prepared)
        records._check_scope()
        for rec in records:
            rec._create_event(_('Compliance Audit created.'))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal:
            require_compliance_auditor(self.env)
            if {'state', 'actual_start', 'actual_end', 'conclusion'}.intersection(vals):
                raise AccessError(_('Audit lifecycle/evidence fields can only be changed through workflow actions.'))
            if any((rec.state in ('completed', 'cancelled') for rec in self)) and set(vals) - {'active', 'scope_note'}:
                raise AccessError(_('Completed or Cancelled Audits are locked.'))
            if {'company_id', 'audit_type', 'scope', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id'}.intersection(vals) and any((rec.state == 'in_progress' for rec in self)):
                raise AccessError(_('Audit scope is locked after the Audit starts.'))
        result = super().write(vals)
        self._check_scope()
        return result

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'draft' or rec.line_ids or rec.event_ids.filtered(lambda e: e.event_type != 'created'):
                raise UserError(_('Only empty Draft Audits may be deleted.'))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _create_event(self, message, detail=None):
        self.ensure_one()
        return self.env['fleetone.compliance.event'].sudo().with_context(**internal_context()).create({'company_id': self.company_id.id, 'event_type': 'audit', 'audit_id': self.id, 'event_datetime': fields.Datetime.now(), 'user_id': self.env.user.id, 'message': message, 'detail': detail or False})

    def action_plan(self):
        require_compliance_auditor(self.env)
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only Draft Audits can be planned.'))
            rec._internal_write({'state': 'planned'})
            rec._create_event(_('Compliance Audit planned.'))
        return True

    def _prepare_task_checklist_line_vals(self, task):
        """Build auditable line values from one open Compliance Task.

        A Requirement may define several checklist questions. Audits expand them
        into individual evidence lines; requirements without a checklist still
        produce one requirement-level line so no Task silently disappears.
        """
        self.ensure_one()
        checklist_items = task.requirement_id.checklist_ids.filtered(
            lambda item: item.active
        ).sorted(key=lambda item: (item.sequence, item.id))
        if checklist_items:
            return [
                {
                    'audit_id': self.id,
                    'task_id': task.id,
                    'requirement_id': task.requirement_id.id,
                    'checklist_id': item.id,
                    'sequence': item.sequence,
                }
                for item in checklist_items
            ]
        return [
            {
                'audit_id': self.id,
                'task_id': task.id,
                'requirement_id': task.requirement_id.id,
            }
        ]

    def action_prepare_lines(self):
        require_compliance_auditor(self.env)
        for rec in self:
            if rec.state not in ('draft', 'planned'):
                raise UserError(_('Audit checklist can only be prepared before the Audit starts.'))
            if rec.line_ids:
                raise UserError(_('Audit already has checklist lines. Add or remove them explicitly if changes are required.'))
            Task = self.env['fleetone.compliance.task']
            domain = [('company_id', '=', rec.company_id.id), ('state', '!=', 'closed')]
            if rec.scope == 'vehicle' and rec.vehicle_id:
                domain.append(('vehicle_id', '=', rec.vehicle_id.id))
            elif rec.scope == 'driver' and rec.driver_id:
                domain.append(('driver_id', '=', rec.driver_id.id))
            elif rec.scope == 'employee' and rec.employee_id:
                domain.append(('employee_id', '=', rec.employee_id.id))
            elif rec.scope == 'contract' and rec.contract_id:
                domain.append(('contract_id', '=', rec.contract_id.id))
            tasks = Task.search(domain, order='priority desc, due_date, id')
            if not tasks:
                raise UserError(_('No open Compliance Tasks match this Audit scope.'))
            line_values = []
            for task in tasks:
                line_values.extend(rec._prepare_task_checklist_line_vals(task))
            self.env['fleetone.compliance.audit.line'].create(line_values)
            rec._create_event(
                _('Audit checklist prepared from open Compliance Tasks.'),
                _('%s line(s) created.') % len(line_values),
            )
        return True

    def action_start(self):
        require_compliance_auditor(self.env)
        for rec in self:
            if rec.state != 'planned':
                raise UserError(_('Only Planned Audits can be started.'))
            if not rec.line_ids:
                raise UserError(_('Prepare or add at least one Audit Line before starting.'))
            rec._internal_write({'state': 'in_progress', 'actual_start': fields.Datetime.now()})
            rec._create_event(_('Compliance Audit started.'))
        return True

    def action_complete(self):
        require_compliance_auditor(self.env)
        conclusion = (self.env.context.get('compliance_audit_conclusion') or '').strip()
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError(_('Only In Progress Audits can be completed.'))
            if rec.pending_count:
                raise UserError(_('Resolve every Pending Audit Line before completion.'))
            rec._internal_write({'state': 'completed', 'actual_end': fields.Datetime.now(), 'conclusion': conclusion or rec.scope_note or _('Audit completed.')})
            rec._create_event(_('Compliance Audit completed.'))
        return True

    def action_cancel(self):
        require_compliance_manager(self.env)
        reason = (self.env.context.get('compliance_cancel_reason') or '').strip()
        if not reason:
            raise ValidationError(_('A cancellation reason is required.'))
        for rec in self:
            if rec.state in ('completed', 'cancelled'):
                raise UserError(_('Terminal Audits cannot be cancelled again.'))
            rec._internal_write({'state': 'cancelled', 'actual_end': fields.Datetime.now(), 'conclusion': reason})
            rec._create_event(_('Compliance Audit cancelled.'), reason)
        return True

    def action_open_cancel_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Cancel Compliance Audit'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'audit_cancel', 'default_audit_id': self.id}}

    def action_issue_certificate(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        if self.state != 'completed':
            raise UserError(_('Complete the Audit before issuing a Compliance Certificate.'))
        return {'type': 'ir.actions.act_window', 'name': _('Issue Compliance Certificate'), 'res_model': 'fleetone.compliance.certification', 'view_mode': 'form', 'target': 'current', 'context': {'default_company_id': self.company_id.id, 'default_audit_id': self.id, 'default_vehicle_id': self.vehicle_id.id if self.vehicle_id else False, 'default_driver_id': self.driver_id.id if self.driver_id else False, 'default_employee_id': self.employee_id.id if self.employee_id else False, 'default_contract_id': self.contract_id.id if self.contract_id else False, 'default_name': self.title}}

    def action_open_violations(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Audit Findings'), 'res_model': 'fleetone.compliance.violation', 'view_mode': 'list,kanban,form,calendar,pivot,graph', 'domain': [('audit_id', '=', self.id)], 'context': {'default_audit_id': self.id, 'default_company_id': self.company_id.id}}

    def action_open_certificates(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Audit Certificates'), 'res_model': 'fleetone.compliance.certification', 'view_mode': 'list,form', 'domain': [('audit_id', '=', self.id)]}

    def action_open_target(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        target = self.vehicle_id or self.driver_id or self.employee_id or self.contract_id
        if not target:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Audit Target'), 'res_model': target._name, 'res_id': target.id, 'view_mode': 'form', 'target': 'current'}

    def action_print_audit(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return self.env.ref('fleetone_compliance.action_report_compliance_audit').report_action(self)

