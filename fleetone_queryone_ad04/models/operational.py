from datetime import timedelta
from odoo import models, fields, _
from odoo.exceptions import UserError, AccessError, ValidationError

UNIT = 'FO-TRK-001'
MARK = 'FOAD04'
SNAP = [
 ('Assigned Driver', 'fleetone_driver_id'),
 ('Driver Status','fleetone_ops_driver_status'), ('Mobile / Work Phone','fleetone_ops_driver_phone'),
 ('Driving License Class','fleetone_ops_driver_license_class'), ('Driving License Expiry','fleetone_ops_driver_license_expiry_display'),
 ('Medical Fitness','fleetone_ops_driver_medical_status'), ('Training & Certification','fleetone_ops_driver_cert_status'),
 ('Duty Hours Today','fleetone_ops_driver_duty_hours_display'), ('Safety Alerts','fleetone_ops_driver_safety_summary'),
 ('Vehicle Status','fleetone_ops_vehicle_status'), ('Last Odometer','fleetone_ops_last_odometer_display'),
 ('Gate Check-Out / Check-In','fleetone_ops_gate_summary'), ('Current Trip','fleetone_ops_trip_summary'),
 ('Current Location','fleetone_ops_location_summary'), ('Next Preventive Maintenance','fleetone_ops_next_pm_summary'),
 ('Open Defects / Repairs','fleetone_ops_open_repair_summary'), ('Document & Insurance Status','fleetone_ops_vehicle_compliance_summary'),
 ('Fuel Efficiency','fleetone_ops_fuel_efficiency_summary')]

class OperationalBuilder(models.AbstractModel):
    _inherit = 'fleetone.queryone.ad04.builder'

    def _queryone_handler_ad04(self, *, parameters, preview, max_rows):
        # V2 preflight and meter ownership remain authoritative.
        if self.env['queryone.policy.service']._environment() != 'demo':
            raise AccessError(_('Operational simulation requires QueryOne Demo environment on an isolated copy.'))
        super()._queryone_handler_ad04(parameters=parameters, preview=True, max_rows=max_rows)
        v = self._plan()[0]
        if max_rows < 40:
            raise UserError(_('Set Query max rows to at least 40.'))
        if any(f not in v._fields for _, f in SNAP):
            raise UserError(_('Install/upgrade Vehicle 360 Access V5 before AD04 V3.2.'))
        if preview:
            return self._op_result(v, [], [], True, 0)
        # Actual work uses ordinary ORM and documented business actions; no sudo.
        result = super()._queryone_handler_ad04(parameters=parameters, preview=False, max_rows=max_rows)
        evidence = list(result.get('provenance', []))
        stages = []
        for label, method in [('Driver / Contact', self._op_driver), ('License', self._op_license),
                              ('Medical', self._op_medical), ('Certification', self._op_cert),
                              ('Duty hours', self._op_duty), ('PM', self._op_pm),
                              ('Unit document', self._op_doc), ('Insurance', self._op_insurance), ('Repair', self._op_repair),
                              ('Fuel tickets', self._op_fuel), ('Trip / Gate', self._op_trip)]:
            local = []
            try:
                with self.env.cr.savepoint():
                    msg = method(v, local)
                    self.env.flush_all()
                evidence.extend(local)
                stages.append([label, msg, 'OK'])
            except (UserError, AccessError, ValidationError) as exc:
                # Independent domain rollback; earlier valid stages remain committed.
                stages.append([label, str(exc), 'NEEDS ACTION'])
            except Exception as exc:
                # Unexpected implementation errors must rollback whole scenario.
                raise UserError(_('AD04 V3.2 %s: %s: %s') % (label, type(exc).__name__, str(exc))) from exc
        return self._op_result(v, stages, evidence, False, result.get('affected_rows',0))

    def _op_result(self, v, stages, evidence, preview, affected):
        self.env.invalidate_all()
        v = v.exists()
        rows = []
        for label, key in SNAP:
            value = v[key]
            if key == 'fleetone_driver_id': value = value.display_name if value else ''
            value = str(value or '')
            bad = any(x in value.lower() for x in ('no data','no active trip','no gate event','no schedule','not assigned','unknown','missing','restricted','conflict','unavailable','non-compliant','expired','needs data review','not qualified','not applicable','no matching','no expiry','unfit','error'))
            # Vehicle docs deliberately say required scope unverified; that is not an error if valid evidence exists.
            status = 'REVIEW' if not value or bad else 'VISIBLE'
            rows.append([label, value or '(empty)', status])
        good = sum(r[2]=='VISIBLE' for r in rows)
        rows += stages
        if preview:
            rows.append(['Plan','Reuse target Unit ID, fill missing operational evidence via ORM; existing records are preserved.','READ ONLY'])
        rows.append(['Acceptance', '%s/18 visible without missing/restricted markers' % good, 'PREVIEW' if preview else ('PASS' if good==18 and all(r[2]=='OK' for r in stages) else 'INCOMPLETE')])
        rows.append(['Unit / Plate', '%s / %s' % (v.fleetone_unit_id, v.license_plate), 'PRESERVED'])
        return {'columns':[{'name':x,'type_code':'char'} for x in ('Indicator / Stage','Actual value / detail','Result')], 'rows':rows,'row_count':len(rows),'affected_rows':0 if preview else affected+len({(x['model_name'],x['res_id']) for x in evidence if x['ownership_type']!='reused' and ':V3:' in x.get('external_key','')}), 'provenance':list({(x['model_name'],x['external_key']):x for x in reversed(evidence)}.values()), 'message': _('AD04 V3.2 preview — no business writes.') if preview else _('AD04 V3.2 finished; inspect Acceptance row (PASS or INCOMPLETE). QueryOne Success alone is not acceptance.')}

    def _ev(self, rec, ev, ownership='created'):
        ev.append({'model_name':rec._name,'res_id':rec.id,'external_key':'FOAD04:C%s:V3:%s:%s'%(self.env.company.id,rec._name,rec.id),'ownership_type':ownership,'note':'Synthetic marketing dataset; not actual operational evidence.'})
        return rec

    def _find(self, model, domain):
        return self.env[model].search([('company_id','=',self.env.company.id)]+domain)

    def _one(self, model, domain, vals, ev):
        M=self.env[model].with_context(active_test=False)
        rec=M.search([('company_id','=',self.env.company.id)]+domain,limit=2)
        if len(rec)>1: raise UserError(_('Ambiguous synthetic reference: %s')%model)
        if rec:
            if 'active' in rec._fields and not rec.active: raise UserError(_('Archived synthetic reference: %s')%model)
            return self._ev(rec,ev,'reused')
        values=dict(vals)
        company_field=M._fields['company_id']
        if not company_field.related and not company_field.compute:
            values['company_id']=self.env.company.id
        elif model == 'fleetone.unit.license':
            # Stored related company_id may be computed only after INSERT.
            # Existing databases can retain a NOT NULL constraint from older releases.
            # Seed the exact owning company through ORM, never an arbitrary company.
            vehicle = self.env['fleet.vehicle'].browse(values.get('vehicle_id')).exists()
            if len(vehicle) != 1 or not vehicle.company_id or vehicle.company_id != self.env.company:
                raise UserError(_('Unit document requires a vehicle in the current company.'))
            if values.get('company_id') not in (None, False, vehicle.company_id.id):
                raise UserError(_('Unit document company does not match the vehicle.'))
            values['company_id'] = vehicle.company_id.id
            # Resolve the Employee from the canonical profile, not vehicle.driver_id (Contact).
            values['driver_id'] = M._guess_driver_from_vehicle(vehicle) or False
        created = M.create(values)
        if model == 'fleetone.unit.license':
            created.flush_recordset(['company_id', 'driver_id'])
            if created.company_id != self.env.company:
                raise UserError(_('Created unit document company does not match the vehicle.'))
            if created.driver_id and (created.driver_id._name != 'hr.employee' or created.driver_id.company_id != self.env.company):
                raise UserError(_('Unit document employee is not in the current company.'))
        return self._ev(created,ev)

    def _driver(self,v):
        d=v.fleetone_driver_id
        if not d or not d.operational_eligible or d.company_id!=v.company_id:
            raise UserError(_('No eligible assigned driver; resolve Driver stage first.'))
        return d

    def _op_driver(self,v,ev):
        d=v.fleetone_driver_id
        if d:
            self._driver(v)
            # Preserve the actual profile. Missing phone can be filled only on our own synthetic contact.
            if not d.partner_id.phone and d.partner_id.ref=='FOAD04-DRIVER':
                d.partner_id.write({'phone':'+62 000 0000 0001'}); self._ev(d.partner_id,ev,'updated')
            return 'Existing assigned driver preserved: '+d.display_name
        if v.driver_id: raise UserError(_('Native driver already assigned but no canonical eligible FleetOne profile; resolve the mapping first.'))
        p=self._one('res.partner',[('ref','=','FOAD04-DRIVER')],{'name':'Budi Santoso','ref':'FOAD04-DRIVER','phone':'+62 000 0000 0001','is_company':False},ev)
        emp=self._one('hr.employee',[('fleetone_employee_no','=','FOAD04-DRV')],{'name':'Budi Santoso','fleetone_employee_no':'FOAD04-DRV','work_contact_id':p.id,'work_phone':p.phone},ev)
        d=self._one('fleetone.driver',[('code','=','FOAD04-DRV')],{'name':'Budi Santoso','code':'FOAD04-DRV','partner_id':p.id,'employee_id':emp.id,'driver_type':'employee','is_driver':True,'is_mechanic':False},ev)
        if d.partner_id!=p or d.employee_id!=emp: raise UserError(_('Driver code collision.'))
        if emp.fleetone_driver_id and emp.fleetone_driver_id!=d: raise UserError(_('Employee link collision.'))
        d.action_sync_profile_links()
        if not emp.fleetone_is_driver: emp.write({'fleetone_is_driver':True})
        if emp.work_contact_id!=p: raise UserError(_('HR Work Contact differs; no changes retained.'))
        if d.state=='draft': d.action_activate()
        if not d.operational_eligible: raise UserError(_('Driver is not eligible.'))
        v.write({'fleetone_driver_id':d.id}); self._ev(v,ev,'updated')
        return d.display_name

    def _dates(self):
        today=fields.Date.context_today(self)
        return today-timedelta(days=1),today+timedelta(days=365)

    def _op_license(self,v,ev):
        d=self._driver(v); start,end=self._dates()
        if not d.employee_id: raise UserError(_('Assigned driver has no linked HR Employee. Link via Driver Master before creating evidence.'))
        kind=v.fleetone_ops_required_license_type_id
        if not kind:
            usable=self._find('fleetone.driver.license',[('driver_id','=',d.id),('state','=','active'),('expiry_date','>=',fields.Date.context_today(self))]).filtered(lambda r: r.license_type_id and r.license_type_id.category in ('driver','mixed'))
            kind=usable.sorted(key=lambda r: (r.expiry_date,r.id),reverse=True)[:1].license_type_id
        if not kind:
            kind=self._one('fleetone.license.type',[('code','=','FOAD04-SIM')],{'name':'SIM B II Umum','code':'FOAD04-SIM','category':'driver','requires_expiry_date':True},ev)
        if not v.fleetone_ops_required_license_type_id:
            v.write({'fleetone_ops_required_license_type_id':kind.id}); self._ev(v,ev,'updated')
        existing=self._find('fleetone.driver.license',[('driver_id','=',d.id),('license_type_id','=',kind.id)])
        if existing: return 'Existing license evidence preserved'
        r=self._one('fleetone.driver.license',[('driver_id','=',d.id),('reference','=','FOAD04-SIM-%s'%d.id)],{'driver_id':d.id,'license_type_id':kind.id,'name':kind.name,'license_class':kind.name,'reference':'FOAD04-SIM-%s'%d.id,'issue_date':start,'effective_date':start,'expiry_date':end},ev)
        r.action_activate_record(); return r.display_name

    def _op_medical(self,v,ev):
        d=self._driver(v); start,end=self._dates()
        if not d.employee_id: raise UserError(_('Assigned driver has no linked HR Employee. Link via Driver Master before creating evidence.'))
        if self._find('fleetone.driver.medical',[('driver_id','=',d.id)]): return 'Existing medical history preserved'
        r=self._one('fleetone.driver.medical',[('driver_id','=',d.id),('reference','=','FOAD04-MED')],{'driver_id':d.id,'title':'Fit for Duty','reference':'FOAD04-MED','medical_kind':'fit_for_duty','issue_date':start,'expiry_date':end},ev)
        r.action_mark_fit(); return r.display_name

    def _op_cert(self,v,ev):
        d=self._driver(v); start,end=self._dates()
        if not d.employee_id: raise UserError(_('Assigned driver has no linked HR Employee. Link via Driver Master before creating evidence.'))
        kinds=v.fleetone_ops_required_certification_type_ids
        if not kinds:
            usable=self._find('fleetone.driver.certification',[('driver_id','=',d.id),('state','=','active'),('expiry_date','>=',fields.Date.context_today(self))])
            kinds=usable.mapped('certification_type_id')
        if not kinds:
            kinds=self._one('fleetone.certification.type',[('code','=','FOAD04-SAFE')],{'name':'Defensive Driving','code':'FOAD04-SAFE','category':'safety','scope':'person','requires_expiry':True},ev)
        if not v.fleetone_ops_required_certification_type_ids:
            v.write({'fleetone_ops_required_certification_type_ids':[(6,0,kinds.ids)]}); self._ev(v,ev,'updated')
        for kind in kinds:
            if self._find('fleetone.driver.certification',[('driver_id','=',d.id),('certification_type_id','=',kind.id)]): continue
            r=self._one('fleetone.driver.certification',[('driver_id','=',d.id),('reference','=','FOAD04-CERT-%s'%kind.id)],{'driver_id':d.id,'certification_type_id':kind.id,'name':kind.name,'reference':'FOAD04-CERT-%s'%kind.id,'certificate_number':'FOAD04-CERT-%s'%kind.id,'issue_date':start,'effective_date':start,'expiry_date':end},ev)
            r.action_mark_passed()
        return 'Selected certification requirements checked'

    def _op_duty(self,v,ev):
        d=self._driver(v); now=fields.Datetime.now(); today=fields.Date.context_today(self)
        from odoo.addons.fleetone_vehicle_360_access.models.snapshot_rules import local_day
        # Use same company local day as UI.
        tz=v.company_id.partner_id.tz or 'UTC'
        day,start,end=local_day(now,tz)
        # helper's first item is local date, remaining items are UTC bounds
        begin=max(start,now-timedelta(hours=4))
        if now<=begin: raise UserError(_('No elapsed time in current local day.'))
        if self._find('fleetone.driver.time',[('driver_id','=',d.id),('date','=',day)]): return 'Existing duty records preserved'
        r=self._one('fleetone.driver.time',[('driver_id','=',d.id),('date','=',day),('description','=','FOAD04 pre-dispatch preparation')],{'driver_id':d.id,'date':day,'description':'FOAD04 pre-dispatch preparation','duration_mode':'range','start_datetime':begin,'end_datetime':now,'hours':(now-begin).total_seconds()/3600,'time_type':'admin'},ev)
        if r.state=='draft': r.action_confirm()
        if r.state=='confirmed': r.action_approve()
        return 'Approved recorded duty interval'

    def _op_pm(self,v,ev):
        if self._find('fleetone.vehicle.pm.schedule',[('vehicle_id','=',v.id),('state','=','active')]): return 'Existing active schedule preserved'
        r=self._one('fleetone.vehicle.pm.schedule',[('vehicle_id','=',v.id),('repair_code','=','FOAD04-SVC')],{'vehicle_id':v.id,'repair_code':'FOAD04-SVC','interval_days':30,'interval_miles':5000,'schedule_start_date':fields.Date.context_today(self),'notes':'Synthetic marketing schedule'},ev)
        return r.display_name

    def _op_doc(self,v,ev):
        start,end=self._dates()
        if self._find('fleetone.unit.license',[('vehicle_id','=',v.id)]): return 'Existing vehicle documents preserved'
        kind=self._one('fleetone.license.type',[('code','=','FOAD04-REG')],{'name':'Vehicle Registration','code':'FOAD04-REG','category':'vehicle','requires_expiry_date':True},ev)
        r=self._one('fleetone.unit.license',[('vehicle_id','=',v.id),('license_number','=','FOAD04-REG')],{'vehicle_id':v.id,'name':'Vehicle Registration','license_number':'FOAD04-REG','license_type_id':kind.id,'issue_date':start,'effective_date':start,'expiry_date':end},ev)
        r.action_activate_record(); return r.display_name

    def _op_insurance(self,v,ev):
        start,end=self._dates()
        if self._find('fleetone.insurance.policy.vehicle',[('vehicle_id','=',v.id)]): return 'Existing insurance coverage preserved'
        p=self._one('res.partner',[('ref','=','FOAD04-INSURER')],{'name':'Nusantara Fleet Assurance','ref':'FOAD04-INSURER','is_company':True},ev)
        c=self._one('fleetone.insurance.coverage',[('code','=','FOAD04-ALL')],{'name':'Comprehensive','code':'FOAD04-ALL','coverage_type':'comprehensive'},ev)
        amount=500000000 if v.company_id.currency_id.name=='IDR' else 40000
        policy=self._one('fleetone.insurance.policy',[('external_policy_number','=','FOAD04-POL')],{'name':'Fleet Protection','external_policy_number':'FOAD04-POL','insurer_id':p.id,'date_start':start,'date_end':end,'insured_value':amount,'vehicle_ids':[(0,0,{'vehicle_id':v.id,'date_start':start,'date_end':end,'insured_value':amount,'is_primary':True})],'coverage_ids':[(0,0,{'coverage_id':c.id,'coverage_limit':amount})]},ev)
        if v not in policy.vehicle_ids.mapped('vehicle_id'): raise UserError(_('Policy reference collision.'))
        if policy.state=='draft': policy.action_activate()
        for rec in policy.vehicle_ids: self._ev(rec,ev,'reused')
        for rec in policy.coverage_ids: self._ev(rec,ev,'reused')
        return policy.display_name

    def _op_fuel(self,v,ev):
        # Do not append synthetic movement to pre-existing real fuel history.
        T=self.env['fleetone.fuel.ticket']; rows=self._find(T._name,[('vehicle_id','=',v.id)])
        if rows: return 'Existing fuel history preserved; review actual efficiency'
        meter=v.fleetone_primary_meter_id
        if not meter or not meter.last_line_id: raise UserError(_('Primary posted meter required.'))
        if meter.reading_offset or meter.uom!='kilometers': raise UserError(_('Only zero-offset km meter supported.'))
        litre=self.env.ref('uom.product_uom_litre')
        kind=self._one('fleetone.fuel.type',[('code','=','FOAD04-DIESEL')],{'name':'Diesel','code':'FOAD04-DIESEL','fuel_class':'diesel','uom_id':litre.id},ev)
        p=self._one('res.partner',[('ref','=','FOAD04-FUEL')],{'name':'Nusantara Fuel Services','ref':'FOAD04-FUEL','is_company':True,'fleetone_is_fuel_vendor':True},ev)
        if not p.fleetone_is_fuel_vendor: raise UserError(_('Synthetic fuel vendor Contact is not qualified.'))
        vendor=self._one('fleetone.vendor',[('code','=','FOAD04-FUEL')],{'partner_id':p.id,'code':'FOAD04-FUEL'},ev)
        now=fields.Datetime.now(); latest=meter.last_line_id
        # First ticket uses latest posted reading time/value if recent; second adds 120 km only after elapsed time.
        if latest.date < now-timedelta(days=29):
            raise UserError(_('Existing odometer history is outside 30-day fuel window. Record a new authorized reading first.'))
        if latest.date > now-timedelta(hours=2):
            if latest.reference not in ('OD-FO-TRK-001','DEMO-OD-FO-TRK-001') or latest.value<120:
                raise UserError(_('Recent non-AD04 reading: cannot safely construct synthetic fuel chronology.'))
            # Build a backdated pair only for a known synthetic opening reading; owner validation remains enabled.
            earlier=latest.date-timedelta(days=1)
            previous=self.env['fleetone.vehicle.meter.line'].search([('meter_id','=',meter.id),('state','=','posted'),('date','<=',latest.date),('id','!=',latest.id)],order='date desc,id desc',limit=1)
            if previous and (previous.date>=earlier or previous.value>latest.value-120):
                raise UserError(_('Prior meter evidence conflicts with simulated fuel chronology.'))
            pair=[(1,earlier,latest.value-120),(2,latest.date,latest.value)]
        else:
            pair=[(1,latest.date,latest.value),(2,now,latest.value+120)]
        for i,date,value in pair:
            r=self._one(T._name,[('external_reference','=','FOAD04-FUEL-%s'%i),('vehicle_id','=',v.id)],{'vehicle_id':v.id,'source_kind':'external_vendor','external_reference':'FOAD04-FUEL-%s'%i,'transaction_date':date,'fuel_type_id':kind.id,'vendor_id':vendor.id,'uom_id':litre.id,'quantity':30,'external_unit_cost':13500 if v.company_id.currency_id.name=='IDR' else 1.2,'meter_id':meter.id,'meter_reading_value':value,'notes':'Synthetic marketing transaction'},ev)
            if r.state=='draft': r.action_validate()
            if r.state=='validated': r.action_post()
            if r.state!='posted': raise UserError(_('Fuel ticket not posted.'))
            if r.meter_reading_id and r.meter_reading_id.state=='draft': r.meter_reading_id.action_post()
            if r.meter_reading_id: self._ev(r.meter_reading_id,ev,'reused')
        return 'Two comparable posted fuel tickets'

    def _op_trip(self,v,ev):
        d=self._driver(v); now=fields.Datetime.now()
        current=self._find('fleetone.trip',[('vehicle_id','=',v.id),('state','in',['planned','en_route'])])
        if current: return 'Existing active trip preserved'
        if self._find('fleetone.trip',[('vehicle_id','=',v.id),('external_reference','=','FOAD04-TRIP')]): raise UserError(_('Previous AD04 trip ended; history preserved.'))
        if not d.license_cert_operationally_compliant: raise UserError(_('Driver license/certification compliance blocks trip.'))
        origin=v.fleetone_location_id; dest=self._ref('fleetone.location','SITE')
        if origin==dest: dest=self._ref('fleetone.location','YARD')
        if not origin or origin==dest: raise UserError(_('Distinct origin and destination required.'))
        r=self._one('fleetone.trip',[('external_reference','=','FOAD04-TRIP')],{'title':'Regional Distribution','external_reference':'FOAD04-TRIP','vehicle_id':v.id,'driver_id':d.id,'origin_location_id':origin.id,'destination_location_id':dest.id,'planned_start':now,'planned_end':now+timedelta(hours=4),'planned_distance':120,'gate_control_enabled':True,'require_pretrip_inspection':False,'require_posttrip_inspection':False,'stop_ids':[(0,0,{'name':dest.name,'location_id':dest.id,'stop_type':'destination'})]},ev)
        if r.vehicle_id!=v or r.driver_id!=d: raise UserError(_('Trip reference collision.'))
        r.action_plan()
        meter=v.fleetone_primary_meter_id
        self.env['fleetone.trip.start.wizard'].create({'trip_id':r.id,'start_datetime':fields.Datetime.now(),'start_odometer':meter.current_effective_value,'start_hour_meter':0,'capture_hours':False,'note':'Synthetic marketing gate checkout'}).action_confirm()
        if not r.checkout_checkpoint_id: raise UserError(_('Gate evidence not created.'))
        self._ev(r.checkout_checkpoint_id,ev)
        for line in r.checkout_checkpoint_id.meter_reading_ids: self._ev(line,ev,'reused')
        for stop in r.stop_ids: self._ev(stop,ev,'reused')
        return r.display_name

    def _op_repair(self,v,ev):
        existing=self._find('fleetone.repair.order',[('vehicle_id','=',v.id),('state','in',['open','in_progress','waiting_parts','waiting_vendor','ready_to_close'])])
        if existing: return 'Existing open repair work preserved'
        if self._find('fleetone.repair.order',[('vehicle_id','=',v.id),('external_reference','=','FOAD04-RO')]):
            return 'Prior repair retained; zero open is a valid current count'
        code=self._one('fleetone.pm.repair.code',[('code','=','FOAD04-RO')],{'code':'FOAD04-RO','name':'Cabin interior inspection','criticality':'routine'},ev)
        location=self._ref('fleetone.location','WS')
        r=self._one('fleetone.repair.order',[('vehicle_id','=',v.id),('external_reference','=','FOAD04-RO')],{'vehicle_id':v.id,'repair_type':'inside','location_id':location.id,'repair_reason':'Cabin trim inspection','external_reference':'FOAD04-RO','unit_down':False,'notes':'Synthetic non-blocking marketing repair order','job_ids':[(0,0,{'repair_code_id':code.id,'repair_type':'inside','repair_location_id':location.id,'description':'Inspect cabin trim and interior fittings.'})]},ev)
        if r.state=='draft': r.action_open()
        if r.state!='open': raise UserError(_('Repair order did not open.'))
        for job in r.job_ids: self._ev(job,ev,'reused')
        return r.display_name
