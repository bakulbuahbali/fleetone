from datetime import timedelta
from odoo import models, fields, _
from odoo.exceptions import UserError, AccessError

UNIT = 'FO-TRK-001'
NEW_CODE = 'FOAD05-DRV'
AD04_CODE = 'FOAD04-DRV'

class Registry(models.AbstractModel):
    _inherit = 'queryone.handler.registry'

    def _get_handlers(self):
        handlers = super()._get_handlers()
        handlers['fleetone.ad05.driver_v1'] = dict(model='fleetone.queryone.ad05.builder', method='_queryone_handler_ad05', risk_level='medium', reset_safe=False)
        return handlers

class Builder(models.AbstractModel):
    _name = 'fleetone.queryone.ad05.builder'
    _description = 'FleetOne AD05 synthetic driver dataset'

    def _find(self, model, domain):
        return self.env[model].with_context(active_test=False).search([('company_id','=',self.env.company.id)]+domain)

    def _unique(self, model, domain):
        r = self._find(model, domain)
        if len(r)>1:
            raise UserError(_('AD05 ambiguous identity: %s') % model)
        if r and 'active' in r._fields and not r.active:
            raise UserError(_('AD05 archived identity: %s') % model)
        return r

    def _qualification_type(self, model, values):
        # Both name and code identify existing shared qualification masters.
        # Include archived rows: do not recreate or reactivate them silently.
        matches = self._find(model, ['|', ('name', '=', values['name']),
                                      ('code', '=', values['code'])])
        if len(matches) > 1:
            raise UserError(_('AD05 ambiguous qualification master: %s / %s. Review existing name and code.') % (model, values['name']))
        if matches:
            if not matches.active:
                raise UserError(_('AD05 qualification master is archived: %s') % values['name'])
            if matches.name != values['name']:
                raise UserError(_('AD05 qualification code belongs to another name: %s') % values['code'])
            if matches.category != values['category'] or (model == 'fleetone.certification.type' and matches.scope != values['scope']):
                raise UserError(_('AD05 incompatible qualification master: %s') % values['name'])
            return matches, 'reused'
        return self.env[model].create(dict(values, company_id=self.env.company.id)), 'created'

    def _owned(self, d):
        return bool(d and d.code in (AD04_CODE,NEW_CODE) and d.company_id==self.env.company and d.partner_id and d.partner_id.ref==('FOAD04-DRIVER' if d.code==AD04_CODE else 'FOAD05-DRIVER') and d.partner_id.company_id==self.env.company and d.partner_id.active and d.employee_id and d.employee_id.active and d.employee_id.company_id==self.env.company and d.employee_id.fleetone_employee_no==d.code and d.employee_id.work_contact_id==d.partner_id)

    def _plan(self):
        v=self._unique('fleet.vehicle',[('fleetone_unit_id','=',UNIT)])
        if not v or v.fleetone_vehicle_lifecycle_state!='active':
            raise UserError(_('AD05 requires active FO-TRK-001 in current company. Complete AD03 first.'))
        assigned=v.fleetone_driver_id
        if self._owned(assigned) and assigned.active:
            return v,assigned,'REUSE AD04/AD05 synthetic assigned driver'
        d=self._unique('fleetone.driver',[('code','=',NEW_CODE)])
        if d and not self._owned(d):
            raise UserError(_('AD05 driver code collision: inspect existing driver; no data changed.'))
        return v,d,'REUSE AD05 synthetic driver' if d else 'CREATE AD05 synthetic driver'

    def _queryone_handler_ad05(self, *, parameters, preview, max_rows):
        if self.env['queryone.policy.service']._environment()!='demo':
            raise AccessError(_('AD05 requires isolated QueryOne Demo environment.'))
        for group in ('queryone.group_queryone_operator','fleetone_base.group_fleetone_manager','fleetone_driver.group_driver_manager','fleetone_license_cert.group_license_cert_manager'):
            if not self.env.user.has_group(group):
                raise AccessError(_('AD05 required group: %s')%group)
        if parameters or max_rows<30:
            raise UserError(_('AD05 needs no parameters and Max Rows >= 30.'))
        v,d,plan=self._plan()
        evidence={}
        def ev(r, ownership):
            key=(r._name,r.id)
            previous=evidence.get(key)
            if not previous or (previous['ownership_type']=='reused' and ownership!='reused'):
                evidence[key]={'model_name':r._name,'res_id':r.id,'external_key':'FOAD05:C%s:%s:%s'%(self.env.company.id,r._name,r.id),'ownership_type':ownership,'note':'Synthetic advertising dataset; not official qualification evidence.'}
            return r
        def one(model,domain,vals):
            r=self._unique(model,domain)
            if r: return ev(r,'reused')
            return ev(self.env[model].create(dict(vals,company_id=self.env.company.id)),'created')
        def result(d,action):
            rows=[['Target unit',UNIT,'PRESERVE'],['Plan',plan,action],['Driver Code',d.code if d else NEW_CODE,action],['Driver Name',d.name if d else 'Ardi Pratama',action],['Driver Status',d.state if d else 'draft → active',action],['Operationally Eligible',str(d.operational_eligible) if d else 'Verify after activation',action],['License / Certification Status',d.license_cert_compliance_status if d else 'Create synthetic evidence',action],['License Count',str(d.license_count) if d else '0',action],['Certification Count',str(d.certification_count) if d else '0',action],['Department',d.department_id.display_name if d and d.department_id else '-',action],['Home Location',d.home_location_id.display_name if d and d.home_location_id else '-',action],['Current Units',', '.join(d.vehicle_ids.mapped('fleetone_unit_id')) if d else '-',action]]
            if preview:
                rows.append(['Next Action','Run related AD05 Scenario; no data written. Existing non-synthetic drivers will not be modified.','PREVIEW'])
            else:
                good=bool(d.active and d.state=='active' and d.operational_eligible and d.license_cert_operationally_compliant and d.license_ids.filtered(lambda x:x.state=='active' and x.expiry_status!='expired' and x.compliance_status!='non_compliant') and d.certification_ids.filtered(lambda x:x.state=='active' and x.result_status=='pass' and x.expiry_status!='expired' and x.compliance_status!='non_compliant'))
                rows.append(['Acceptance','Active eligible driver with valid license and passed certification' if good else 'Review qualification or lifecycle history; no existing adverse evidence overwritten','PASS' if good else 'INCOMPLETE'])
                rows.append(['Next Action','FleetOne Master → Drivers & Mechanics → Driver / Mechanic Master → search '+d.code,'SCREENSHOT'])
            return dict(columns=[{'name':n,'type_code':'char'} for n in ('Item','Actual / planned value','Outcome')],rows=rows,row_count=len(rows),affected_rows=0 if preview else sum(e['ownership_type']!='reused' for e in evidence.values()),provenance=[] if preview else list(evidence.values()),message='AD05 preview: read only.' if preview else 'AD05 completed; inspect Acceptance and Driver Code before screenshot.')
        if preview: return result(d,'PREVIEW')
        v._fleetone_lock_identity()
        v.invalidate_recordset()
        v,d,plan=self._plan()
        if not d:
            # Do not attach existing unrelated people merely because a name matches.
            p=one('res.partner',[('ref','=','FOAD05-DRIVER')],{'name':'Ardi Pratama','ref':'FOAD05-DRIVER','is_company':False})
            emp=one('hr.employee',[('fleetone_employee_no','=',NEW_CODE)],{'name':'Ardi Pratama','fleetone_employee_no':NEW_CODE,'work_contact_id':p.id})
            if emp.work_contact_id!=p or emp.fleetone_driver_id or p.name!='Ardi Pratama' or emp.name!='Ardi Pratama':
                raise UserError(_('AD05 synthetic contact/employee identity collision.'))
            d=one('fleetone.driver',[('code','=',NEW_CODE)],{'name':'Ardi Pratama','code':NEW_CODE,'employee_id':emp.id,'partner_id':p.id,'driver_type':'employee','is_driver':True,'is_mechanic':False,'employee_number':'DRV-005','date_hired':fields.Date.context_today(self)-timedelta(days=365),'department_id':v.fleetone_department_id.id,'home_location_id':v.fleetone_location_id.id})
            if not self._owned(d): raise UserError(_('AD05 synthetic profile identity check failed.'))
            d.action_sync_profile_links()
            ev(emp,'updated')
        else: ev(d,'reused')
        if not self._owned(d): raise UserError(_('AD05 will only enrich explicitly marked synthetic profiles.'))
        if d.state=='draft':
            d.action_activate(); ev(d,'updated')
        if not d.operational_eligible: raise UserError(_('AD05 driver not eligible; existing status preserved.'))
        vals={}
        if not d.department_id and v.fleetone_department_id: vals['department_id']=v.fleetone_department_id.id
        if not d.home_location_id and v.fleetone_location_id: vals['home_location_id']=v.fleetone_location_id.id
        if vals: d.write(vals); ev(d,'updated')
        today=fields.Date.context_today(self)
        dates={'issue_date':today-timedelta(days=1),'effective_date':today-timedelta(days=1),'expiry_date':today+timedelta(days=365)}
        common=dict(dates,driver_id=d.id,employee_id=d.employee_id.id,partner_id=d.partner_id.id)
        # Existing evidence, including expired/adverse history, is never renewed or overwritten.
        if not d.license_ids:
            kind, ownership=self._qualification_type('fleetone.license.type',{'name':'SIM B II Umum','code':'FOAD05-SIM','category':'driver','scope':'internal','requires_expiry_date':True})
            ev(kind,ownership)
            if kind.category!='driver': raise UserError(_('AD05 license type collision.'))
            r=one('fleetone.driver.license',[('driver_id','=',d.id),('reference','=','FOAD05-LIC-'+d.code)],dict(common,license_type_id=kind.id,name=kind.name,license_class=kind.name,license_number='FOAD05-LIC-'+d.code,reference='FOAD05-LIC-'+d.code))
            if r.state=='draft': r.action_activate_record(); ev(r,'updated')
        if not d.certification_ids:
            kind, ownership=self._qualification_type('fleetone.certification.type',{'name':'Defensive Driving','code':'FOAD05-SAFE','category':'safety','scope':'person','requires_expiry':True})
            ev(kind,ownership)
            if kind.category!='safety' or kind.scope!='person': raise UserError(_('AD05 certification type collision.'))
            r=one('fleetone.driver.certification',[('driver_id','=',d.id),('reference','=','FOAD05-CERT-'+d.code)],dict(common,certification_type_id=kind.id,name=kind.name,certification_category='safety',reference='FOAD05-CERT-'+d.code,certificate_number='FOAD05-CERT-'+d.code))
            if r.state=='draft': r.action_mark_passed(); ev(r,'updated')
        # Never replace existing assignments; do not create trip or assignment history.
        if not v.driver_id and not v.fleetone_driver_id:
            v.write({'fleetone_driver_id':d.id}); ev(v,'updated')
        self.env.flush_all()
        self.env.invalidate_all()
        return result(d,'ACTUAL')
