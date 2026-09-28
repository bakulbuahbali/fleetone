# -*- coding: utf-8 -*-
"""Compliance Task: a time-bounded requirement applied to one business target."""
import logging
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_manager, require_compliance_officer, require_compliance_viewer
_logger = logging.getLogger(__name__)

class FleetOneComplianceTask(models.Model):
    _name = 'fleetone.compliance.task'
    _description = 'FleetOne Compliance Task'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date, priority desc, id desc'
    name = fields.Char(string='Compliance Task No.', required=True, default='New', readonly=True, copy=False, index=True, tracking=True)
    title = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True, tracking=True)
    active = fields.Boolean(default=True, tracking=True)
    requirement_id = fields.Many2one('fleetone.compliance.requirement', required=True, ondelete='restrict', index=True, tracking=True, domain="['|', ('company_id','=',False), ('company_id','=',company_id)]")
    category_id = fields.Many2one('fleetone.compliance.category', related='requirement_id.category_id', store=True, readonly=True, index=True)
    target_scope = fields.Selection(related='requirement_id.target_scope', store=True, readonly=True, index=True)
    evidence_source = fields.Selection(related='requirement_id.evidence_source', store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string='Unit', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    employee_id = fields.Many2one('hr.employee', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    contract_id = fields.Many2one('fleetone.contract', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    target_name = fields.Char(compute='_compute_target_name', store=True, index=True)
    assigned_user_id = fields.Many2one('res.users', string='Compliance Owner', required=True, default=lambda self: self.env.user, ondelete='restrict', tracking=True, domain="[('share','=',False)]")
    reviewer_user_id = fields.Many2one('res.users', string='Reviewer', tracking=True, domain="[('share','=',False)]")
    priority = fields.Selection([('0', 'Normal'), ('1', 'Important'), ('2', 'Urgent'), ('3', 'Critical')], default='0', required=True, tracking=True)
    due_date = fields.Date(required=True, default=fields.Date.context_today, tracking=True, index=True)
    next_review_date = fields.Date(readonly=True, copy=False, index=True)
    evaluated_at = fields.Datetime(readonly=True, copy=False, tracking=True)
    reviewed_at = fields.Datetime(readonly=True, copy=False, tracking=True)
    closed_at = fields.Datetime(readonly=True, copy=False, tracking=True)
    is_overdue = fields.Boolean(compute='_compute_live_status')
    days_to_due = fields.Integer(compute='_compute_live_status')
    attention_state = fields.Selection([('normal', 'Normal'), ('due_soon', 'Due Soon'), ('overdue', 'Overdue'), ('failed', 'Failed / Blocker')], compute='_compute_live_status')
    state = fields.Selection([('draft', 'Draft'), ('pending', 'Pending Evidence'), ('in_review', 'In Review'), ('compliant', 'Compliant'), ('non_compliant', 'Non-Compliant'), ('waived', 'Waived'), ('closed', 'Closed')], required=True, default='draft', readonly=True, copy=False, tracking=True, index=True)
    evaluation_result = fields.Selection([('unknown', 'Unknown'), ('pass', 'Pass'), ('warning', 'Warning'), ('fail', 'Fail'), ('not_applicable', 'Not Applicable')], default='unknown', readonly=True, copy=False, index=True)
    score = fields.Float(default=0.0, readonly=True, copy=False, help='0–100 snapshot produced by the requirement evaluator or reviewer.')
    source_reference = fields.Char(readonly=True, copy=False, index=True)
    evidence_summary = fields.Text(readonly=True, copy=False)
    officer_note = fields.Text(string='Officer Note')
    review_note = fields.Text(readonly=True, copy=False)
    waiver_reason = fields.Text(readonly=True, copy=False)
    attachment_ids = fields.Many2many('ir.attachment', 'fo_comp_task_attach_rel', 'task_id', 'attachment_id', string='Evidence Attachments')
    audit_line_ids = fields.One2many('fleetone.compliance.audit.line', 'task_id', string='Audit Evidence', readonly=True)
    violation_ids = fields.One2many('fleetone.compliance.violation', 'task_id', string='Findings', readonly=True)
    event_ids = fields.One2many('fleetone.compliance.event', 'task_id', string='Immutable Events', readonly=True, copy=False)
    audit_count = fields.Integer(compute='_compute_counts')
    violation_count = fields.Integer(compute='_compute_counts')
    event_count = fields.Integer(compute='_compute_counts')
    open_violation_count = fields.Integer(compute='_compute_counts')
    _uniq_task_name_company = models.Constraint('UNIQUE(name, company_id)', 'Compliance Task Number must be unique per company.')

    @api.depends('target_scope', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id', 'company_id')
    def _compute_target_name(self):
        for rec in self:
            if rec.target_scope == 'organization':
                rec.target_name = rec.company_id.display_name
            elif rec.target_scope == 'vehicle':
                rec.target_name = rec.vehicle_id.display_name
            elif rec.target_scope == 'driver':
                rec.target_name = rec.driver_id.display_name
            elif rec.target_scope == 'employee':
                rec.target_name = rec.employee_id.display_name
            elif rec.target_scope == 'contract':
                rec.target_name = rec.contract_id.display_name
            else:
                rec.target_name = False

    @api.depends('due_date', 'state', 'evaluation_result', 'requirement_id.blocking')
    def _compute_live_status(self):
        today = fields.Date.context_today(self)
        for rec in self:
            rec.days_to_due = (rec.due_date - today).days if rec.due_date else 0
            rec.is_overdue = bool(rec.due_date and rec.due_date < today and (rec.state not in ('compliant', 'waived', 'closed')))
            if rec.evaluation_result == 'fail' and rec.requirement_id.blocking:
                rec.attention_state = 'failed'
            elif rec.is_overdue:
                rec.attention_state = 'overdue'
            elif rec.due_date and rec.days_to_due <= rec.requirement_id.lead_days and (rec.state not in ('compliant', 'waived', 'closed')):
                rec.attention_state = 'due_soon'
            else:
                rec.attention_state = 'normal'

    @api.depends('audit_line_ids', 'violation_ids', 'violation_ids.state', 'event_ids')
    def _compute_counts(self):
        for rec in self:
            rec.audit_count = len(rec.audit_line_ids.mapped('audit_id'))
            rec.violation_count = len(rec.violation_ids)
            rec.open_violation_count = len(rec.violation_ids.filtered(lambda v: v.state not in ('closed', 'waived')))
            rec.event_count = len(rec.event_ids)

    @api.constrains('requirement_id', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id', 'company_id')
    def _check_target_and_company(self):
        for rec in self:
            targets = {'vehicle': rec.vehicle_id, 'driver': rec.driver_id, 'employee': rec.employee_id, 'contract': rec.contract_id}
            selected = [v for v in targets.values() if v]
            if rec.target_scope == 'organization':
                if selected:
                    raise ValidationError(_('Organization requirements cannot carry a Unit, Driver, Employee, or Contract target.'))
            else:
                expected = targets.get(rec.target_scope)
                if not expected or len(selected) != 1:
                    raise ValidationError(_('Compliance Task target must exactly match the Requirement Target Scope.'))
                if 'company_id' in expected._fields and expected.company_id and (expected.company_id != rec.company_id):
                    raise ValidationError(_('Compliance Task and target must belong to the same company.'))
            if rec.requirement_id.company_id and rec.requirement_id.company_id != rec.company_id:
                raise ValidationError(_('Compliance Requirement must be shared or belong to the Task company.'))

    @api.constrains('requirement_id', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id', 'company_id', 'state')
    def _check_semantic_duplicate(self):
        """SQL NULL semantics cannot reliably prevent duplicate organization/optional targets."""
        for rec in self.filtered(lambda x: x.state not in ('closed',)):
            domain = [('id', '!=', rec.id), ('requirement_id', '=', rec.requirement_id.id), ('company_id', '=', rec.company_id.id), ('state', '!=', 'closed')]
            for field_name in ('vehicle_id', 'driver_id', 'employee_id', 'contract_id'):
                value = rec[field_name]
                domain.append((field_name, '=', value.id if value else False))
            if self.search_count(domain):
                raise ValidationError(_('An open Compliance Task already exists for this Requirement and target.'))

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_officer(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get('state', 'draft') != 'draft':
                raise AccessError(_('Compliance Tasks must be created in Draft.'))
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('fleetone.compliance.task') or 'New'
            requirement = self.env['fleetone.compliance.requirement'].browse(vals.get('requirement_id'))
            vals.setdefault('title', requirement.name if requirement else _('Compliance Task'))
            if requirement and requirement.responsible_user_id and (not vals.get('assigned_user_id')):
                vals['assigned_user_id'] = requirement.responsible_user_id.id
            prepared.append(vals)
        records = super().create(prepared)
        records._check_target_and_company()
        records._check_semantic_duplicate()
        for rec in records:
            rec._create_event('created', _('Compliance Task created.'))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal:
            require_compliance_officer(self.env)
            protected = {'state', 'evaluation_result', 'score', 'source_reference', 'evidence_summary', 'evaluated_at', 'reviewed_at', 'closed_at', 'review_note', 'waiver_reason', 'next_review_date'}
            if protected.intersection(vals):
                raise AccessError(_('Compliance lifecycle and evaluated evidence fields can only be changed through workflow actions.'))
            if any((rec.state == 'closed' for rec in self)) and set(vals) - {'active', 'officer_note', 'attachment_ids'}:
                raise AccessError(_('Closed Compliance Tasks are operationally locked.'))
            if {'requirement_id', 'company_id', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id'}.intersection(vals) and any((rec.state not in ('draft', 'pending') for rec in self)):
                raise AccessError(_('Task requirement and target are locked after Review starts.'))
        result = super().write(vals)
        self._check_target_and_company()
        self._check_semantic_duplicate()
        if not internal and vals:
            for rec in self:
                rec._create_event('updated', _('Compliance Task details updated.'), ', '.join(sorted(vals)))
        return result

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'draft' or rec.event_ids.filtered(lambda e: e.event_type not in ('created', 'updated')):
                raise UserError(_('Only Draft Tasks without lifecycle evidence may be deleted.'))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _create_event(self, event_type, message, detail=None):
        self.ensure_one()
        return self.env['fleetone.compliance.event'].sudo().with_context(**internal_context()).create({'company_id': self.company_id.id, 'event_type': event_type, 'task_id': self.id, 'event_datetime': fields.Datetime.now(), 'user_id': self.env.user.id, 'message': message, 'detail': detail or False})

    def action_submit(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only Draft Compliance Tasks can be submitted.'))
            rec._check_target_and_company()
            rec._internal_write({'state': 'pending'})
            rec._create_event('submitted', _('Compliance Task submitted for evidence.'))
        return True

    def action_evaluate(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state not in ('draft', 'pending', 'in_review', 'compliant', 'non_compliant'):
                raise UserError(_('This Compliance Task cannot be evaluated from its current status.'))
            result, score, summary, reference = rec._evaluate_requirement()
            values = {'evaluation_result': result, 'score': score, 'evidence_summary': summary, 'source_reference': reference, 'evaluated_at': fields.Datetime.now()}
            if rec.state == 'draft':
                values['state'] = 'pending'
            rec._internal_write(values)
            rec._create_event('evaluated', _('Compliance evidence evaluated.'), summary)
        return True

    def action_start_review(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state not in ('pending', 'compliant', 'non_compliant'):
                raise UserError(_('Only Pending or evaluated Tasks can enter Review.'))
            rec._internal_write({'state': 'in_review'})
            rec._create_event('reviewed', _('Compliance review started.'))
        return True

    def action_mark_compliant(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state not in ('pending', 'in_review', 'non_compliant'):
                raise UserError(_('Task cannot be marked Compliant from its current status.'))
            next_date = fields.Date.context_today(rec) + timedelta(days=rec.requirement_id.review_frequency_days) if rec.requirement_id.review_frequency_days else False
            rec._internal_write({'state': 'compliant', 'evaluation_result': 'pass', 'score': 100.0, 'reviewed_at': fields.Datetime.now(), 'review_note': rec.env.context.get('compliance_review_note') or rec.officer_note or False, 'next_review_date': next_date})
            rec._create_event('compliant', _('Requirement accepted as Compliant.'))
        return True

    def action_mark_non_compliant(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state not in ('pending', 'in_review', 'compliant'):
                raise UserError(_('Task cannot be marked Non-Compliant from its current status.'))
            rec._internal_write({'state': 'non_compliant', 'evaluation_result': 'fail', 'score': 0.0, 'reviewed_at': fields.Datetime.now(), 'review_note': rec.env.context.get('compliance_review_note') or rec.officer_note or False})
            rec._create_event('non_compliant', _('Requirement marked Non-Compliant.'))
        return True

    def action_waive(self):
        require_compliance_manager(self.env)
        reason = (self.env.context.get('compliance_waiver_reason') or '').strip()
        if not reason:
            raise ValidationError(_('A waiver reason is required.'))
        for rec in self:
            if rec.state == 'closed':
                raise UserError(_('Closed Tasks cannot be waived.'))
            rec._internal_write({'state': 'waived', 'evaluation_result': 'not_applicable', 'waiver_reason': reason, 'reviewed_at': fields.Datetime.now()})
            rec._create_event('waived', _('Requirement waived by Compliance Manager.'), reason)
        return True

    def action_close(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state not in ('compliant', 'non_compliant', 'waived'):
                raise UserError(_('Only reviewed Tasks can be closed.'))
            if rec.open_violation_count:
                raise UserError(_('Resolve or waive open Compliance Findings before closing this Task.'))
            rec._internal_write({'state': 'closed', 'closed_at': fields.Datetime.now()})
            rec._create_event('closed', _('Compliance Task closed.'))
        return True

    def action_reopen(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'closed':
                raise UserError(_('Only Closed Tasks can be reopened.'))
            rec._internal_write({'state': 'pending', 'closed_at': False})
            rec._create_event('reviewed', _('Compliance Task reopened for review.'))
        return True

    def _evaluate_requirement(self):
        """Read owner-safe predecessor summary signals; never mutate predecessor domains."""
        self.ensure_one()
        source = self.evidence_source
        if source == 'manual':
            return ('unknown', 0.0, _('Manual evidence review is required.'), False)
        if source in ('vehicle_license', 'document', 'insurance', 'pm', 'repair', 'recall', 'traffic_violation'):
            if not self.vehicle_id:
                return ('fail', 0.0, _('A Unit target is required for this evaluator.'), False)
            v = self.vehicle_id.sudo()
            if source == 'vehicle_license':
                status = v.fleetone_license_overall_status
                mapping = {'compliant': ('pass', 100.0), 'warning': ('warning', 70.0), 'non_compliant': ('fail', 0.0), 'none': ('fail', 0.0)}
                result, score = mapping.get(status, ('unknown', 0.0))
                return (result, score, _('Vehicle License overall status: %s') % (status or 'none'), v.fleetone_primary_license_id.display_name if v.fleetone_primary_license_id else False)
            if source == 'document':
                bad = int(v.fleetone_document_non_compliant_count or 0)
                expired = int(v.fleetone_document_expired_count or 0)
                result = 'fail' if bad or expired else 'pass'
                score = 0.0 if result == 'fail' else 100.0
                return (result, score, _('Document issues: %(bad)s non-compliant, %(expired)s expired.', bad=bad, expired=expired), False)
            if source == 'insurance':
                policy = v.fleetone_primary_insurance_policy_id
                today = fields.Date.context_today(self)
                ok = bool(policy and policy.state == 'active' and (policy.date_start <= today <= policy.date_end))
                return ('pass' if ok else 'fail', 100.0 if ok else 0.0, _('Active effective primary policy: %s') % policy.display_name if ok else _('No active effective primary insurance policy.'), policy.display_name if policy else False)
            if source == 'pm':
                overdue = int(v.fleetone_pm_overdue_count or 0)
                due = int(v.fleetone_pm_due_count or 0)
                if overdue:
                    return ('fail', 0.0, _('Unit has %s overdue PM schedule(s).') % overdue, False)
                if due:
                    return ('warning', 70.0, _('Unit has %s PM schedule(s) due.') % due, False)
                return ('pass', 100.0, _('No due or overdue PM schedule.'), False)
            if source == 'repair':
                count = int(v.fleetone_open_repair_count or 0)
                return ('warning' if count else 'pass', 70.0 if count else 100.0, _('Open Repair Orders: %s') % count, False)
            if source == 'recall':
                count = int(v.fleetone_open_recall_count or 0)
                return ('fail' if count else 'pass', 0.0 if count else 100.0, _('Open Recall items: %s') % count, False)
            if source == 'traffic_violation':
                count = int(v.fleetone_open_violation_count or 0)
                return ('warning' if count else 'pass', 70.0 if count else 100.0, _('Open traffic violations: %s') % count, False)
        if source == 'driver_license_cert':
            if not self.driver_id:
                return ('fail', 0.0, _('A Driver target is required for this evaluator.'), False)
            d = self.driver_id.sudo()
            status = d.license_cert_compliance_status
            mapping = {'compliant': ('pass', 100.0), 'warning': ('warning', 70.0), 'non_compliant': ('fail', 0.0), 'no_record': ('fail', 0.0)}
            result, score = mapping.get(status, ('unknown', 0.0))
            return (result, score, _('Driver License / Certification status: %s') % (status or 'unknown'), d.display_name)
        if source == 'contract':
            contract = self.contract_id or (self.vehicle_id.sudo().fleetone_primary_contract_id if self.vehicle_id else False)
            today = fields.Date.context_today(self)
            ok = bool(contract and contract.state == 'active' and (contract.date_start <= today) and (not contract.date_end or today <= contract.date_end))
            return ('pass' if ok else 'fail', 100.0 if ok else 0.0, _('Active effective contract: %s') % contract.display_name if ok else _('No active effective contract found.'), contract.display_name if contract else False)
        return ('unknown', 0.0, _('No evaluator is configured for this requirement source.'), False)

    def action_open_target(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        target = {'vehicle': self.vehicle_id, 'driver': self.driver_id, 'employee': self.employee_id, 'contract': self.contract_id}.get(self.target_scope)
        if not target:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Target'), 'res_model': target._name, 'res_id': target.id, 'view_mode': 'form', 'target': 'current'}

    def action_open_requirement(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Requirement'), 'res_model': 'fleetone.compliance.requirement', 'res_id': self.requirement_id.id, 'view_mode': 'form', 'target': 'current'}

    def action_open_audits(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Related Audits'), 'res_model': 'fleetone.compliance.audit', 'view_mode': 'list,kanban,form,calendar', 'domain': [('line_ids.task_id', '=', self.id)]}

    def action_open_violations(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Findings'), 'res_model': 'fleetone.compliance.violation', 'view_mode': 'list,kanban,form,calendar,pivot,graph', 'domain': [('task_id', '=', self.id)], 'context': {'default_task_id': self.id, 'default_company_id': self.company_id.id}}

    def action_open_events(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Events'), 'res_model': 'fleetone.compliance.event', 'view_mode': 'list,form', 'domain': [('task_id', '=', self.id)]}

    def action_open_bulk_update_wizard(self):
        self.ensure_one()
        require_compliance_officer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Task Action'), 'res_model': 'fleetone.compliance.bulk.update.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_task_ids': [(6, 0, [self.id])]}}

    def action_open_waive_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Waive Compliance Task'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'task_waive', 'default_task_id': self.id}}

    @api.model
    def _cron_review_due_compliance_tasks(self):
        """Refresh due evidence when configured, then schedule one review activity."""
        today = fields.Date.context_today(self)
        tasks = self.search(
            [
                (
                    "state",
                    "in",
                    ("draft", "pending", "in_review", "compliant", "non_compliant"),
                ),
                ("due_date", "<=", today),
            ]
        )
        activity_type = self.env.ref(
            "fleetone_compliance.mail_activity_type_compliance_review",
            raise_if_not_found=False,
        )
        raw_auto_evaluate = self.env["ir.config_parameter"].sudo().get_param(
            "fleetone_compliance.auto_evaluate",
            "True",
        )
        auto_evaluate = str(raw_auto_evaluate).strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        model_id = self.env["ir.model"]._get_id(self._name) if activity_type else False

        for task in tasks:
            try:
                if auto_evaluate:
                    task.action_evaluate()

                if not activity_type or task.state in ("closed", "waived"):
                    continue

                existing = self.env["mail.activity"].search_count(
                    [
                        ("res_model_id", "=", model_id),
                        ("res_id", "=", task.id),
                        ("activity_type_id", "=", activity_type.id),
                        ("user_id", "=", task.assigned_user_id.id),
                    ]
                )
                if existing:
                    continue

                task.activity_schedule(
                    activity_type_id=activity_type.id,
                    user_id=task.assigned_user_id.id,
                    summary=_("Compliance review required"),
                    note=task.evidence_summary or _("Review this compliance requirement."),
                )
            except Exception:  # one bad source record must not stop the daily review batch
                _logger.exception(
                    "Compliance scheduled review failed for task %s",
                    task.display_name,
                )
        return True

