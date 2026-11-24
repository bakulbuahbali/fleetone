from dateutil.relativedelta import relativedelta
from odoo import api,fields,models,_
from odoo.exceptions import AccessError,UserError,ValidationError
from .component_lifecycle_common import CAPABILITY,TOKEN_KEY,trusted,installer,manager,scope,nonnegative,union_hours


class ComponentService(models.Model):
    _name='fleetone.component.service'
    _description='Component Service Work Record'
    _inherit=['mail.thread','mail.activity.mixin']
    _order='id desc'
    name=fields.Char(required=True)
    registry_id=fields.Many2one('fleetone.component.registry',required=True,ondelete='restrict')
    company_id=fields.Many2one(related='registry_id.company_id',store=True)
    currency_id=fields.Many2one(related='company_id.currency_id')
    state=fields.Selection([('draft','Draft'),('in_progress','In Progress'),('done','Done')],default='draft',required=True,readonly=True,tracking=True)
    kind=fields.Selection([('inspect','Inspection'),('failure','Failure'),('repair','Repair'),('overhaul','Overhaul'),('note','Maintenance')],required=True,default='repair')
    failure_type=fields.Char();root_cause=fields.Text();work_detail=fields.Text(required=True)
    provider_id=fields.Many2one('res.partner',ondelete='restrict')
    started_at=fields.Datetime(required=True,default=fields.Datetime.now)
    ended_at=fields.Datetime()
    cost_owner=fields.Selection([('local','Component Event'),('external','External Work Order')],required=True,default='local')
    external_reference=fields.Char()
    parts_cost=fields.Monetary();labor_cost=fields.Monetary();other_cost=fields.Monetary()
    total_cost=fields.Monetary(compute='_compute_total',store=True)
    usage_km=fields.Float(readonly=True);usage_hours=fields.Float(readonly=True);usage_cycles=fields.Float(readonly=True)
    vehicle_id=fields.Many2one('fleet.vehicle',readonly=True,ondelete='restrict')
    parent_id=fields.Many2one('fleetone.component.registry',readonly=True,ondelete='restrict')
    warranty_assessment=fields.Char(readonly=True)
    event_id=fields.Many2one('fleetone.component.event',readonly=True,ondelete='restrict')
    policy_id=fields.Many2one('fleetone.component.policy',ondelete='restrict')

    @api.depends('parts_cost','labor_cost','other_cost')
    def _compute_total(self):
        for r in self:r.total_cost=r.parts_cost+r.labor_cost+r.other_cost

    @api.constrains('parts_cost','labor_cost','other_cost','cost_owner','external_reference','started_at','ended_at','provider_id','policy_id','registry_id')
    def _check_work(self):
        for r in self:
            nonnegative(r.parts_cost,r.labor_cost,r.other_cost);scope(r,r.provider_id,r.policy_id)
            if r.policy_id and r.policy_id.registry_id!=r.registry_id:raise ValidationError(_('Policy belongs to another component.'))
            if r.ended_at and r.ended_at<r.started_at:raise ValidationError(_('Work end precedes start.'))
            if r.cost_owner=='external' and (r.total_cost or not r.external_reference):raise ValidationError(_('External-owned work requires a reference and zero local costs.'))

    @api.model_create_multi
    def create(self,vals_list):
        installer(self.env)
        protected={'state','usage_km','usage_hours','usage_cycles','vehicle_id','parent_id','event_id','warranty_assessment'}
        if any((protected-{'state'}).intersection(v) or v.get('state','draft')!='draft' for v in vals_list):raise AccessError(_('Create draft work; snapshots are controlled.'))
        return super().create(vals_list)

    def write(self,vals):
        installer(self.env)
        if not trusted(self.env) and (any(r.state=='done' for r in self) or {'state','usage_km','usage_hours','usage_cycles','vehicle_id','parent_id','event_id','warranty_assessment'}.intersection(vals)):
            raise AccessError(_('Completed service evidence/snapshots cannot be edited.'))
        if not trusted(self.env) and 'registry_id' in vals and any(r.state!='draft' for r in self):raise AccessError(_('Component identity is locked after work starts.'))
        return super().write(vals)

    def unlink(self):
        installer(self.env)
        if any(r.state!='draft' for r in self):raise AccessError(_('Started work cannot be deleted.'))
        return super().unlink()

    def action_start(self):
        for r in self:
            r.registry_id._lock_lifecycle()
            if r.state!='draft':raise UserError(_('Only draft work can start.'))
            r.with_context(**{TOKEN_KEY:CAPABILITY}).write({'state':'in_progress','vehicle_id':r.registry_id.vehicle_id.id,'parent_id':r.registry_id.parent_id.id})
        return True

    def action_complete(self):
        for r in self:
            r.registry_id._lock_lifecycle()
            if r.state!='in_progress' or not r.ended_at:raise UserError(_('Start work and enter the actual end time first.'))
            if fields.Date.to_date(r.ended_at)!=fields.Date.context_today(r):raise UserError(_('Completion uses current lifetime counters and must be dated today.'))
            if r.ended_at>fields.Datetime.now():raise UserError(_('Work completion must not be in the future.'))
            totals,issues=r.registry_id._usage_values()
            if issues:raise UserError(_('Resolve component usage evidence before completing work: %s')%'; '.join(issues))
            if r.kind=='failure' and (not r.failure_type or not r.root_cause):raise UserError(_('Failure type and root cause are required.'))
            event=self.env['fleetone.component.event'].create({'registry_id':r.registry_id.id,'template_id':r.registry_id.template_id.id,'company_id':r.company_id.id,'event_date':fields.Date.to_date(r.ended_at),'event_type':r.kind,'vehicle_id':r.vehicle_id.id,'description':r.name,'note':r.work_detail,'parts_cost':r.parts_cost,'labor_cost':r.labor_cost,'other_cost':r.other_cost,'currency_id':r.currency_id.id,'external_reference':r.external_reference})
            r.with_context(**{TOKEN_KEY:CAPABILITY}).write(dict({'state':'done','event_id':event.id,'warranty_assessment':r.registry_id.fleetone_evaluate_warranty_at()['state']},**{'usage_'+a:v for a,v in totals.items()}))
            if r.policy_id:r.policy_id._baseline_from_service(r)
        return True


class ComponentPolicy(models.Model):
    _name='fleetone.component.policy'
    _description='Component Lifetime Maintenance Policy'
    _inherit=['mail.thread','mail.activity.mixin']
    name=fields.Char(required=True)
    registry_id=fields.Many2one('fleetone.component.registry',required=True,ondelete='restrict')
    company_id=fields.Many2one(related='registry_id.company_id',store=True)
    active=fields.Boolean(default=True)
    interval_km=fields.Float();interval_hours=fields.Float();interval_cycles=fields.Float();interval_days=fields.Integer()
    advance_km=fields.Float();advance_hours=fields.Float();advance_cycles=fields.Float();advance_days=fields.Integer(default=7)
    baseline_date=fields.Date(readonly=True)
    baseline_km=fields.Float(readonly=True);baseline_hours=fields.Float(readonly=True);baseline_cycles=fields.Float(readonly=True)
    last_service_id=fields.Many2one('fleetone.component.service',readonly=True,ondelete='restrict')
    due_date=fields.Date(compute='_compute_due')
    due_state=fields.Selection([('review','Review'),('normal','Normal'),('upcoming','Upcoming'),('due','Due'),('overdue','Overdue')],compute='_compute_due')
    remaining_km=fields.Float(compute='_compute_due');remaining_hours=fields.Float(compute='_compute_due');remaining_cycles=fields.Float(compute='_compute_due')
    due_reason=fields.Char(compute='_compute_due')

    @api.model_create_multi
    def create(self,vals_list):
        manager(self.env)
        if any(set(v)&{'baseline_date','baseline_km','baseline_hours','baseline_cycles','last_service_id'} for v in vals_list):raise AccessError(_('Use verified baseline action.'))
        return super().create(vals_list)

    def write(self,vals):
        if not trusted(self.env):
            manager(self.env)
            if set(vals)&{'baseline_date','baseline_km','baseline_hours','baseline_cycles','last_service_id'}:raise AccessError(_('Baseline is controlled.'))
            if self.mapped('baseline_date') and set(vals)&{'registry_id','interval_km','interval_hours','interval_cycles','interval_days'}:raise UserError(_('Archive this policy and create a revision after baseline approval.'))
        return super().write(vals)

    def unlink(self):raise UserError(_('Archive policies to preserve work references.'))

    @api.constrains('interval_km','interval_hours','interval_cycles','interval_days','advance_km','advance_hours','advance_cycles','advance_days')
    def _check_intervals(self):
        for r in self:
            nonnegative(r.interval_km,r.interval_hours,r.interval_cycles,r.interval_days,r.advance_km,r.advance_hours,r.advance_cycles,r.advance_days)
            if not any([r.interval_km,r.interval_hours,r.interval_cycles,r.interval_days]):raise ValidationError(_('Enable at least one maintenance interval.'))
            axes=r.registry_id._enabled_axes()
            if any(getattr(r,'interval_'+a) and a not in axes for a in ('km','hours','cycles')):raise ValidationError(_('Policy axis must be tracked by the component Product/Template.'))

    def action_set_baseline(self):
        manager(self.env)
        for r in self:
            r.registry_id._lock_lifecycle()
            if r.baseline_date:raise UserError(_('Use a completed linked service to renew the baseline.'))
            vals,issues=r.registry_id._usage_values()
            if issues:raise UserError(_('Verify lifetime usage before setting a policy baseline.'))
            r.with_context(**{TOKEN_KEY:CAPABILITY}).write(dict({'baseline_date':fields.Date.context_today(r)},**{'baseline_'+a:v for a,v in vals.items()}))
        return True

    def _baseline_from_service(self,service):
        self.ensure_one()
        if service.state!='done' or service.registry_id!=self.registry_id:raise UserError(_('A completed service for this component is required.'))
        self.with_context(**{TOKEN_KEY:CAPABILITY}).write({'baseline_date':fields.Date.to_date(service.ended_at),'baseline_km':service.usage_km,'baseline_hours':service.usage_hours,'baseline_cycles':service.usage_cycles,'last_service_id':service.id})

    def _compute_due(self):
        for r in self:
            vals,issues=r.registry_id._usage_values();levels=[];reasons=[]
            r.due_date=r.baseline_date+relativedelta(days=r.interval_days) if r.baseline_date and r.interval_days else False
            for axis in ('km','hours','cycles'):
                interval=getattr(r,'interval_'+axis);remaining=getattr(r,'baseline_'+axis)+interval-vals[axis] if interval else 0
                setattr(r,'remaining_'+axis,remaining)
                if interval:
                    levels.append(3 if remaining<0 else 2 if remaining==0 else 1 if remaining<=getattr(r,'advance_'+axis) else 0)
                    reasons.append('%s: %s'%(axis,remaining))
            if r.due_date:
                days=(r.due_date-fields.Date.context_today(r)).days
                levels.append(3 if days<0 else 2 if days==0 else 1 if days<=r.advance_days else 0);reasons.append('days: %s'%days)
            r.due_state='review' if issues or not r.baseline_date else ['normal','upcoming','due','overdue'][max(levels or [0])]
            r.due_reason='; '.join(issues or reasons)

    def action_create_service(self):
        self.ensure_one();installer(self.env)
        return {'type':'ir.actions.act_window','res_model':'fleetone.component.service','view_mode':'form','target':'current','context':{'default_registry_id':self.registry_id.id,'default_policy_id':self.id,'default_name':self.name}}

    @api.model
    def cron_component_due(self):
        for p in self.search([]):
            if p.due_state not in ('upcoming','due','overdue','review'):continue
            if not p.activity_ids.filtered(lambda a:a.summary=='Component policy review'):
                p.activity_schedule('mail.mail_activity_data_todo',summary='Component policy review',note='%s: %s'%(p.registry_id.name,p.due_reason),user_id=self.env.user.id)


class ComponentLifecycleMetrics(models.Model):
    _inherit='fleetone.component.registry'
    service_ids=fields.One2many('fleetone.component.service','registry_id',readonly=True)
    policy_ids=fields.One2many('fleetone.component.policy','registry_id')
    lifecycle_cost=fields.Monetary(compute='_compute_metrics',currency_field='lifecycle_currency_id')
    repair_count=fields.Integer(compute='_compute_metrics');failure_count=fields.Integer(compute='_compute_metrics');overhaul_count=fields.Integer(compute='_compute_metrics')
    average_repair_cost=fields.Monetary(compute='_compute_metrics',currency_field='lifecycle_currency_id')
    downtime_hours=fields.Float(compute='_compute_metrics');mtbf_hours=fields.Float(compute='_compute_metrics');distance_per_failure_km=fields.Float(compute='_compute_metrics')
    cost_review=fields.Boolean(compute='_compute_metrics')
    replacement_count=fields.Integer(compute='_compute_metrics')
    replacements_per_100000_km=fields.Float(compute='_compute_metrics')
    lifecycle_cost_per_km=fields.Float(compute='_compute_metrics')

    def _compute_metrics(self):
        for r in self:
            events=r.event_ids.filtered(lambda e:e.currency_id==r.lifecycle_currency_id)
            work=r.service_ids.filtered(lambda s:s.state=='done')
            repairs=events.filtered(lambda e:e.event_type=='repair')
            failures=events.filtered(lambda e:e.event_type=='failure')
            r.repair_count=len(repairs);r.failure_count=len(failures);r.overhaul_count=len(events.filtered(lambda e:e.event_type=='overhaul'))
            r.lifecycle_cost=r.purchase_cost+sum(events.mapped('total_cost'))
            r.replacement_count=len(events.filtered(lambda e:e.event_type=='replace'))
            r.replacements_per_100000_km=r.replacement_count*100000/r.usage_km if r.usage_km and not r.usage_review else 0
            r.lifecycle_cost_per_km=r.lifecycle_cost/r.usage_km if r.usage_km and not r.usage_review else 0
            r.cost_review=bool(r.event_ids-events) or any(s.cost_owner=='external' for s in work)
            r.average_repair_cost=sum(repairs.mapped('total_cost'))/len(repairs) if repairs else 0
            r.downtime_hours=union_hours([(s.started_at,s.ended_at) for s in work if s.kind in ('failure','repair','overhaul') and s.started_at and s.ended_at])
            r.mtbf_hours=r.usage_hours/len(failures) if failures and not r.usage_review else 0
            r.distance_per_failure_km=r.usage_km/len(failures) if failures and not r.usage_review else 0


