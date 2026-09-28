# -*- coding: utf-8 -*-
"""Compliance summary/navigation on the canonical FleetOne Unit."""
from odoo import api, fields, models, _
from .common import require_compliance_officer, require_compliance_viewer

class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'
    fleetone_compliance_task_count = fields.Integer(compute='_compute_fleetone_compliance_summary')
    fleetone_compliance_open_task_count = fields.Integer(compute='_compute_fleetone_compliance_summary')
    fleetone_compliance_issue_count = fields.Integer(compute='_compute_fleetone_compliance_summary')
    fleetone_compliance_score = fields.Float(compute='_compute_fleetone_compliance_summary')
    fleetone_compliance_state = fields.Selection([('not_configured', 'Not Configured'), ('compliant', 'Compliant'), ('warning', 'Attention'), ('non_compliant', 'Non-Compliant')], compute='_compute_fleetone_compliance_summary')

    def _compute_fleetone_compliance_summary(self):
        Task = self.env['fleetone.compliance.task']
        Finding = self.env['fleetone.compliance.violation']
        for rec in self:
            tasks = Task.search([('vehicle_id', '=', rec.id), ('active', '=', True)])
            open_tasks = tasks.filtered(lambda t: t.state != 'closed')
            issues = Finding.search_count([('vehicle_id', '=', rec.id), ('state', 'not in', ('closed', 'waived'))])
            scores = [t.score for t in tasks if t.evaluation_result not in ('unknown', False)]
            score = sum(scores) / len(scores) if scores else 100.0 if tasks and all((t.state in ('compliant', 'waived', 'closed') for t in tasks)) else 0.0
            if not tasks:
                state = 'not_configured'
            elif any((t.state == 'non_compliant' or (t.evaluation_result == 'fail' and t.requirement_id.blocking) for t in open_tasks)) or issues:
                state = 'non_compliant'
            elif any((t.attention_state in ('due_soon', 'overdue') or t.evaluation_result == 'warning' for t in open_tasks)):
                state = 'warning'
            else:
                state = 'compliant'
            rec.fleetone_compliance_task_count = len(tasks)
            rec.fleetone_compliance_open_task_count = len(open_tasks)
            rec.fleetone_compliance_issue_count = issues
            rec.fleetone_compliance_score = score
            rec.fleetone_compliance_state = state

    def action_open_fleetone_compliance_tasks(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Unit Compliance Tasks'), 'res_model': 'fleetone.compliance.task', 'view_mode': 'list,kanban,form,calendar,pivot,graph', 'domain': [('vehicle_id', '=', self.id)], 'context': {'default_company_id': self.company_id.id, 'default_vehicle_id': self.id}}

    def action_open_fleetone_compliance_findings(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Unit Compliance Findings'), 'res_model': 'fleetone.compliance.violation', 'view_mode': 'list,kanban,form,calendar,pivot,graph', 'domain': [('vehicle_id', '=', self.id)], 'context': {'default_company_id': self.company_id.id, 'default_vehicle_id': self.id}}

    def action_assign_fleetone_compliance_requirements(self):
        self.ensure_one()
        require_compliance_officer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Assign Compliance Requirements'), 'res_model': 'fleetone.compliance.assign.requirements.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_company_id': self.company_id.id, 'default_target_scope': 'vehicle', 'default_vehicle_id': self.id}}

