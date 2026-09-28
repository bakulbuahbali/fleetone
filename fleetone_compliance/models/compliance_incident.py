# -*- coding: utf-8 -*-
"""Safety/regulatory incident linked to FleetOne operational resources."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .common import internal_context, is_internal_operation, require_compliance_manager, require_compliance_officer, require_compliance_viewer

class FleetOneComplianceIncident(models.Model):
    _name = 'fleetone.compliance.incident'
    _description = 'FleetOne Compliance Incident'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'incident_datetime desc, id desc'
    name = fields.Char(string='Incident No.', required=True, default='New', readonly=True, copy=False, index=True, tracking=True)
    title = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True, tracking=True)
    active = fields.Boolean(default=True)
    incident_type = fields.Selection([('safety', 'Safety'), ('regulatory', 'Regulatory'), ('environmental', 'Environmental'), ('document', 'Document / Record'), ('operational', 'Operational'), ('other', 'Other')], required=True, default='safety', tracking=True, index=True)
    severity = fields.Selection([('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')], required=True, default='medium', tracking=True, index=True)
    incident_datetime = fields.Datetime(required=True, default=fields.Datetime.now, tracking=True, index=True)
    vehicle_id = fields.Many2one('fleet.vehicle', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    driver_id = fields.Many2one('fleetone.driver', ondelete='restrict', index=True, tracking=True, domain="[('company_id','=',company_id)]")
    assignment_id = fields.Many2one('fleetone.assignment', ondelete='set null', tracking=True, domain="[('company_id','=',company_id)]")
    trip_id = fields.Many2one('fleetone.trip', ondelete='set null', tracking=True, domain="[('company_id','=',company_id)]")
    repair_order_id = fields.Many2one('fleetone.repair.order', ondelete='set null', tracking=True, domain="[('company_id','=',company_id)]")
    owner_user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, tracking=True, domain="[('share','=',False)]")
    state = fields.Selection([('reported', 'Reported'), ('investigating', 'Investigating'), ('contained', 'Contained'), ('closed', 'Closed')], required=True, default='reported', readonly=True, copy=False, tracking=True, index=True)
    description = fields.Text(required=True)
    immediate_action = fields.Text()
    root_cause = fields.Text()
    preventive_action = fields.Text()
    close_note = fields.Text(readonly=True, copy=False)
    closed_at = fields.Datetime(readonly=True, copy=False)
    attachment_ids = fields.Many2many('ir.attachment', 'fo_comp_inc_attach_rel', 'incident_id', 'attachment_id', string='Evidence')
    event_ids = fields.One2many('fleetone.compliance.event', 'incident_id', readonly=True, copy=False)
    event_count = fields.Integer(compute='_compute_event_count')
    _uniq_incident_name_company = models.Constraint('UNIQUE(name, company_id)', 'Compliance Incident Number must be unique per company.')

    @api.depends('event_ids')
    def _compute_event_count(self):
        for rec in self:
            rec.event_count = len(rec.event_ids)

    @api.constrains('company_id', 'vehicle_id', 'driver_id', 'assignment_id', 'trip_id', 'repair_order_id')
    def _check_company(self):
        for rec in self:
            for target in (rec.vehicle_id, rec.driver_id, rec.assignment_id, rec.trip_id, rec.repair_order_id):
                if target and 'company_id' in target._fields and target.company_id and (target.company_id != rec.company_id):
                    raise ValidationError(_('Incident resources must belong to the same company.'))

    @api.model_create_multi
    def create(self, vals_list):
        require_compliance_officer(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get('state', 'reported') != 'reported':
                raise AccessError(_('Incidents must be created Reported.'))
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('fleetone.compliance.incident') or 'New'
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company()
        for rec in records:
            rec._event(_('Compliance Incident reported.'))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_operation(self.env)
        if not internal:
            require_compliance_officer(self.env)
            if {'state', 'close_note', 'closed_at'}.intersection(vals):
                raise AccessError(_('Incident lifecycle fields can only be changed through actions.'))
            if any((rec.state == 'closed' for rec in self)) and set(vals) - {'active', 'attachment_ids'}:
                raise AccessError(_('Closed Incidents are locked.'))
        result = super().write(vals)
        self._check_company()
        return result

    def unlink(self):
        require_compliance_manager(self.env)
        for rec in self:
            if rec.state != 'reported' or len(rec.event_ids) > 1:
                raise UserError(_('Only newly Reported Incidents may be deleted.'))
        return super().unlink()

    def _iw(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _event(self, message, detail=None):
        self.ensure_one()
        return self.env['fleetone.compliance.event'].sudo().with_context(**internal_context()).create({'company_id': self.company_id.id, 'event_type': 'incident', 'incident_id': self.id, 'event_datetime': fields.Datetime.now(), 'user_id': self.env.user.id, 'message': message, 'detail': detail or False})

    def action_investigate(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state != 'reported':
                raise UserError(_('Only Reported Incidents can enter Investigation.'))
            rec._iw({'state': 'investigating'})
            rec._event(_('Incident investigation started.'))
        return True

    def action_contain(self):
        require_compliance_officer(self.env)
        for rec in self:
            if rec.state not in ('reported', 'investigating'):
                raise UserError(_('Incident cannot be marked Contained from this state.'))
            if not (rec.immediate_action or '').strip():
                raise ValidationError(_('Document the Immediate Action before containment.'))
            rec._iw({'state': 'contained'})
            rec._event(_('Incident contained.'), rec.immediate_action)
        return True

    def action_close(self):
        require_compliance_manager(self.env)
        note = (self.env.context.get('compliance_close_note') or '').strip()
        if not note:
            raise ValidationError(_('A close note is required.'))
        for rec in self:
            if rec.state not in ('investigating', 'contained'):
                raise UserError(_('Only Investigating/Contained Incidents can be closed.'))
            if not (rec.root_cause or '').strip():
                raise ValidationError(_('Document Root Cause before closing the Incident.'))
            rec._iw({'state': 'closed', 'close_note': note, 'closed_at': fields.Datetime.now()})
            rec._event(_('Compliance Incident closed.'), note)
        return True

    def action_open_close_wizard(self):
        self.ensure_one()
        require_compliance_manager(self.env)
        return {'type': 'ir.actions.act_window', 'name': _('Close Compliance Incident'), 'res_model': 'fleetone.compliance.reason.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_operation': 'incident_close', 'default_incident_id': self.id}}

    def action_open_repair(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        if not self.repair_order_id:
            return False
        return {'type': 'ir.actions.act_window', 'name': _('Repair Order'), 'res_model': 'fleetone.repair.order', 'res_id': self.repair_order_id.id, 'view_mode': 'form', 'target': 'current'}

