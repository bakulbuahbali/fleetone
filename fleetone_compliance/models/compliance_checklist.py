# -*- coding: utf-8 -*-
"""Inspectable checklist items attached to a Compliance Requirement."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import require_compliance_manager

class FleetOneComplianceChecklist(models.Model):
    _name = 'fleetone.compliance.checklist'
    _description = 'FleetOne Compliance Checklist Item'
    _order = 'requirement_id, sequence, id'
    requirement_id = fields.Many2one('fleetone.compliance.requirement', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one('res.company', related='requirement_id.company_id', store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    evidence_instruction = fields.Text()
    mandatory = fields.Boolean(default=True)
    requires_attachment = fields.Boolean(default=False)
    active = fields.Boolean(default=True)

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        require_compliance_manager(self.env)
        return super().write(vals)

    def unlink(self):
        require_compliance_manager(self.env)
        return super().unlink()

    @api.constrains('name')
    def _check_name(self):
        for rec in self:
            if not (rec.name or '').strip():
                raise ValidationError(_('Checklist Item is required.'))

    def action_open_requirement(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': _('Compliance Requirement'), 'res_model': 'fleetone.compliance.requirement', 'res_id': self.requirement_id.id, 'view_mode': 'form', 'target': 'current'}

