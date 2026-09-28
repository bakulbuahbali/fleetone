# -*- coding: utf-8 -*-
from odoo import fields, models, _
from .common import require_compliance_officer, require_compliance_viewer

class FleetOneRepairOrder(models.Model):
    _inherit = 'fleetone.repair.order'
    compliance_incident_count = fields.Integer(compute='_compute_compliance_incident_count')

    def _compute_compliance_incident_count(self):
        Incident = self.env['fleetone.compliance.incident']
        for rec in self:
            rec.compliance_incident_count = Incident.search_count([('repair_order_id', '=', rec.id)])

    def action_open_fleetone_compliance_incidents(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Repair Compliance Incidents'), 'res_model': 'fleetone.compliance.incident', 'view_mode': 'list,kanban,form,calendar', 'domain': [('repair_order_id', '=', self.id)], 'context': {'default_company_id': self.company_id.id, 'default_repair_order_id': self.id, 'default_vehicle_id': self.vehicle_id.id if self.vehicle_id else False}}

    def action_report_fleetone_compliance_incident(self):
        self.ensure_one()
        require_compliance_officer(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Report Compliance Incident'), 'res_model': 'fleetone.compliance.incident', 'view_mode': 'form', 'target': 'current', 'context': {'default_company_id': self.company_id.id, 'default_repair_order_id': self.id, 'default_vehicle_id': self.vehicle_id.id if self.vehicle_id else False, 'default_title': _('Repair compliance incident — %s') % self.display_name}}

