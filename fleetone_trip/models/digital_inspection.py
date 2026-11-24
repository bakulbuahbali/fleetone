"""Digital inspections: policy snapshots, evidence, findings and obligations."""
import base64
import math
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from odoo.addons.fleetone_tickler.models.digital_inspection import di_context
from .common import internal_context, is_internal_trip_operation, require_trip_manager, require_trip_user

POLICY = {'di_critical','di_comment_on_fail','di_photo_on_fail','di_allow_na',
          'di_measurement','di_min','di_max','di_unit','di_route'}

class Template(models.Model):
    _inherit = 'fleetone.trip.inspection.template'
    di_vehicle_model_ids = fields.Many2many('fleet.vehicle.model', string='Applicable Vehicle Models')
    di_vehicle_ids = fields.Many2many('fleet.vehicle', string='Applicable Units')
    di_unit_type = fields.Selection([('vehicle','Vehicle'),('equipment','Equipment'),('fixed_asset','Fixed / Stationary Asset')], string='Applicable Unit Type')
    di_priority = fields.Integer(default=10, string='Selection Priority')

    def _di_applies(self, vehicle, inspection_type):
        self.ensure_one()
        return (self.active and self.inspection_type in (inspection_type,'both')
                and (not self.company_id or self.company_id == vehicle.company_id)
                and (not self.di_unit_type or self.di_unit_type == vehicle.fleetone_unit_type)
                and (not self.di_vehicle_model_ids or vehicle.model_id in self.di_vehicle_model_ids)
                and (not self.di_vehicle_ids or vehicle in self.di_vehicle_ids))

class TemplateLine(models.Model):
    _inherit = 'fleetone.trip.inspection.template.line'
    di_critical = fields.Boolean(string='Critical / Block Departure')
    di_comment_on_fail = fields.Boolean(default=True, string='Comment Required on Fail')
    di_photo_on_fail = fields.Boolean(default=False, string='Photo Required on Fail')
    di_allow_na = fields.Boolean(default=True, string='Allow N/A')
    di_measurement = fields.Boolean(string='Numeric Measurement')
    di_min = fields.Float(string='Minimum Value')
    di_max = fields.Float(string='Maximum Value')
    di_unit = fields.Char(string='Measurement Unit')
    di_route = fields.Selection([('manual','Manual Tickler'),('tickler','Automatic Tickler'),
                                ('repair','Automatic Tickler + Draft RO')], default='manual', required=True)

    @api.constrains('di_measurement','di_min','di_max','di_route','repair_code_id')
    def _di_policy_valid(self):
        for r in self:
            if r.di_measurement and (not math.isfinite(r.di_min) or not math.isfinite(r.di_max) or r.di_min > r.di_max):
                raise ValidationError(_('Measurement range must be finite and ordered.'))
            if r.di_route != 'manual' and not r.repair_code_id:
                raise ValidationError(_('Automatic finding routing requires a Repair Code.'))

class Inspection(models.Model):
    _inherit = 'fleetone.trip.inspection'
    di_enabled = fields.Boolean(default=False, readonly=True, copy=False)
    di_task_id = fields.Many2one('fleetone.inspection.task', readonly=True, copy=False, ondelete='restrict')
    di_reinspection_of = fields.Many2one('fleetone.trip.inspection', readonly=True, copy=False, ondelete='restrict')
    di_submission_key = fields.Char(readonly=True,copy=False,index=True)
    di_confirmed = fields.Boolean(string='I confirm this inspection reflects the actual condition')
    di_photo_count = fields.Integer(compute='_compute_di_photo_count')

    def init(self):
        # Enable new validation on pre-upgrade drafts only. Historical posted evidence is preserved.
        self.env.cr.execute("UPDATE fleetone_trip_inspection SET di_enabled=True WHERE state='draft' AND NOT coalesce(di_enabled,False)")

    def _di_is_departure_clear(self):
        self.ensure_one()
        if self.state != 'posted':
            return False
        if self.passed:
            return True
        if not self.di_enabled or self.unchecked_required_count:
            return False
        failed = self.line_ids.filtered(lambda l:l.result == 'fail')
        if not failed:
            return False
        for line in failed:
            if not line.tickler_id:
                return False
            finding = line.tickler_id.sudo()
            if finding.di_status in ('verified','not_required'):
                continue
            if (not line.di_critical and finding.di_status == 'deferred'
                    and finding.di_defer_until and finding.di_defer_until >= fields.Date.context_today(self)):
                continue
            return False
        return True

    def _compute_di_photo_count(self):
        for r in self:
            r.di_photo_count = len(r.line_ids.mapped('di_photo_ids'))

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get('di_submission_key'):
                raise AccessError(_('Submission identity is controlled by Mobile.'))
            if vals.get('di_task_id') or vals.get('di_reinspection_of'):
                if not is_internal_trip_operation(self.env):
                    raise AccessError(_('Create task inspections and re-inspections through their actions.'))
            vals['di_enabled'] = True
            trip = self.env['fleetone.trip'].browse(vals.get('trip_id')).exists()
            vehicle = trip.vehicle_id if trip else self.env['fleet.vehicle'].browse(vals.get('vehicle_id')).exists()
            if vehicle:
                vehicle.check_access('read')
                vehicle._fleetone_require_not_sold()
                if not vals.get('template_id'):
                    candidates = self.env['fleetone.trip.inspection.template'].search([
                        ('active','=',True),'|',('company_id','=',vehicle.company_id.id),('company_id','=',False)],
                        order='di_priority, id')
                    eligible = candidates.filtered(lambda t:t._di_applies(vehicle,vals.get('inspection_type','pretrip')))
                    # Specific unit, then model, then generic. Company-local wins ties.
                    eligible = eligible.sorted(key=lambda t:(not bool(t.di_vehicle_ids),not bool(t.di_vehicle_model_ids),
                        not bool(t.di_unit_type),not bool(t.company_id),t.di_priority,t.id))
                    if eligible:
                        vals['template_id'] = eligible[0].id
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        if not is_internal_trip_operation(self.env):
            for record in self.sorted(key=lambda x:x.vehicle_id.id):
                record.vehicle_id._fleetone_lock_identity()
                record.invalidate_recordset(['state'])
        if not is_internal_trip_operation(self.env) and set(vals) & {'di_enabled','di_task_id','di_reinspection_of','di_submission_key'}:
            raise AccessError(_('Inspection provenance is controlled by workflow.'))
        if 'template_id' in vals:
            for r in self:
                if r.line_ids and r.template_id.id != vals['template_id']:
                    if r.state != 'draft' or r.line_ids.filtered(lambda l:l.result != 'unchecked' or l.comment or l.di_photo_ids or l.di_value_entered):
                        raise ValidationError(_('Clear draft answers and photos before changing template.'))
                    r.line_ids.unlink()
        result = super().write(vals)
        if 'template_id' in vals and not is_internal_trip_operation(self.env):
            self._load_template_lines_if_needed()
        return result

    def action_reload_template(self):
        if self.mapped('line_ids').filtered(lambda l:l.di_photo_ids or l.di_value_entered):
            raise ValidationError(_('Clear draft photos and measurements before reloading the template.'))
        return super().action_reload_template()

    def _load_template_lines_if_needed(self):
        for inspection in self:
            if inspection.line_ids:
                continue
            template = inspection.template_id
            if not template:
                candidates = self.env['fleetone.trip.inspection.template'].search([
                    ('active','=',True),'|',('company_id','=',inspection.company_id.id),('company_id','=',False)])
                candidates = candidates.filtered(lambda t:t._di_applies(inspection.vehicle_id,inspection.inspection_type))
                candidates = candidates.sorted(key=lambda t:(not bool(t.di_vehicle_ids),not bool(t.di_vehicle_model_ids),
                    not bool(t.di_unit_type),not bool(t.company_id),t.di_priority,t.id))
                template = candidates[:1]
                if template:
                    inspection._internal_write({'template_id':template.id})
            if not template:
                continue
            if not template._di_applies(inspection.vehicle_id,inspection.inspection_type):
                raise ValidationError(_('Template is not applicable to this Unit, company or inspection type.'))
            commands = []
            for item in template.line_ids:
                values = {key:item[key] for key in POLICY}
                values.update({'sequence':item.sequence,'template_line_id':item.id,'name':item.name,
                    'category':item.category,'required':item.required,'repair_code_id':item.repair_code_id.id})
                commands.append((0,0,values))
            inspection.with_context(**internal_context()).write({'line_ids':commands})
        return True

    def action_post(self):
        require_trip_user(self.env)
        # Serialize both evidence and safety decisions on the same vehicle lock.
        newly_posted = self.browse()
        for r in self.sorted(key=lambda x:x.vehicle_id.id):
            r.vehicle_id._fleetone_lock_identity()
            r.env.cr.execute('SELECT id FROM fleetone_trip_inspection WHERE id=%s FOR UPDATE',(r.id,))
            r.invalidate_recordset()
            if r.state == 'posted':
                continue
            newly_posted |= r
            if r.di_enabled:
                if r.inspection_datetime > fields.Datetime.now() + timedelta(minutes=5):
                    raise ValidationError(_('Inspection time cannot be in the future.'))
                if not r.template_id or not r.template_id._di_applies(r.vehicle_id,r.inspection_type):
                    raise ValidationError(_('Select an active template applicable to this Unit and inspection type.'))
                if not r.di_confirmed:
                    raise ValidationError(_('Confirm the inspection before posting.'))
                template_ids = set(r.template_id.line_ids.ids)
                if set(r.line_ids.mapped('template_line_id').ids) != template_ids or len(r.line_ids) != len(template_ids):
                    raise ValidationError(_('Checklist does not match its template. Reload it before entering results.'))
                for line in r.line_ids:
                    line._di_validate_result()
        result = super().action_post()
        for r in newly_posted:
            if not r.di_enabled:
                continue
            for line in r.line_ids.filtered(lambda x:x.result == 'fail'):
                if line.di_route != 'manual' or line.di_critical:
                    line.action_create_tickler()
                    if line.di_route == 'repair':
                        # Automatic policy creates only a draft RO for this proven source.
                        # It does not approve costs, consume parts, or close work.
                        line.tickler_id.sudo()._di_create_repair()
            if r.di_task_id:
                task = r.di_task_id
                task.check_access('write')
                if task.vehicle_id != r.vehicle_id or task.template_id != r.template_id:
                    raise ValidationError(_('Inspection must match its obligation Unit and template.'))
                if task.state == 'pending':
                    task.with_context(**internal_context()).write({'state':'done','inspection_id':r.id})
        return result

    def action_di_reinspect(self):
        self.ensure_one(); require_trip_user(self.env); self.check_access('read')
        if self.state != 'posted':
            raise ValidationError(_('Re-inspect a posted inspection.'))
        new = self.with_context(**internal_context()).create({
            'trip_id':self.trip_id.id,'vehicle_id':self.vehicle_id.id,
            'inspection_type':self.inspection_type,'template_id':self.template_id.id,
            'di_reinspection_of':self.id})
        return {'type':'ir.actions.act_window','res_model':self._name,'res_id':new.id,'view_mode':'form'}

class Line(models.Model):
    _inherit = 'fleetone.trip.inspection.line'
    di_critical = fields.Boolean(readonly=True)
    di_comment_on_fail = fields.Boolean(readonly=True)
    di_photo_on_fail = fields.Boolean(readonly=True)
    di_allow_na = fields.Boolean(readonly=True)
    di_measurement = fields.Boolean(readonly=True)
    di_min = fields.Float(readonly=True)
    di_max = fields.Float(readonly=True)
    di_unit = fields.Char(readonly=True)
    di_route = fields.Selection([('manual','Manual Tickler'),('tickler','Automatic Tickler'),('repair','Automatic Tickler + Draft RO')], default='manual', readonly=True)
    di_value = fields.Float(string='Measured Value')
    di_value_entered = fields.Boolean(string='Measurement Entered')
    di_photo_ids = fields.One2many('fleetone.inspection.photo','line_id', string='Photos')

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_trip_operation(self.env) and any((set(v) & POLICY) or v.get('tickler_id') for v in vals_list):
            raise AccessError(_('Inspection policy and finding links cannot be supplied by clients.'))
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            inspection = self.env['fleetone.trip.inspection'].browse(vals.get('inspection_id')).exists()
            if inspection:
                inspection.vehicle_id._fleetone_lock_identity()
                inspection.invalidate_recordset(['state'])
            if vals.get('template_line_id'):
                item = self.env['fleetone.trip.inspection.template.line'].browse(vals['template_line_id']).exists()
                inspection = self.env['fleetone.trip.inspection'].browse(vals.get('inspection_id')).exists()
                item.check_access('read')
                if not item or not inspection or inspection.template_id != item.template_id:
                    raise ValidationError(_('Checklist item must belong to the inspection template.'))
                vals.update({key:item[key] for key in POLICY})
                vals.update({'name':item.name,'category':item.category,'required':item.required,
                             'repair_code_id':item.repair_code_id.id})
            prepared.append(vals)
        return super().create(prepared)

    def _di_lock_draft(self):
        for ins in self.mapped('inspection_id').sorted(key=lambda x:x.vehicle_id.id):
            ins.vehicle_id._fleetone_lock_identity()
            ins.invalidate_recordset(['state'])
        self.invalidate_recordset(['inspection_state'])

    def write(self, vals):
        self._di_lock_draft()
        if not is_internal_trip_operation(self.env) and set(vals) & (POLICY | {'template_line_id','required','inspection_id','name','category','repair_code_id'}):
            raise AccessError(_('Checklist identity and policy are template snapshots.'))
        return super().write(vals)

    def unlink(self):
        self._di_lock_draft()
        return super().unlink()

    def _di_validate_result(self):
        self.ensure_one()
        if self.result == 'na' and (not self.di_allow_na or self.di_critical):
            raise ValidationError(_('N/A is not allowed: %s') % self.name)
        if self.di_measurement and self.result in ('pass','fail'):
            if not self.di_value_entered or not math.isfinite(self.di_value):
                raise ValidationError(_('Enter a finite measurement: %s') % self.name)
            outside = self.di_value < self.di_min or self.di_value > self.di_max
            if outside and self.result != 'fail':
                raise ValidationError(_('Out-of-range measurement must be Fail: %s') % self.name)
        if self.result == 'fail':
            if (self.di_comment_on_fail or self.di_critical) and not (self.comment or '').strip():
                raise ValidationError(_('Failure requires a comment: %s') % self.name)
            if self.di_photo_on_fail and not self.di_photo_ids:
                raise ValidationError(_('Failure requires a photo: %s') % self.name)
            if (self.di_critical or self.di_route != 'manual') and not self.repair_code_id:
                raise ValidationError(_('Failure routing requires a Repair Code: %s') % self.name)

    def action_create_tickler(self):
        require_trip_user(self.env)
        for line in self.sorted('id'):
            line.check_access('write')
            line.inspection_id.vehicle_id._fleetone_lock_identity()
            line.env.cr.execute('SELECT id FROM fleetone_trip_inspection_line WHERE id=%s FOR UPDATE',(line.id,))
            line.invalidate_recordset()
            if line.tickler_id:
                continue
            if not line.inspection_id.di_enabled:
                super(Line,line).action_create_tickler()
                continue
            if line.inspection_id.state != 'posted' or line.result != 'fail' or not line.repair_code_id:
                raise ValidationError(_('Only posted failures with a Repair Code can create findings.'))
            ins = line.inspection_id
            responsible = ins.trip_id.responsible_user_id
            if not responsible or not responsible.has_group('fleetone_tickler.group_fleetone_tickler_viewer'):
                responsible = self.env.user if self.env.user.has_group('fleetone_tickler.group_fleetone_tickler_viewer') else False
            # Narrow owner projection: only this immutable failed line determines the payload.
            finding = self.env['fleetone.vehicle.tickler'].sudo().with_context(**di_context(),**internal_context()).create({
                'name':_('Inspection finding: %s') % line.name,'company_id':ins.company_id.id,
                'vehicle_id':ins.vehicle_id.id,'repair_code_id':line.repair_code_id.id,
                'tickler_type':'pretrip' if ins.inspection_type == 'pretrip' else 'inspection',
                'severity':'high' if line.di_critical else 'medium','priority':'2',
                'description':line.comment or line.name,'due_date':fields.Date.context_today(line),
                'owner_id':self.env.user.id,'responsible_id':responsible.id if responsible else False,
                'ref_model':line._name,'ref_res_id':line.id,'trip_id':ins.trip_id.id,
                'trip_inspection_id':ins.id,'trip_inspection_line_id':line.id,
                'di_finding':True,'di_critical':line.di_critical})
            finding.action_open()
            line.with_context(**internal_context()).write({'tickler_id':finding.id})
        return True

class Photo(models.Model):
    _name = 'fleetone.inspection.photo'
    _description = 'Inspection Item Photo Evidence'
    _order = 'id'
    line_id = fields.Many2one('fleetone.trip.inspection.line',required=True,ondelete='cascade',index=True)
    company_id = fields.Many2one(related='line_id.company_id',store=True,index=True)
    name = fields.Char(required=True,default='Inspection photo')
    image = fields.Image(required=True,max_width=1920,max_height=1920,verify_resolution=True,attachment=False)
    note = fields.Char()

    @api.model_create_multi
    def create(self, vals_list):
        require_trip_user(self.env)
        for vals in vals_list:
            line = self.env['fleetone.trip.inspection.line'].browse(vals.get('line_id')).exists()
            line.check_access('write')
            line._di_lock_draft()
            if not line or line.inspection_id.state != 'draft':
                raise ValidationError(_('Photos may be added only to draft inspections.'))
            encoded = vals.get('image') or b''
            try:
                raw = base64.b64decode(encoded, validate=True)
            except Exception as exc:
                raise ValidationError(_('Invalid photo encoding.')) from exc
            if not raw or len(raw) > 8*1024*1024:
                raise ValidationError(_('Each inspection photo must be nonempty and at most 8 MB.'))
        return super().create(vals_list)

    def write(self, vals):
        require_trip_user(self.env)
        self.mapped('line_id')._di_lock_draft()
        if 'line_id' in vals or any(r.line_id.inspection_id.state != 'draft' for r in self):
            raise AccessError(_('Posted photo evidence cannot be changed or moved.'))
        if 'image' in vals:
            raise AccessError(_('Delete and re-add the draft photo to replace its image.'))
        return super().write(vals)

    def unlink(self):
        require_trip_user(self.env)
        self.mapped('line_id')._di_lock_draft()
        if any(r.line_id.inspection_id.state != 'draft' for r in self):
            raise AccessError(_('Posted photo evidence cannot be deleted.'))
        return super().unlink()

class Trip(models.Model):
    _inherit = 'fleetone.trip'

    def _validate_operational_readiness(self):
        result = super()._validate_operational_readiness()
        for trip in self:
            if trip.vehicle_id._fleetone_has_inspection_hold():
                raise ValidationError(_('Departure blocked: unresolved critical inspection finding.'))
        return result

    def _start_trip(self, **kwargs):
        self.ensure_one()
        self.vehicle_id._fleetone_lock_identity()
        if self.vehicle_id._fleetone_has_inspection_hold():
            raise ValidationError(_('Departure blocked: unresolved critical inspection finding.'))
        return super()._start_trip(**kwargs)

class Vehicle(models.Model):
    _inherit = 'fleet.vehicle'
    def action_fleetone_digital_inspections(self):
        self.ensure_one(); self.check_access('read')
        return {'type':'ir.actions.act_window','name':_('Digital Inspections'),
            'res_model':'fleetone.trip.inspection','view_mode':'list,form',
            'domain':[('vehicle_id','=',self.id)],'context':{'default_vehicle_id':self.id}}


class InspectionFinding(models.Model):
    _inherit = 'fleetone.vehicle.tickler'

    def _di_has_reinspection_evidence(self):
        self.ensure_one()
        original = self.trip_inspection_id
        if not original:
            return False
        jobs = self.env['fleetone.repair.job'].search([
            ('tickler_id','=',self.id),('completed','=',True),('repair_order_id.state','=','closed')])
        closed = jobs.mapped('repair_order_id').filtered('close_date').sorted('close_date',reverse=True)[:1]
        if not closed:
            return False
        return bool(self.env['fleetone.trip.inspection'].search_count([
            ('di_reinspection_of','=',original.id),('state','=','posted'),('passed','=',True),
            ('vehicle_id','=',self.vehicle_id.id),('inspection_datetime','>=',closed.close_date)]))
