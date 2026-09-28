# -*- coding: utf-8 -*-
"""Auditor evidence line with row-level Pass/Fail/Observation actions."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_auditor, require_compliance_viewer

class FleetOneComplianceAuditLine(models.Model):
    _name = 'fleetone.compliance.audit.line'
    _description = 'FleetOne Compliance Audit Line'
    _order = 'sequence, id'
    audit_id = fields.Many2one('fleetone.compliance.audit', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one('res.company', related='audit_id.company_id', store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    task_id = fields.Many2one('fleetone.compliance.task', ondelete='set null', index=True)
    requirement_id = fields.Many2one('fleetone.compliance.requirement', required=True, ondelete='restrict', index=True)
    checklist_id = fields.Many2one('fleetone.compliance.checklist', string='Checklist Item', ondelete='restrict', index=True)
    checklist_instruction = fields.Text(related='checklist_id.evidence_instruction', readonly=True)
    requirement_code = fields.Char(related='requirement_id.code', store=True, readonly=True)
    result = fields.Selection([('pending', 'Pending'), ('pass', 'Pass'), ('fail', 'Fail'), ('observation', 'Observation'), ('not_applicable', 'Not Applicable')], required=True, default='pending', readonly=True, copy=False, index=True)
    score = fields.Float(default=0.0, readonly=True, copy=False)
    evidence_note = fields.Text()
    result_note = fields.Text(readonly=True, copy=False)
    reviewed_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    reviewed_at = fields.Datetime(readonly=True, copy=False)
    attachment_ids = fields.Many2many('ir.attachment', 'fo_comp_audit_attach_rel', 'line_id', 'attachment_id', string='Evidence Attachments')
    violation_id = fields.Many2one('fleetone.compliance.violation', readonly=True, copy=False, ondelete='set null')

    @api.constrains('score')
    def _check_score(self):
        for line in self:
            if not 0.0 <= line.score <= 100.0:
                raise ValidationError(_('Audit Line Score must be between 0 and 100.'))

    @api.constrains('requirement_id', 'checklist_id')
    def _check_checklist_requirement(self):
        for line in self:
            if line.checklist_id and line.checklist_id.requirement_id != line.requirement_id:
                raise ValidationError(
                    _('Checklist Item must belong to the selected Compliance Requirement.')
                )

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_auditor(self.env)
        for vals in vals_list:
            audit = self.env['fleetone.compliance.audit'].browse(vals.get('audit_id'))
            if audit and audit.state in ('completed', 'cancelled'):
                raise UserError(_('Audit Lines cannot be added to a terminal Audit.'))
            if vals.get('result', 'pending') != 'pending':
                raise AccessError(_('Audit Lines must be created Pending.'))
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal:
            require_compliance_auditor(self.env)
            if {'result', 'score', 'result_note', 'reviewed_by_id', 'reviewed_at', 'violation_id'}.intersection(vals):
                raise AccessError(_('Audit result/evidence fields can only be changed through row actions.'))
            if any((line.audit_id.state in ('completed', 'cancelled') for line in self)):
                raise AccessError(_('Audit Lines are locked after Audit completion/cancellation.'))
        return super().write(vals)

    def unlink(self):
        require_compliance_auditor(self.env)
        for line in self:
            if line.audit_id.state not in ('draft', 'planned') or line.result != 'pending':
                raise UserError(_('Only Pending lines on Draft/Planned Audits may be removed.'))
        return super().unlink()

    def _set_result(self, result, score, note=None):
        for line in self:
            if line.audit_id.state != 'in_progress':
                raise UserError(
                    _('Audit Line results can only be recorded while the Audit is In Progress.')
                )
            if (
                result != 'not_applicable'
                and line.checklist_id.requires_attachment
                and not line.attachment_ids
            ):
                raise ValidationError(
                    _('This Checklist Item requires at least one evidence attachment before recording a result.')
                )
            line.with_context(**internal_context()).write(
                {
                    'result': result,
                    'score': score,
                    'result_note': note or line.evidence_note or False,
                    'reviewed_by_id': self.env.user.id,
                    'reviewed_at': fields.Datetime.now(),
                }
            )
            label = line.checklist_id.display_name or line.requirement_id.display_name
            line.audit_id._create_event(
                _('Audit line recorded: %(requirement)s → %(result)s', requirement=label, result=result)
            )
        return True

    def action_pass(self):
        require_compliance_auditor(self.env)
        return self._set_result('pass', 100.0)

    def action_observation(self):
        require_compliance_auditor(self.env)
        return self._set_result('observation', 70.0)

    def action_not_applicable(self):
        require_compliance_auditor(self.env)
        return self._set_result('not_applicable', 100.0)

    def action_fail(self):
        require_compliance_auditor(self.env)
        self._set_result('fail', 0.0)
        for line in self:
            if not line.violation_id:
                violation = self.env['fleetone.compliance.violation'].create({'company_id': line.company_id.id, 'title': _('Audit finding: %s') % (line.checklist_id.display_name or line.requirement_id.display_name), 'audit_id': line.audit_id.id, 'audit_line_id': line.id, 'task_id': line.task_id.id if line.task_id else False, 'requirement_id': line.requirement_id.id, 'employee_id': line.task_id.employee_id.id if line.task_id and line.task_id.employee_id else False, 'severity': 'critical' if line.requirement_id.critical else 'major', 'description': line.result_note or line.evidence_note or _('Requirement failed during Compliance Audit.')})
                line.with_context(**internal_context()).write({'violation_id': violation.id})
        return True

    def action_open_task(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        if not self.task_id:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Task'), 'res_model': 'fleetone.compliance.task', 'res_id': self.task_id.id, 'view_mode': 'form', 'target': 'current'}

    def action_open_violation(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        if not self.violation_id:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Finding'), 'res_model': 'fleetone.compliance.violation', 'res_id': self.violation_id.id, 'view_mode': 'form', 'target': 'current'}

