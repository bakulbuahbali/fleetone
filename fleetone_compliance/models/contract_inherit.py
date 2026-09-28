# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_compliance_viewer

class FleetOneContract(models.Model):
    _inherit = 'fleetone.contract'
    compliance_task_count = fields.Integer(compute='_compute_compliance_task_count')

    def _compute_compliance_task_count(self):
        Task = self.env['fleetone.compliance.task']
        for rec in self:
            rec.compliance_task_count = Task.search_count([('contract_id', '=', rec.id)])

    def action_open_fleetone_compliance_tasks(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Contract Compliance Tasks'), 'res_model': 'fleetone.compliance.task', 'view_mode': 'list,kanban,form,calendar', 'domain': [('contract_id', '=', self.id)], 'context': {'default_company_id': self.company_id.id, 'default_contract_id': self.id}}

