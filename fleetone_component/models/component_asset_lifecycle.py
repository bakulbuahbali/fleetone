from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from .component_lifecycle_common import CAPABILITY,TOKEN_KEY,trusted,installer,manager,scope,nonnegative,counter_delta,unit_snapshot,union_hours


class ComponentInstallation(models.Model):
    _name='fleetone.component.installation'
    _description='Component Installation Segment'
    _order='start_date desc,id desc'
    registry_id=fields.Many2one('fleetone.component.registry',required=True,ondelete='restrict')
    company_id=fields.Many2one(related='registry_id.company_id',store=True)
    vehicle_id=fields.Many2one('fleet.vehicle',required=True,ondelete='restrict')
    parent_id=fields.Many2one('fleetone.component.registry',ondelete='restrict')
    position_id=fields.Many2one('fleetone.component.position',ondelete='restrict')
    start_date=fields.Date(required=True)
    end_date=fields.Date()
    state=fields.Selection([('open','Open'),('closed','Closed')],default='open',required=True)
    open_key=fields.Char(compute='_compute_key',store=True)
    start_km=fields.Float(); end_km=fields.Float(); delta_km=fields.Float()
    start_hours=fields.Float(); end_hours=fields.Float(); delta_hours=fields.Float()
    start_cycles=fields.Float(); end_cycles=fields.Float(); delta_cycles=fields.Float()
    source_km=fields.Char(); source_hours=fields.Char(); source_cycles=fields.Char()
    reference=fields.Char()
    _unique_open=models.Constraint('UNIQUE(open_key)','A component may have only one open installation.')

    @api.depends('registry_id','state')
    def _compute_key(self):
        for r in self:r.open_key=str(r.registry_id.id) if r.state=='open' else False

    @api.model_create_multi
    def create(self,vals_list):
        if not trusted(self.env):raise AccessError(_('Installation history is created by lifecycle actions.'))
        return super().create(vals_list)

    def write(self,vals):
        if not trusted(self.env):raise AccessError(_('Installation history is immutable outside lifecycle actions.'))
        if any(r.state=='closed' for r in self):raise UserError(_('Closed installation segments cannot be changed.'))
        return super().write(vals)

    def unlink(self):raise AccessError(_('Installation history cannot be deleted.'))


class ComponentAssemblyLink(models.Model):
    _name='fleetone.component.assembly.link'
    _description='Component Assembly Membership History'
    _order='id desc'
    parent_id=fields.Many2one('fleetone.component.registry',required=True,ondelete='restrict')
    child_id=fields.Many2one('fleetone.component.registry',required=True,ondelete='restrict')
    company_id=fields.Many2one(related='parent_id.company_id',store=True)
    start_date=fields.Date(required=True)
    end_date=fields.Date()
    state=fields.Selection([('open','Open'),('closed','Closed')],required=True,default='open')
    open_key=fields.Char(compute='_compute_key',store=True)
    reference=fields.Char(required=True)
    _unique_child=models.Constraint('UNIQUE(open_key)','A child can belong to only one current assembly.')

    @api.depends('child_id','state')
    def _compute_key(self):
        for r in self:r.open_key=str(r.child_id.id) if r.state=='open' else False

    @api.model_create_multi
    def create(self,vals_list):
        if not trusted(self.env):raise AccessError(_('Use assembly actions.'))
        return super().create(vals_list)

    def write(self,vals):
        if not trusted(self.env) or any(r.state=='closed' for r in self):raise AccessError(_('Assembly evidence is protected.'))
        return super().write(vals)

    def unlink(self):raise AccessError(_('Assembly evidence cannot be deleted.'))


class ComponentMovement(models.Model):
    _name='fleetone.component.movement'
    _description='Component Custody Movement'
    _order='id desc'
    registry_id=fields.Many2one('fleetone.component.registry',required=True,ondelete='restrict')
    company_id=fields.Many2one(related='registry_id.company_id',store=True)
    date=fields.Date(required=True)
    from_location_id=fields.Many2one('fleetone.component.location',ondelete='restrict')
    to_location_id=fields.Many2one('fleetone.component.location',ondelete='restrict')
    reference=fields.Char(required=True)
    user_id=fields.Many2one('res.users',default=lambda s:s.env.user,required=True)

    @api.model_create_multi
    def create(self,vals_list):
        if not trusted(self.env):raise AccessError(_('Use component placement actions.'))
        return super().create(vals_list)

    def write(self,vals):raise AccessError(_('Custody movements are immutable.'))
    def unlink(self):raise AccessError(_('Custody movements cannot be deleted.'))


class ComponentAssetLifecycle(models.Model):
    _inherit='fleetone.component.registry'
    parent_id=fields.Many2one('fleetone.component.registry',readonly=True,ondelete='restrict',index=True)
    child_ids=fields.One2many('fleetone.component.registry','parent_id',readonly=True)
    current_location_id=fields.Many2one('fleetone.component.location',readonly=True,ondelete='restrict')
    position_id=fields.Many2one('fleetone.component.position',readonly=True,ondelete='restrict')
    purchase_date=fields.Date()
    purchase_cost=fields.Monetary(currency_field='lifecycle_currency_id')
    purchase_vendor_id=fields.Many2one('res.partner',ondelete='restrict')
    purchase_reference=fields.Char()
    lifecycle_currency_id=fields.Many2one(related='company_id.currency_id')
    condition=fields.Selection([('new','New'),('serviceable','Serviceable'),('repair','Needs Repair'),('overhaul','Needs Overhaul'),('scrap_candidate','Scrap Candidate')],default='new')
    installation_ids=fields.One2many('fleetone.component.installation','registry_id',readonly=True)
    movement_ids=fields.One2many('fleetone.component.movement','registry_id',readonly=True)
    assembly_link_ids=fields.One2many('fleetone.component.assembly.link','parent_id',readonly=True)
    tracking_ready=fields.Boolean(default=False,readonly=True,copy=False)
    opening_km=fields.Float(readonly=True,copy=False)
    opening_hours=fields.Float(readonly=True,copy=False)
    opening_cycles=fields.Float(readonly=True,copy=False)
    opening_reference=fields.Char(readonly=True,copy=False)
    usage_km=fields.Float(compute='_compute_usage',store=False)
    usage_hours=fields.Float(compute='_compute_usage',store=False)
    usage_cycles=fields.Float(compute='_compute_usage',store=False)
    usage_review=fields.Boolean(compute='_compute_usage')
    usage_review_reason=fields.Char(compute='_compute_usage')
    warranty_usage_baseline_km=fields.Float(readonly=True,copy=False)
    warranty_usage_baseline_hours=fields.Float(readonly=True,copy=False)
    warranty_baseline_set=fields.Boolean(readonly=True,copy=False)

    def _lock_lifecycle(self):
        installer(self.env)
        # Serializes all tree/lifecycle changes for a company, including attach races.
        for company in self.mapped('company_id').sorted('id'):
            self.env.cr.execute('SELECT pg_advisory_xact_lock(%s,%s)',(176031,company.id))
        self.invalidate_recordset()

    def _tree(self):
        self.ensure_one()
        result=self; frontier=self
        while frontier:
            children=self.with_context(active_test=False).search([('parent_id','in',frontier.ids)])
            if children & result:raise ValidationError(_('Circular physical assembly detected.'))
            result|=children;frontier=children
        return result

    def _lifecycle_write(self,vals):
        return self.with_context(**{TOKEN_KEY:CAPABILITY,'_fleetone_component_lifecycle_internal':True}).write(vals)

    def _create_lifecycle_event(self,*args,**kwargs):
        return super(ComponentAssetLifecycle,self.with_context(**{TOKEN_KEY:CAPABILITY}))._create_lifecycle_event(*args,**kwargs)

    @api.model_create_multi
    def create(self,vals_list):
        protected={'report_usage_km','report_usage_hours','report_warranty_status','report_updated_at','parent_id','current_location_id','position_id','opening_km','opening_hours','opening_cycles','opening_reference','warranty_baseline_set','warranty_usage_baseline_km','warranty_usage_baseline_hours'}
        if not trusted(self.env) and any(protected.intersection(v) for v in vals_list):raise AccessError(_('Use component lifecycle actions for location, assembly and opening usage.'))
        if not trusted(self.env) and any(v.get('state','draft')!='draft' or v.get('vehicle_id') for v in vals_list):raise AccessError(_('New components must start in Draft without a vehicle.'))
        return super().create([dict(v,tracking_ready=True) for v in vals_list])

    def write(self,vals):
        if vals.get('active') is False and any(r.state=='installed' or r.parent_id or r.with_context(active_test=False).child_ids for r in self):raise UserError(_('Detach/remove active physical memberships before archiving.'))
        protected={'state','vehicle_id','parent_id','current_location_id','position_id','tracking_ready','opening_km','opening_hours','opening_cycles','opening_reference','warranty_usage_baseline_km','warranty_usage_baseline_hours','warranty_baseline_set','install_date','remove_date','install_odometer_km','remove_odometer_km','install_hours','remove_hours'}
        if protected.intersection(vals) and not trusted(self.env):raise AccessError(_('Use controlled component lifecycle actions.'))
        if {'name','serial_no','company_id','template_id'}.intersection(vals) and not trusted(self.env):
            if any(r.state!='draft' or r.event_ids for r in self):raise UserError(_('Physical identity is frozen after lifecycle evidence exists.'))
        return super().write(vals)

    @api.constrains('parent_id','current_location_id','position_id','company_id')
    def _check_assembly_scope(self):
        for r in self:
            scope(r,r.parent_id,r.current_location_id,r.position_id)
            r._tree()
            if r.position_id.type_id and r.position_id.type_id!=r.template_id.component_type_id:raise ValidationError(_('Position is not intended for this Component Type.'))

    @api.constrains('purchase_cost','purchase_vendor_id','company_id')
    def _check_purchase(self):
        for r in self:nonnegative(r.purchase_cost);scope(r,r.purchase_vendor_id)

    def action_set_in_stock(self):
        self._lock_lifecycle()
        if any(r.parent_id for r in self):raise UserError(_('Receive the root assembly first.'))
        return super().action_set_in_stock()

    def _enabled_axes(self):
        self.ensure_one();t=self.template_id
        return [a for a,on in [('km',t.track_distance),('hours',t.track_hours),('cycles',t.track_cycles)] if on]

    def _own_counter(self,axis):
        kinds={'km':['km'],'hours':['hours','engine_hours','runtime'],'cycles':['cycles']}[axis]
        readings=self.with_context(active_test=False).meter_ids.filtered(lambda m:m.meter_type in kinds).sorted(lambda m:(m.reading_date,m.id))
        # Select one hour dialect; do not add hours and runtime as separate counters.
        if axis=='hours' and readings:
            kind=readings[-1].meter_type;readings=readings.filtered(lambda m:m.meter_type==kind)
        if not readings:return None
        offset=0;previous=0
        for line in readings:
            if line.is_reset:offset+=previous
            elif line.value<previous:raise ValidationError(_('Review component counter continuity.'))
            previous=line.value
        return offset+previous

    def _usage_values(self):
        self.ensure_one();totals={a:getattr(self,'opening_'+a) for a in ('km','hours','cycles')};issues=[]
        if not self.tracking_ready:issues.append(_('Historical opening usage has not been verified.'))
        if self.template_id.usage_basis=='component':
            for axis in self._enabled_axes():
                val=self._own_counter(axis)
                if val is None:issues.append(_('Missing own counter: %s')%axis)
                else:totals[axis]+=val
        else:
            for segment in self.installation_ids:
                snapshot=unit_snapshot(self.env,segment.vehicle_id) if segment.state=='open' else {}
                for axis in self._enabled_axes():
                    origin=getattr(segment,'source_'+axis)
                    if not origin:issues.append(_('Missing installation counter: %s')%axis);continue
                    if segment.state=='closed':totals[axis]+=getattr(segment,'delta_'+axis)
                    elif axis not in snapshot or snapshot[axis][1]!=origin:
                        issues.append(_('Current %s meter/source needs review.')%axis)
                    else:
                        try:totals[axis]+=counter_delta(getattr(segment,'start_'+axis),snapshot[axis][0])
                        except ValidationError:issues.append(_('Current %s is below installation baseline.')%axis)
        return totals,issues

    @api.depends('installation_ids','opening_km','opening_hours','opening_cycles','meter_ids','tracking_ready')
    def _compute_usage(self):
        for r in self:
            vals,issues=r._usage_values()
            r.usage_km=vals['km'];r.usage_hours=vals['hours'];r.usage_cycles=vals['cycles']
            r.usage_review=bool(issues);r.usage_review_reason='; '.join(issues)

    def _snapshot(self,vehicle,km=0,hours=0,closing=False):
        self.ensure_one();nonnegative(km,hours);snap=unit_snapshot(self.env,vehicle)
        for axis,val in [('km',km),('hours',hours)]:
            if axis not in snap and not self.template_id.component_type_id:snap[axis]=(val,'manual')
            elif val and axis in snap and abs(val-snap[axis][0])>0.01:
                raise UserError(_('Entered %s differs from current vehicle meter. Post/check the vehicle reading first.')%axis)
        for axis in self._enabled_axes():
            if axis not in snap and self.template_id.usage_basis=='vehicle':raise UserError(_('A verified vehicle %s reading is required before installation/removal.')%axis)
        return snap

    def _install_one(self,vehicle,date,km,hours,note):
        self.ensure_one()
        if not self.tracking_ready:raise UserError(_('Verify opening usage using Adopt History first.'))
        if self.template_id.compatible_vehicle_model_ids and vehicle.model_id not in self.template_id.compatible_vehicle_model_ids:
            raise UserError(_('Vehicle model is not compatible with this component Product/Template.'))
        snap=self._snapshot(vehicle,km,hours)
        event=super(ComponentAssetLifecycle,self)._action_install_component(vehicle,install_date=date,odometer_km=snap.get('km',(0,''))[0],hour_meter=snap.get('hours',(0,''))[0],note=note)
        vals={'registry_id':self.id,'vehicle_id':vehicle.id,'parent_id':self.parent_id.id,'position_id':self.position_id.id,'start_date':date,'reference':note}
        for axis in ('km','hours','cycles'):
            if axis in snap:vals['start_'+axis]=snap[axis][0];vals['source_'+axis]=snap[axis][1]
        self.env['fleetone.component.installation'].with_context(**{TOKEN_KEY:CAPABILITY}).create(vals)
        if not self.warranty_baseline_set:
            totals,_issues=self._usage_values()
            self._lifecycle_write({'warranty_baseline_set':True,'warranty_usage_baseline_km':totals['km'],'warranty_usage_baseline_hours':totals['hours']})
        self._lifecycle_write({'current_location_id':False})
        return event

    def _action_install_component(self,vehicle,install_date=None,odometer_km=0.0,hour_meter=0.0,note=False):
        self.ensure_one();self._lock_lifecycle()
        if self.parent_id:raise UserError(_('Move/install the root assembly, or detach this child first.'))
        date=fields.Date.to_date(install_date or fields.Date.context_today(self));result=False
        if date!=fields.Date.context_today(self):raise UserError(_('Installation uses current meters. Use Adopt History for verified historical data.'))
        for r in self._tree().sorted('id'):
            event=r._install_one(vehicle,date,odometer_km,hour_meter,note)
            if r==self:result=event
        return result

    def _remove_one(self,date,km,hours,reason,note):
        self.ensure_one()
        segment=self.installation_ids.filtered(lambda s:s.state=='open')
        if len(segment)!=1:raise UserError(_('Adopt/verify the existing installation history before removal.'))
        if date<segment.start_date:raise UserError(_('Removal date precedes installation.'))
        snap=self._snapshot(self.vehicle_id,km,hours,closing=True);vals={'end_date':date,'state':'closed'}
        for axis in self._enabled_axes():
            if self.template_id.usage_basis=='component':continue
            if axis not in snap or snap[axis][1]!=getattr(segment,'source_'+axis):raise UserError(_('Counter source changed; reconcile it before removal.'))
            vals['end_'+axis]=snap[axis][0];vals['delta_'+axis]=counter_delta(getattr(segment,'start_'+axis),snap[axis][0])
        segment.with_context(**{TOKEN_KEY:CAPABILITY}).write(vals)
        return super(ComponentAssetLifecycle,self)._action_remove_component(remove_date=date,odometer_km=snap.get('km',(0,''))[0],hour_meter=snap.get('hours',(0,''))[0],reason=reason,note=note)

    def _action_remove_component(self,remove_date=None,odometer_km=0.0,hour_meter=0.0,reason=False,note=False):
        self.ensure_one();self._lock_lifecycle()
        if self.parent_id:raise UserError(_('Detach the child with Assembly & Custody, or remove the root assembly.'))
        date=fields.Date.to_date(remove_date or fields.Date.context_today(self));result=False
        if date!=fields.Date.context_today(self):raise UserError(_('Removal uses current meters and must be dated today.'))
        for r in self._tree().sorted('id'):
            event=r._remove_one(date,odometer_km,hour_meter,reason,note)
            if r==self:result=event
        return result

    def action_mark_scrapped(self):
        self._lock_lifecycle()
        if any(r.parent_id or r.with_context(active_test=False).child_ids for r in self):raise UserError(_('Detach all parent/child memberships before scrapping an individual asset.'))
        return super().action_mark_scrapped()

    def action_component_operation(self):
        self.ensure_one()
        return {'type':'ir.actions.act_window','name':_('Assembly & Custody'),'res_model':'fleetone.component.operation.wizard','view_mode':'form','target':'new','context':{'default_registry_id':self.id}}

    def action_component_service(self):
        self.ensure_one()
        return {'type':'ir.actions.act_window','name':_('Component Services'),'res_model':'fleetone.component.service','view_mode':'list,form','domain':[('registry_id','=',self.id)],'context':{'default_registry_id':self.id}}

    def fleetone_evaluate_warranty_at(self,as_of=None,odometer=None,hours=None):
        self.ensure_one();vals,issues=self._usage_values()
        # Historical evidence requires a historical ledger calculation, never current coverage.
        day=fields.Date.to_date(as_of or fields.Date.context_today(self))
        if issues or not self.warranty_baseline_set or day!=fields.Date.context_today(self):
            return {'state':'review','message':_('Review component lifetime/warranty evidence.'),'reasons':issues or [_('Historical assessment or missing warranty baseline.')],'reference':self.name}
        if self.warranty_start_date and day<self.warranty_start_date:
            return {'state':'expired','message':_('Warranty coverage has not started.'),'reasons':[],'reference':self.name}
        axes=self._enabled_axes()
        if (self.warranty_limit_km and 'km' not in axes) or (self.warranty_limit_hours and 'hours' not in axes):
            return {'state':'review','message':_('Warranty axis is not tracked by this component.'),'reasons':[],'reference':self.name}
        if self.vehicle_id and (odometer is not None or hours is not None):
            snapshot=unit_snapshot(self.env,self.vehicle_id)
            for axis,value in [('km',odometer),('hours',hours)]:
                if value is not None and axis in self._enabled_axes() and (axis not in snapshot or abs(value-snapshot[axis][0])>0.01):
                    return {'state':'review','message':_('Proposed assessment meter differs from current verified evidence.'),'reasons':[],'reference':self.name}
        policy=self.warranty_policy_id;checks=[]
        if self.warranty_end_date:checks.append(('date',day>self.warranty_end_date))
        if self.warranty_limit_km:checks.append(('km',vals['km']-self.warranty_usage_baseline_km>=self.warranty_limit_km))
        if self.warranty_limit_hours:checks.append(('hours',vals['hours']-self.warranty_usage_baseline_hours>=self.warranty_limit_hours))
        mode=policy.expiry_rule if policy else 'any'
        selected=[expired for kind,expired in checks if mode not in ('date_only','km_only','hours_only') or kind==mode.replace('_only','')]
        if not selected:state='unknown'
        else:state='expired' if (all(selected) if mode=='all' else any(selected)) else 'in_warranty'
        return {'state':state,'message':_('Evaluated using cumulative component usage.'),'reasons':[],'reference':self.name}


class ComponentWarrantyLifetime(models.Model):
    _inherit='fleetone.component.registry'
    # Odoo validates selection cleanup during registry setup, even for computed fields.
    # Keep the fallback in the declared selection; never default missing evidence to coverage.
    warranty_status=fields.Selection(selection_add=[('review','Review')],default='unknown',compute='_compute_warranty_status',store=False,ondelete={'review':'set default'})
    warranty_expiry_reason=fields.Char(compute='_compute_warranty_status',store=False)

    def _compute_warranty_status(self):
        for r in self:
            result=r.fleetone_evaluate_warranty_at()
            r.warranty_status=result['state'];r.warranty_expiry_reason=result['message']


class ComponentEventCapability(models.Model):
    _inherit='fleetone.component.event'

    @api.model_create_multi
    def create(self,vals_list):
        if any(v.get('event_type') in {'receive','install','remove','replace','scrap'} for v in vals_list) and not trusted(self.env):
            raise AccessError(_('Lifecycle event creation requires an internal action capability.'))
        return super().create(vals_list)

    def write(self,vals):
        raise AccessError(_('Record a new correction event; historical events cannot be edited.'))


class ComponentReportSnapshot(models.Model):
    _inherit='fleetone.component.registry'
    report_usage_km=fields.Float(readonly=True,copy=False,string='Usage KM (Report Snapshot)')
    report_usage_hours=fields.Float(readonly=True,copy=False,string='Usage Hours (Report Snapshot)')
    report_warranty_status=fields.Selection([('unknown','Unknown'),('review','Review'),('in_warranty','In Warranty'),('expired','Expired')],default='review',readonly=True,copy=False)
    report_updated_at=fields.Datetime(readonly=True,copy=False)
    warranty_status=fields.Selection(search='_search_warranty_status')

    def _search_warranty_status(self,operator,value):
        if operator not in ('=','!=','in','not in'):raise UserError(_('Unsupported warranty search operator.'))
        values=value if isinstance(value,(list,tuple)) else [value]
        records=self.search([])
        matches=records.filtered(lambda r:(r.warranty_status in values)==(operator in ('=','in')))
        return [('id','in',matches.ids)]

    def write(self,vals):
        if {'report_usage_km','report_usage_hours','report_warranty_status','report_updated_at'}.intersection(vals) and not trusted(self.env):raise AccessError(_('Use Refresh Analysis Snapshot.'))
        return super().write(vals)

    def action_refresh_component_snapshot(self):
        installer(self.env)
        for r in self:
            r.with_context(**{TOKEN_KEY:CAPABILITY}).write({'report_usage_km':r.usage_km,'report_usage_hours':r.usage_hours,'report_warranty_status':r.warranty_status,'report_updated_at':fields.Datetime.now()})
        return True

    @api.model
    def cron_component_report_snapshot(self):
        self.search([]).action_refresh_component_snapshot()


class ComponentReadingEvidence(models.Model):
    _inherit='fleetone.component.meter'

    def write(self,vals):
        if {'registry_id','company_id','vehicle_id','template_id','meter_type','meter_label','reading_date','value','is_reset','source','active'}.intersection(vals):
            raise AccessError(_('Readings are audit evidence; record a new reading/reset with explanation instead of rewriting history.'))
        return super().write(vals)


