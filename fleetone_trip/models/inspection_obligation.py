"""Explicit expected inspections: completion is distinct from a passing result."""
from datetime import timedelta
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import require_trip_manager, require_trip_user, internal_context, is_internal_trip_operation

class Plan(models.Model):
    _name = 'fleetone.inspection.plan'
    _description = 'Recurring Inspection Plan'
    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company',required=True,default=lambda s:s.env.company,index=True)
    vehicle_id = fields.Many2one('fleet.vehicle',required=True,ondelete='restrict')
    template_id = fields.Many2one('fleetone.trip.inspection.template',required=True,ondelete='restrict')
    inspection_type = fields.Selection([('pretrip','Pre-Trip'),('posttrip','Post-Trip')],required=True,default='pretrip')
    responsible_id = fields.Many2one('res.users',required=True,default=lambda s:s.env.user)
    interval_days = fields.Integer(required=True,default=1)
    next_due = fields.Datetime(required=True,index=True)
    lead_hours = fields.Integer(default=24,required=True)

    @api.constrains('company_id','vehicle_id','template_id','interval_days','lead_hours','inspection_type','responsible_id')
    def _validate_plan(self):
        for r in self:
            if r.interval_days < 1 or r.lead_hours < 0 or r.lead_hours > 720:
                raise ValidationError(_('Interval must be positive; lead time must be 0–720 hours.'))
            if r.vehicle_id.company_id != r.company_id or not r.template_id._di_applies(r.vehicle_id,r.inspection_type):
                raise ValidationError(_('Plan Unit, company and template must match.'))
            if r.company_id not in r.responsible_id.company_ids or r.responsible_id.share:
                raise ValidationError(_('Responsible user must be internal and allowed in this company.'))

    def action_generate(self):
        require_trip_manager(self.env)
        return self._generate_tasks()

    def _generate_tasks(self):
        now = fields.Datetime.now()
        remaining = 200
        for plan in self.sorted('id'):
            plan.check_access('write')
            self.env.cr.execute('SELECT id FROM fleetone_inspection_plan WHERE id=%s FOR UPDATE',(plan.id,))
            plan.invalidate_recordset()
            if not plan.active or plan.vehicle_id.fleetone_vehicle_lifecycle_state in ('sold','retired'):
                continue
            while remaining and plan.next_due <= now + timedelta(hours=plan.lead_hours):
                due = plan.next_due
                Task = self.env['fleetone.inspection.task']
                if not Task.search_count([('plan_id','=',plan.id),('due_at','=',due)]):
                    Task.with_context(**internal_context()).create({
                        'name':'%s — %s' % (plan.name,due),'plan_id':plan.id,
                        'vehicle_id':plan.vehicle_id.id,'company_id':plan.company_id.id,
                        'template_id':plan.template_id.id,'inspection_type':plan.inspection_type,
                        'responsible_id':plan.responsible_id.id,'due_at':due})
                plan.next_due = due + timedelta(days=plan.interval_days)
                remaining -= 1
            if not remaining:
                break
        return True

    @api.model
    def _cron_generate(self):
        # Cron uses its configured identity and company rules; no cross-company sudo.
        plans = self.search([('active','=',True),('next_due','<=',fields.Datetime.now()+timedelta(days=30))],
                            order='next_due,id',limit=200)
        return plans._generate_tasks()

class Task(models.Model):
    _name = 'fleetone.inspection.task'
    _description = 'Expected Inspection / Obligation'
    _order = 'due_at,id'
    name = fields.Char(required=True)
    plan_id = fields.Many2one('fleetone.inspection.plan',ondelete='restrict',required=True,index=True)
    company_id = fields.Many2one('res.company',required=True,index=True)
    vehicle_id = fields.Many2one('fleet.vehicle',required=True,ondelete='restrict',index=True)
    template_id = fields.Many2one('fleetone.trip.inspection.template',required=True,ondelete='restrict')
    inspection_type = fields.Selection([('pretrip','Pre-Trip'),('posttrip','Post-Trip')],required=True)
    responsible_id = fields.Many2one('res.users',required=True)
    due_at = fields.Datetime(required=True,index=True)
    state = fields.Selection([('pending','Pending'),('done','Inspected')],default='pending',required=True,readonly=True,index=True)
    inspection_id = fields.Many2one('fleetone.trip.inspection',readonly=True,ondelete='restrict')
    overdue = fields.Boolean(compute='_compute_overdue',search='_search_overdue')
    _slot_unique = models.Constraint('UNIQUE(plan_id,due_at)','An inspection obligation already exists for this plan and due time.')

    def _compute_overdue(self):
        for r in self:
            r.overdue = r.state == 'pending' and r.due_at < fields.Datetime.now()

    def _search_overdue(self, operator, value):
        if operator in ('=','==','!='):
            wanted = {bool(value)} if operator != '!=' else {not bool(value)}
        elif operator in ('in','not in'):
            wanted = {bool(v) for v in value}
            if operator == 'not in':
                wanted = {True,False} - wanted
        else:
            raise ValidationError(_('Unsupported overdue search operator.'))
        if wanted == {True,False}:
            return []
        if not wanted:
            return [('id','=',0)]
        positive_domain = [('state','=','pending'),('due_at','<',fields.Datetime.now())]
        return positive_domain if True in wanted else ['|',('state','!=','pending'),('due_at','>=',fields.Datetime.now())]

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_trip_operation(self.env):
            raise AccessError(_('Generate obligations from an inspection plan.'))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_trip_operation(self.env):
            raise AccessError(_('Inspection obligations are completed through posted inspections.'))
        return super().write(vals)

    def unlink(self):
        raise AccessError(_('Inspection obligations are retained for audit. Archive the plan to stop new obligations.'))

    def action_inspect(self):
        self.ensure_one(); require_trip_user(self.env); self.check_access('write')
        self.env.cr.execute('SELECT id FROM fleetone_inspection_task WHERE id=%s FOR UPDATE',(self.id,))
        self.invalidate_recordset()
        record = self.inspection_id or self.env['fleetone.trip.inspection'].search([('di_task_id','=',self.id)],limit=1)
        if not record:
            record = self.env['fleetone.trip.inspection'].with_context(**internal_context()).create({
                'vehicle_id':self.vehicle_id.id,'inspection_type':self.inspection_type,
                'template_id':self.template_id.id,'di_task_id':self.id})
        return {'type':'ir.actions.act_window','res_model':'fleetone.trip.inspection','res_id':record.id,'view_mode':'form'}
