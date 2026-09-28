# -*- coding: utf-8 -*-
"""Immutable Compliance evidence ledger.

Events are created by controlled workflows only.  They deliberately remain a
small, readable audit record rather than a generic event framework.
"""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal_operation, require_compliance_viewer

class FleetOneComplianceEvent(models.Model):
    _name = 'fleetone.compliance.event'
    _description = 'FleetOne Compliance Event'
    _order = 'event_datetime desc, id desc'
    _rec_name = 'message'
    company_id = fields.Many2one('res.company', required=True, index=True, readonly=True)
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, ondelete='restrict', readonly=True)
    event_type = fields.Selection([('created', 'Created'), ('updated', 'Updated'), ('submitted', 'Submitted'), ('evaluated', 'Evaluated'), ('reviewed', 'Reviewed'), ('compliant', 'Compliant'), ('non_compliant', 'Non-Compliant'), ('waived', 'Waived'), ('closed', 'Closed'), ('audit', 'Audit'), ('finding', 'Finding'), ('incident', 'Incident'), ('policy', 'Policy'), ('certificate', 'Certificate'), ('system', 'System')], required=True, index=True, readonly=True)
    task_id = fields.Many2one('fleetone.compliance.task', ondelete='cascade', index=True, readonly=True)
    audit_id = fields.Many2one('fleetone.compliance.audit', ondelete='cascade', index=True, readonly=True)
    violation_id = fields.Many2one('fleetone.compliance.violation', ondelete='cascade', index=True, readonly=True)
    incident_id = fields.Many2one('fleetone.compliance.incident', ondelete='cascade', index=True, readonly=True)
    policy_id = fields.Many2one('fleetone.compliance.policy', ondelete='cascade', index=True, readonly=True)
    certification_id = fields.Many2one('fleetone.compliance.certification', ondelete='cascade', index=True, readonly=True)
    message = fields.Text(required=True, readonly=True)
    detail = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_operation(self.env):
            raise AccessError(_('Compliance Events are created only by controlled Compliance workflows.'))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_('Compliance Events are immutable.'))

    def unlink(self):
        raise AccessError(_('Compliance Events are immutable.'))

    def action_open_source(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        for field_name, model, title in (('task_id', 'fleetone.compliance.task', _('Compliance Task')), ('audit_id', 'fleetone.compliance.audit', _('Compliance Audit')), ('violation_id', 'fleetone.compliance.violation', _('Compliance Finding')), ('incident_id', 'fleetone.compliance.incident', _('Compliance Incident')), ('policy_id', 'fleetone.compliance.policy', _('Compliance Policy')), ('certification_id', 'fleetone.compliance.certification', _('Compliance Certificate'))):
            record = self[field_name]
            if record:
                return {'type': 'ir.actions.act_window', 'name': title, 'res_model': model, 'res_id': record.id, 'view_mode': 'form', 'target': 'current'}
        return False

