"""Inspection finding governance; independent of Trip to avoid dependency cycles."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_tickler_manager, _TICKLER_OWNER_TOKEN

_DI_TOKEN = object()
def di_context():
    return {'_fleetone_di_token': _DI_TOKEN}

def di_internal(env):
    return env.context.get('_fleetone_di_token') is _DI_TOKEN

class Finding(models.Model):
    _inherit = 'fleetone.vehicle.tickler'

    di_finding = fields.Boolean(readonly=True, copy=False, index=True)
    di_critical = fields.Boolean(readonly=True, copy=False, index=True)
    di_status = fields.Selection([('open','Open'),('deferred','Deferred'),
        ('review','Awaiting Verification'),('verified','Repaired and Verified'),
        ('not_required','Repair Not Required')], default='open', required=True, readonly=True, copy=False, index=True)
    di_reason = fields.Text(readonly=True, copy=False)
    di_defer_until = fields.Date(readonly=True, copy=False)
    di_reviewed_by = fields.Many2one('res.users', readonly=True, copy=False)
    di_reviewed_at = fields.Datetime(readonly=True, copy=False)
    di_resolution_hours = fields.Float(readonly=True, copy=False, aggregator='avg')

    @api.model_create_multi
    def create(self, vals_list):
        if not di_internal(self.env) and any(set(v) & self._di_protected() for v in vals_list):
            raise AccessError(_('Inspection finding fields are workflow controlled.'))
        return super().create(vals_list)

    @api.model
    def _di_protected(self):
        return {'di_finding','di_critical','di_status','di_reason','di_defer_until',
                'di_reviewed_by','di_reviewed_at','di_resolution_hours'}

    def write(self, vals):
        if not di_internal(self.env):
            if set(vals) & self._di_protected():
                raise AccessError(_('Use the inspection review action.'))
            if any(r.di_finding for r in self) and set(vals) & {'active','state','done','done_date'}:
                raise AccessError(_('Inspection findings must be completed through verification.'))
        return super().write(vals)

    def _action_resolve(self, note=None, source_model=None, source_res_id=None, actor_id=None):
        if any(r.di_finding for r in self) and not di_internal(self.env):
            raise ValidationError(_('Use Review Inspection Finding, including repair evidence.'))
        return super()._action_resolve(note, source_model, source_res_id, actor_id)

    def resolve_from_owner(self, values, token):
        if token is not _TICKLER_OWNER_TOKEN:
            raise AccessError(_('Invalid owner capability.'))
        findings = self.filtered('di_finding')
        for r in findings:
            r.sudo().with_context(**di_context()).write({'di_status':'review'})
            r._create_event('updated', _('Repair completed; independent inspection verification required.'))
        others = self - findings
        return super(Finding, others).resolve_from_owner(values, token) if others else True

    def unlink(self):
        if self.filtered('di_finding'):
            raise AccessError(_('Inspection findings are permanent audit records.'))
        return super().unlink()

    def action_cancel(self):
        if self.filtered('di_finding'):
            raise ValidationError(_('Review inspection findings instead of cancelling them.'))
        return super().action_cancel()

    def action_set_to_draft(self):
        if self.filtered('di_finding'):
            raise ValidationError(_('Inspection finding history cannot be reset. Create a new finding if necessary.'))
        return super().action_set_to_draft()

    def action_di_review(self):
        self.ensure_one(); require_tickler_manager(self.env); self.check_access('write')
        return {'type':'ir.actions.act_window','res_model':'fleetone.inspection.finding.review',
                'view_mode':'form','target':'new','context':{'default_finding_id':self.id}}

    def _di_has_repair_evidence(self):
        return False

    def _di_has_reinspection_evidence(self):
        return False

    def _di_create_repair(self):
        raise ValidationError(_('Install and upgrade FleetOne Repair for automatic RO routing.'))

class Review(models.TransientModel):
    _name = 'fleetone.inspection.finding.review'
    _description = 'Review Inspection Finding'
    finding_id = fields.Many2one('fleetone.vehicle.tickler', required=True)
    decision = fields.Selection([('verified','Repaired and Verified'),('deferred','Defer'),
        ('not_required','Repair Not Required')], required=True, default='verified')
    reason = fields.Text(required=True)
    defer_until = fields.Date()

    def action_apply(self):
        self.ensure_one(); require_tickler_manager(self.env)
        r = self.finding_id; r.check_access('write')
        r.vehicle_id._fleetone_lock_identity()
        r.env.cr.execute('SELECT id FROM fleetone_vehicle_tickler WHERE id=%s FOR UPDATE', (r.id,))
        r.invalidate_recordset()
        if not r.di_finding or r.di_status in ('verified','not_required'):
            raise ValidationError(_('Select an unresolved inspection finding.'))
        if not (self.reason or '').strip():
            raise ValidationError(_('Provide a review reason.'))
        if self.decision == 'verified' and not r._di_has_repair_evidence():
            raise ValidationError(_('A completed job on a closed RO is required before verification.'))
        if self.decision == 'verified' and r.di_critical and not r._di_has_reinspection_evidence():
            raise ValidationError(_('Critical findings require a passed re-inspection after RO closure.'))
        if self.decision == 'deferred' and (not self.defer_until or self.defer_until <= fields.Date.context_today(self)):
            raise ValidationError(_('Deferral requires a future review date. Critical findings remain blocking.'))
        values = {'di_status':self.decision,'di_reason':self.reason.strip(),
            'di_defer_until':self.defer_until if self.decision == 'deferred' else False,
            'di_reviewed_by':self.env.user.id,'di_reviewed_at':fields.Datetime.now()}
        if self.decision in ('verified','not_required'):
            values['di_resolution_hours'] = max(0,(fields.Datetime.now()-r.create_date).total_seconds()/3600)
        target = r.with_context(**di_context())
        target.write(values)
        if self.decision != 'deferred':
            target._action_resolve(note=self.reason)
        else:
            r._create_event('updated', _('Finding deferred: %s') % self.reason)
        return {'type':'ir.actions.act_window_close'}

class Vehicle(models.Model):
    _inherit = 'fleet.vehicle'

    def _fleetone_has_inspection_hold(self):
        self.ensure_one()
        # Safety enforcement must include findings hidden by a user's narrower role.
        # Return only a boolean, never another company's finding details.
        return bool(self.env['fleetone.vehicle.tickler'].sudo().with_context(active_test=False).search_count([
            ('vehicle_id','=',self.id),('company_id','=',self.company_id.id),
            ('di_finding','=',True),('di_critical','=',True),
            ('di_status','not in',['verified','not_required'])]))
