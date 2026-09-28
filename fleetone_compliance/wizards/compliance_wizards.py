# -*- coding: utf-8 -*-
"""Focused operator wizards for repetitive Compliance work."""
import csv
import io
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from ..models.common import require_compliance_auditor, require_compliance_manager, require_compliance_officer


def _configuration_days(env, key, default):
    """Return one bounded integer planning default from System Parameters."""
    raw_value = env["ir.config_parameter"].sudo().get_param(key, str(default))
    try:
        days = int(raw_value)
    except (TypeError, ValueError):
        days = default
    return min(max(days, 0), 3650)


def _default_requirement_due_date(wizard):
    days = _configuration_days(
        wizard.env,
        "fleetone_compliance.default_due_days",
        30,
    )
    return fields.Date.context_today(wizard) + timedelta(days=days)


def _default_audit_planned_date(wizard):
    days = _configuration_days(
        wizard.env,
        "fleetone_compliance.default_audit_days",
        14,
    )
    return fields.Date.context_today(wizard) + timedelta(days=days)

class FleetOneComplianceAssignRequirementsWizard(models.TransientModel):
    _name = 'fleetone.compliance.assign.requirements.wizard'
    _description = 'Assign Compliance Requirements'
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    target_scope = fields.Selection([('organization', 'Organization / Company'), ('vehicle', 'Unit / Vehicle'), ('driver', 'Driver'), ('employee', 'Employee'), ('contract', 'Contract')], required=True, default='vehicle')
    vehicle_id = fields.Many2one('fleet.vehicle', domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', domain="[('company_id','=',company_id)]")
    employee_id = fields.Many2one('hr.employee', domain="[('company_id','=',company_id)]")
    contract_id = fields.Many2one('fleetone.contract', domain="[('company_id','=',company_id)]")
    requirement_ids = fields.Many2many('fleetone.compliance.requirement', 'fo_comp_assign_req_rel', 'wizard_id', 'requirement_id', required=True, domain="[('active','=',True),('target_scope','=',target_scope),'|',('company_id','=',False),('company_id','=',company_id)]")
    assigned_user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, domain="[('share','=',False)]")
    due_date = fields.Date(required=True, default=_default_requirement_due_date)
    submit_immediately = fields.Boolean(default=True)

    @api.constrains('target_scope', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id')
    def _check_target(self):
        for rec in self:
            targets = {'vehicle': rec.vehicle_id, 'driver': rec.driver_id, 'employee': rec.employee_id, 'contract': rec.contract_id}
            selected = [v for v in targets.values() if v]
            if rec.target_scope == 'organization':
                if selected:
                    raise ValidationError(_('Organization assignment cannot include a resource target.'))
            elif not targets.get(rec.target_scope) or len(selected) != 1:
                raise ValidationError(_('Select exactly one target matching Target Scope.'))

    def action_assign(self):
        self.ensure_one()
        require_compliance_officer(self.env)
        self._check_target()
        Task = self.env['fleetone.compliance.task']
        created = Task.browse()
        target_values = {'vehicle_id': self.vehicle_id.id if self.vehicle_id else False, 'driver_id': self.driver_id.id if self.driver_id else False, 'employee_id': self.employee_id.id if self.employee_id else False, 'contract_id': self.contract_id.id if self.contract_id else False}
        for req in self.requirement_ids:
            if req.target_scope != self.target_scope:
                raise ValidationError(_('Requirement %s does not match the selected Target Scope.') % req.display_name)
            domain = [('requirement_id', '=', req.id), ('company_id', '=', self.company_id.id), ('state', '!=', 'closed')] + [(k, '=', v) for k, v in target_values.items()]
            existing = Task.search(domain, limit=1)
            if existing:
                continue
            task = Task.create({'company_id': self.company_id.id, 'requirement_id': req.id, 'title': req.name, 'assigned_user_id': self.assigned_user_id.id, 'due_date': self.due_date, **target_values})
            if self.submit_immediately:
                task.action_submit()
            created |= task
        if not created:
            raise UserError(_('No Task was created because all selected Requirements already have an open Task for this target.'))
        return {'type': 'ir.actions.act_window', 'name': _('Created Compliance Tasks'), 'res_model': 'fleetone.compliance.task', 'view_mode': 'list,form', 'domain': [('id', 'in', created.ids)]}

class FleetOneComplianceScheduleAuditWizard(models.TransientModel):
    _name = 'fleetone.compliance.schedule.audit.wizard'
    _description = 'Schedule Compliance Audit'
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    title = fields.Char(required=True, default='Compliance Audit')
    audit_type = fields.Selection([('internal', 'Internal Audit'), ('regulatory', 'Regulatory Audit'), ('safety', 'Safety Audit'), ('maintenance', 'Maintenance Audit'), ('document', 'Document Audit'), ('contract', 'Contract / SLA Audit'), ('other', 'Other')], default='internal', required=True)
    scope = fields.Selection([('company', 'Company'), ('vehicle', 'Unit / Vehicle'), ('driver', 'Driver'), ('employee', 'Employee'), ('contract', 'Contract'), ('mixed', 'Mixed Scope')], default='company', required=True)
    vehicle_id = fields.Many2one('fleet.vehicle', domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', domain="[('company_id','=',company_id)]")
    employee_id = fields.Many2one('hr.employee', domain="[('company_id','=',company_id)]")
    contract_id = fields.Many2one('fleetone.contract', domain="[('company_id','=',company_id)]")
    lead_auditor_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, domain="[('share','=',False)]")
    planned_date = fields.Date(required=True, default=_default_audit_planned_date)
    task_ids = fields.Many2many('fleetone.compliance.task', 'fo_comp_sched_task_rel', 'wizard_id', 'task_id', domain="[('company_id','=',company_id),('state','!=','closed')]")
    prepare_scope_tasks = fields.Boolean(default=True, help='If Task selection is empty, create Audit Lines from all open Tasks matching this scope.')

    @api.constrains('scope', 'vehicle_id', 'driver_id', 'employee_id', 'contract_id')
    def _check_scope_target(self):
        for wizard in self:
            target_by_scope = {'vehicle': wizard.vehicle_id, 'driver': wizard.driver_id, 'employee': wizard.employee_id, 'contract': wizard.contract_id}
            if wizard.scope in target_by_scope and (not target_by_scope[wizard.scope]):
                raise ValidationError(_('The selected Audit Scope requires its matching target.'))
            selected = [target for target in (wizard.vehicle_id, wizard.driver_id, wizard.employee_id, wizard.contract_id) if target]
            if wizard.scope == 'company' and selected:
                raise ValidationError(_('Company Scope cannot include a specific resource target.'))
            if wizard.scope in target_by_scope and len(selected) != 1:
                raise ValidationError(_('A single-target Audit Scope must contain exactly one matching target.'))

    def action_schedule(self):
        self.ensure_one()
        require_compliance_auditor(self.env)
        Audit = self.env['fleetone.compliance.audit']
        audit = Audit.create({'company_id': self.company_id.id, 'title': self.title, 'audit_type': self.audit_type, 'scope': self.scope, 'vehicle_id': self.vehicle_id.id if self.vehicle_id else False, 'driver_id': self.driver_id.id if self.driver_id else False, 'employee_id': self.employee_id.id if self.employee_id else False, 'contract_id': self.contract_id.id if self.contract_id else False, 'lead_auditor_id': self.lead_auditor_id.id, 'planned_date': self.planned_date})
        if self.task_ids:
            line_values = []
            for task in self.task_ids:
                line_values.extend(audit._prepare_task_checklist_line_vals(task))
            self.env['fleetone.compliance.audit.line'].create(line_values)
        elif self.prepare_scope_tasks:
            audit.action_prepare_lines()
        audit.action_plan()
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Audit'), 'res_model': 'fleetone.compliance.audit', 'res_id': audit.id, 'view_mode': 'form', 'target': 'current'}

class FleetOneComplianceBulkUpdateWizard(models.TransientModel):
    _name = 'fleetone.compliance.bulk.update.wizard'
    _description = 'Bulk Compliance Task Update'
    task_ids = fields.Many2many('fleetone.compliance.task', 'fo_comp_bulk_task_rel', 'wizard_id', 'task_id', required=True)
    operation = fields.Selection([('submit', 'Submit'), ('evaluate', 'Evaluate Evidence'), ('start_review', 'Start Review'), ('compliant', 'Mark Compliant'), ('non_compliant', 'Mark Non-Compliant'), ('close', 'Close Reviewed Tasks'), ('waive', 'Waive')], required=True, default='evaluate')
    note = fields.Text(help='Used as review/resolution context where the selected operation supports it.')

    def action_apply(self):
        self.ensure_one()
        require_compliance_officer(self.env)
        context = {'compliance_review_note': self.note or False, 'compliance_resolution_note': self.note or False}
        records = self.task_ids.with_context(**context)
        dispatch = {'submit': 'action_submit', 'evaluate': 'action_evaluate', 'start_review': 'action_start_review', 'compliant': 'action_mark_compliant', 'non_compliant': 'action_mark_non_compliant', 'close': 'action_close', 'waive': 'action_waive'}
        method = dispatch[self.operation]
        if self.operation in ('close', 'waive'):
            require_compliance_manager(self.env)
        if self.operation == 'waive':
            if not (self.note or '').strip():
                raise ValidationError(_('A waiver reason is required.'))
            records = records.with_context(compliance_waiver_reason=self.note.strip())
        for task in records:
            getattr(task, method)()
        return {'type': 'ir.actions.act_window', 'name': _('Updated Compliance Tasks'), 'res_model': 'fleetone.compliance.task', 'view_mode': 'list,form', 'domain': [('id', 'in', self.task_ids.ids)]}

class FleetOneComplianceImportTemplateWizard(models.TransientModel):
    _name = 'fleetone.compliance.import.template.wizard'
    _description = 'Import Compliance Requirement Template'
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company, help='Leave empty in imported rows by using shared=1; otherwise this company owns imported masters.')
    csv_text = fields.Text(required=True, help='CSV columns: category_code,category_name,requirement_code,requirement_name,target_scope,evidence_source,frequency_days,lead_days,critical,blocking')
    update_existing = fields.Boolean(default=False)

    def _as_bool(self, value):
        return str(value or '').strip().lower() in {'1', 'true', 'yes', 'y', 'on'}

    def action_import(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        reader = csv.DictReader(io.StringIO(self.csv_text or ''))
        required = {'category_code', 'category_name', 'requirement_code', 'requirement_name', 'target_scope', 'evidence_source'}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValidationError(_('CSV header is incomplete. Required: %s') % ', '.join(sorted(required)))
        Category = self.env['fleetone.compliance.category']
        Requirement = self.env['fleetone.compliance.requirement']
        created = 0
        updated = 0
        allowed_scope = {'organization', 'vehicle', 'driver', 'employee', 'contract'}
        allowed_source = {'manual', 'vehicle_license', 'driver_license_cert', 'document', 'insurance', 'pm', 'repair', 'recall', 'traffic_violation', 'contract'}
        for row_no, row in enumerate(reader, start=2):
            cat_code = (row.get('category_code') or '').strip().upper()
            req_code = (row.get('requirement_code') or '').strip().upper()
            scope = (row.get('target_scope') or '').strip()
            source = (row.get('evidence_source') or '').strip()
            if not cat_code or not req_code:
                raise ValidationError(_('Row %s: Category Code and Requirement Code are required.') % row_no)
            if scope not in allowed_scope:
                raise ValidationError(_('Row %s: unsupported target_scope %s.') % (row_no, scope))
            if source not in allowed_source:
                raise ValidationError(_('Row %s: unsupported evidence_source %s.') % (row_no, source))
            company_id = self.company_id.id if self.company_id else False
            cat = Category.search([('code', '=', cat_code), ('company_id', '=', company_id)], limit=1)
            if not cat:
                cat = Category.create({'code': cat_code, 'name': (row.get('category_name') or cat_code).strip(), 'company_id': company_id})
            vals = {'name': (row.get('requirement_name') or req_code).strip(), 'category_id': cat.id, 'target_scope': scope, 'evidence_source': source, 'review_frequency_days': int(row.get('frequency_days') or 30), 'lead_days': int(row.get('lead_days') or 30), 'critical': self._as_bool(row.get('critical')), 'blocking': self._as_bool(row.get('blocking'))}
            req = Requirement.search([('code', '=', req_code), ('company_id', '=', company_id)], limit=1)
            if req:
                if self.update_existing:
                    req.write(vals)
                    updated += 1
            else:
                Requirement.create({'code': req_code, 'company_id': company_id, **vals})
                created += 1
        return {'type': 'ir.actions.client', 'tag': 'display_notification', 'params': {'title': _('Compliance Template Import'), 'message': _('Created %(created)s requirement(s); updated %(updated)s.', created=created, updated=updated), 'type': 'success', 'sticky': False}}

class FleetOneComplianceReasonWizard(models.TransientModel):
    _name = 'fleetone.compliance.reason.wizard'
    _description = 'Compliance Governed Reason'
    operation = fields.Selection([('task_waive', 'Waive Compliance Task'), ('audit_cancel', 'Cancel Compliance Audit'), ('finding_close', 'Close Compliance Finding'), ('finding_waive', 'Waive Compliance Finding'), ('incident_close', 'Close Compliance Incident'), ('certificate_suspend', 'Suspend Compliance Certificate'), ('certificate_revoke', 'Revoke Compliance Certificate')], required=True)
    task_id = fields.Many2one('fleetone.compliance.task')
    audit_id = fields.Many2one('fleetone.compliance.audit')
    violation_id = fields.Many2one('fleetone.compliance.violation')
    incident_id = fields.Many2one('fleetone.compliance.incident')
    certification_id = fields.Many2one('fleetone.compliance.certification')
    reason = fields.Text(required=True)

    @api.constrains('operation', 'task_id', 'audit_id', 'violation_id', 'incident_id', 'certification_id')
    def _check_target(self):
        mapping = {'task_waive': 'task_id', 'audit_cancel': 'audit_id', 'finding_close': 'violation_id', 'finding_waive': 'violation_id', 'incident_close': 'incident_id', 'certificate_suspend': 'certification_id', 'certificate_revoke': 'certification_id'}
        for rec in self:
            expected = mapping.get(rec.operation)
            targets = [name for name in ('task_id', 'audit_id', 'violation_id', 'incident_id', 'certification_id') if rec[name]]
            if not expected or rec[expected] is False or targets != [expected]:
                raise ValidationError(_('The governed operation must have exactly one matching target record.'))

    def action_confirm(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        self._check_target()
        reason = (self.reason or '').strip()
        if not reason:
            raise ValidationError(_('A reason / verification note is required.'))
        if self.operation == 'task_waive':
            self.task_id.with_context(compliance_waiver_reason=reason).action_waive()
        elif self.operation == 'audit_cancel':
            self.audit_id.with_context(compliance_cancel_reason=reason).action_cancel()
        elif self.operation == 'finding_close':
            self.violation_id.with_context(compliance_resolution_note=reason).action_close()
        elif self.operation == 'finding_waive':
            self.violation_id.with_context(compliance_waiver_reason=reason).action_waive()
        elif self.operation == 'incident_close':
            self.incident_id.with_context(compliance_close_note=reason).action_close()
        elif self.operation == 'certificate_suspend':
            self.certification_id.with_context(compliance_suspension_reason=reason).action_suspend()
        elif self.operation == 'certificate_revoke':
            self.certification_id.with_context(compliance_revocation_reason=reason).action_revoke()
        return {'type': 'ir.actions.act_window_close'}

