# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_compliance_viewer

class FleetOneInsurancePolicy(models.Model):
    _inherit = 'fleetone.insurance.policy'
    compliance_task_count = fields.Integer(compute='_compute_compliance_task_count')

    def _compute_compliance_task_count(self):
        Task = self.env['fleetone.compliance.task']
        for rec in self:
            vehicle_ids = rec.vehicle_ids.filtered('active').mapped('vehicle_id').ids
            rec.compliance_task_count = Task.search_count([('vehicle_id', 'in', vehicle_ids)]) if vehicle_ids else 0

    def action_open_fleetone_compliance_tasks(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        vehicle_ids = self.vehicle_ids.filtered('active').mapped('vehicle_id').ids
        return {'type': 'ir.actions.act_window', 'name': _('Policy Unit Compliance Tasks'), 'res_model': 'fleetone.compliance.task', 'view_mode': 'list,kanban,form,calendar', 'domain': [('vehicle_id', 'in', vehicle_ids)]}

