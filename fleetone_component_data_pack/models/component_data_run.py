"""Company-scoped, atomic data pack using Component and Meter owner workflows."""
import base64
import hashlib
import json
from datetime import timedelta
from odoo import api,fields,models,_
from odoo.exceptions import AccessError,UserError
from .catalogue import CATEGORIES,RECIPES,BRANDS,LOCATIONS,EDGES,KEY,NOTE

_TOKEN=object()
FINGERPRINT=hashlib.sha256(repr((KEY,CATEGORIES,RECIPES,BRANDS,LOCATIONS,EDGES)).encode()).hexdigest()
CONTRACT={
 'fleetone.component.event':['company_id','name'],
 'fleetone.assembly.code':['name','code','company_id'],
 'fleetone.component.category':['name','code','company_id'],
 'fleetone.component.type':['name','code','category_id','company_id'],
 'fleetone.component.specification':['name','code','type_id','company_id'],
 'fleetone.component.specification.attribute':['specification_id','name','value_type','text_value','number_value','unit'],
 'fleetone.component.brand':['name','code','company_id'],
 'fleetone.component.model':['name','code','category_id','brand_id','company_id'],
 'fleetone.component.template':['name','code','company_id','category_id','assembly_code_id','component_type_id','specification_id','brand_id','model_id','product_id','serial_required','pm_enabled','usage_basis','track_distance','track_hours','track_cycles','warranty_policy_id','warranty_months','warranty_km','warranty_hours','expected_life_km','manufacturer_name','compatible_vehicle_model_ids','datasheet','datasheet_filename'],
 'fleetone.component.registry':['name','serial_no','template_id','company_id','purchase_date','purchase_cost','purchase_vendor_id','purchase_reference','condition','tracking_ready','opening_reference','usage_km','usage_hours','usage_cycles','usage_review','installation_ids','parent_id','current_location_id','state','vehicle_id','event_ids','warranty_status','warranty_policy_id','warranty_months','warranty_limit_km','warranty_limit_hours'],
 'fleetone.component.location':['name','code','company_id','kind','partner_id','address'],
 'fleetone.component.position':['name','code','company_id','type_id'],
 'fleetone.component.warranty':['name','code','company_id','partner_id','warranty_months','warranty_km','warranty_hours','expiry_rule','start_rule'],
 'fleetone.component.operation.wizard':['registry_id','operation','parent_id','location_id','date','reference','position_id','vehicle_id','opening_km','opening_hours','opening_cycles'],
 'fleetone.component.install.wizard':['registry_id','vehicle_id','position_id','install_date','note'],
 'fleetone.component.service':['name','registry_id','kind','provider_id','work_detail','started_at','ended_at','failure_type','root_cause','cost_owner','external_reference','parts_cost','labor_cost','other_cost','policy_id','state','event_id'],
 'fleetone.component.policy':['name','registry_id','interval_km','interval_hours','interval_cycles','interval_days','advance_km','advance_hours','advance_cycles','advance_days','baseline_date','due_state'],
 'fleetone.component.meter':['registry_id','company_id','meter_type','meter_label','reading_date','value','is_reset','source','note'],
 'fleetone.component.attachment':['name','company_id','registry_id','template_id','document_type','document_date','reference','attachment_id'],
 'fleetone.vehicle.meter':['vehicle_id','name','meter_type','uom','is_primary','active','state','company_id'],
 'fleetone.vehicle.meter.line':['meter_id','date','value','source','reference','note','state','validation_state'],
 'fleet.vehicle':['fleetone_unit_id','company_id','license_plate','odometer_unit','model_id'],
 'product.product':['name','default_code','company_id'],
 'res.partner':['name','company_id','is_company','street','comment'],
 'ir.attachment':['name','datas','mimetype','res_model','res_id'],
}


PACK_ACCESS_GROUPS = (
    'fleetone_component_data_pack.group_component_data_manager',
    'fleetone_component.group_fleetone_component_manager',
    'base.group_system',
)
GENERATION_GROUPS = (
    ('fleetone_component.group_fleetone_component_manager', 'Component Manager'),
    ('fleetone_meter.group_fleetone_meter_manager', 'Meter Manager'),
)


def require_manager(env):
    # Match the visible menu and run-model ACLs; browsing is separate from owner mutations.
    if not any(env.user.has_group(group) for group in PACK_ACCESS_GROUPS):
        raise AccessError(_('Peran Component Manager, Component Data Pack Manager, atau administrator diperlukan.'))


def require_generation_roles(env):
    missing = [label for group, label in GENERATION_GROUPS if not env.user.has_group(group)]
    if missing:
        raise UserError(_('Menu dapat dibuka, tetapi pengisian memerlukan: %s. Administrator dapat memberikan role Component Data Pack Manager, atau melengkapi role yang disebutkan, melalui Settings > Users & Companies > Users. Belum ada data yang dibuat.') % ', '.join(missing))


class ComponentDataRun(models.Model):
    _name='fleetone.component.data.run'
    _description='FleetOne Component Data Pack'
    name=fields.Char(default='Paket Komponen Operasional',required=True)
    company_id=fields.Many2one('res.company',required=True,default=lambda s:s.env.company)
    currency_id=fields.Many2one(related='company_id.currency_id')
    access_message=fields.Char(string='Izin Pengisian',compute='_compute_access_message')
    accept_training=fields.Boolean(string='Saya memahami ini data latihan dan menggunakan company/database uji')
    state=fields.Selection([('draft','Belum Diisi'),('done','Selesai')],default='draft',required=True,readonly=True)
    pack_key=fields.Char(default=KEY,required=True,readonly=True)
    reference_date=fields.Date(readonly=True)
    fingerprint=fields.Char(readonly=True,copy=False)
    binding_json=fields.Text(readonly=True,copy=False)
    result_summary=fields.Text(readonly=True,copy=False)
    completed_at=fields.Datetime(readonly=True,copy=False)
    asset_count=fields.Integer(readonly=True,copy=False)
    vehicle_count=fields.Integer(readonly=True,copy=False)
    _unique_company_key=models.Constraint('UNIQUE(company_id,pack_key)','Paket sudah ada pada company ini. Buka record yang sudah tersedia.')

    @api.depends_context('uid')
    def _compute_access_message(self):
        missing = [label for group, label in GENERATION_GROUPS if not self.env.user.has_group(group)]
        message = (_('Lengkapi role: %s. Role Component Data Pack Manager menyertakan keduanya.') % ', '.join(missing)) if missing else _('Role Component dan Meter tersedia. Jalankan Periksa Kesiapan sebelum pengisian.')
        for record in self:
            record.access_message = message

    @api.model_create_multi
    def create(self,vals_list):
        require_manager(self.env)
        controlled={'reference_date','fingerprint','binding_json','result_summary','completed_at','asset_count','vehicle_count'}
        for vals in vals_list:
            if vals.get('state','draft')!='draft' or vals.get('pack_key',KEY)!=KEY or controlled.intersection(vals):
                raise AccessError(_('Status/hasil paket dikendalikan tombol pengisian.'))
        return super().create(vals_list)

    def write(self,vals):
        require_manager(self.env)
        if self.env.context.get('_component_pack_token') is not _TOKEN:
            if {'state','pack_key','reference_date','fingerprint','binding_json','result_summary','completed_at','asset_count','vehicle_count'}.intersection(vals):
                raise AccessError(_('Hasil paket tidak dapat ditulis langsung.'))
            if any(r.state=='done' for r in self):raise UserError(_('Paket selesai dipertahankan; kelola data dari menu Component.'))
        return super().write(vals)

    def unlink(self):
        require_manager(self.env)
        if any(r.state=='done' for r in self):raise UserError(_('Bukti pengisian selesai tidak dapat dihapus.'))
        return super().unlink()

    def _preflight(self):
        self.ensure_one();require_manager(self.env)
        require_generation_roles(self.env)
        event_model = self.env['fleetone.component.event']
        if not callable(getattr(event_model, '_check_event_numbering_setup', None)):
            raise UserError(_('Upgrade fleetone_component 19.0.3.0.2 terlebih dahulu. Koreksi penomoran event belum dimuat; data belum dibuat.'))
        event_model._check_event_numbering_setup(self.company_id.id)
        if self.company_id not in self.env.companies:raise AccessError(_('Aktifkan company tujuan.'))
        if not self.accept_training:raise UserError(_('Centang persetujuan data latihan terlebih dahulu.'))
        if self.company_id.currency_id.name!='IDR':raise UserError(_('Paket memakai nominal Rupiah. Pilih company uji bermata uang IDR; tidak ada konversi kurs otomatis.'))
        for model,names in CONTRACT.items():
            if model not in self.env or set(names)-set(self.env[model]._fields):
                raise UserError(_('Kontrak %s tidak lengkap. Upgrade source Component 19.0.3.0.1 dan Meter terbaru dahulu.')%model)
        # Manifest dependencies enforce installation; no technical-module admin access is required here.
        # Check permissions without elevating the caller or rewriting their groups.
        for model in CONTRACT:
            if model not in ('fleetone.component.registry',):self.env[model].check_access('create')
        self.env['fleetone.component.registry'].check_access('create')
        if not self.env.ref('fleetone_vehicle.fleetone_vehicle_model_unspecified',raise_if_not_found=False):
            raise UserError(_('Model kendaraan netral belum ada. Upgrade fleetone_vehicle dahulu.'))
        for model in ['fleetone.assembly.code','fleetone.component.category','fleetone.component.type','fleetone.component.specification','fleetone.component.brand','fleetone.component.model','fleetone.component.template','fleetone.component.location','fleetone.component.position','fleetone.component.warranty']:
            if self.env[model].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('code','=like','CP-%')]):
                raise UserError(_('Kode CP- sudah digunakan pada %s. Paket tidak mengadopsi atau menimpa record existing.')%model)
        if self.env['fleetone.component.registry'].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('name','=like','CP-%')]):
            raise UserError(_('Nomor komponen CP- sudah digunakan pada company ini.'))
        if self.env['fleet.vehicle'].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('fleetone_unit_id','in',['CP-UNIT-01','CP-UNIT-02'])]):
            raise UserError(_('Unit CP-UNIT-01/02 sudah ada. Data existing tidak diubah.'))
        if self.env['product.product'].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('default_code','=like','CP-%')]):
            raise UserError(_('Reference product CP- sudah digunakan.'))

    def action_check(self):
        self._preflight()
        return {'type':'ir.actions.client','tag':'display_notification','params':{'title':'Pemeriksaan awal lulus','message':'Kontrak field, izin, currency dan kode tersedia. Pengisian penuh tetap memvalidasi seluruh transaksi.','type':'success','sticky':False}}

    def action_generate(self):
        self.ensure_one();require_manager(self.env);self.check_access('write')
        if self.company_id not in self.env.companies:raise AccessError(_('Company tujuan tidak aktif.'))
        self.env.cr.execute('SELECT id FROM fleetone_component_data_run WHERE id=%s FOR UPDATE',[self.id])
        self.invalidate_recordset()
        if self.state=='done':
            if self.fingerprint!=FINGERPRINT:raise UserError(_('Resep paket berubah. Record selesai tidak boleh diisi ulang dengan versi lain.'))
            for model,ids in json.loads(self.binding_json or '{}').items():
                if len(self.env[model].with_context(active_test=False).browse(ids).exists())!=len(ids):
                    raise UserError(_('Sebagian record %s telah dihapus. Tidak dilakukan regenerasi parsial.')%model)
            return self.action_assets()
        self._preflight()
        # One transaction: unexpected failure rolls all generated domain records back.
        # UTC context matches the owner's UTC end-date validation at all local hours.
        with self.env.cr.savepoint():
            env=self.with_company(self.company_id).with_context(allowed_company_ids=[self.company_id.id],tz='UTC',tracking_disable=True,mail_create_nolog=True,mail_notrack=True).env
            bindings,summary=self._populate(env)
            self.with_context(_component_pack_token=_TOKEN).write({'state':'done','reference_date':fields.Date.to_date(fields.Datetime.now()),'fingerprint':FINGERPRINT,'binding_json':json.dumps(bindings,sort_keys=True),'result_summary':json.dumps(summary,ensure_ascii=False,indent=2),'completed_at':fields.Datetime.now(),'asset_count':108,'vehicle_count':2})
        return self.action_assets()

    def _populate(self,env):
        company=self.company_id;today=fields.Date.context_today(env['fleetone.component.registry']);bindings={}
        def keep(record):
            ids=bindings.setdefault(record._name,[])
            ids.extend(i for i in record.ids if i not in ids)
            return record
        def create(model,vals):
            vals=dict(vals)
            if 'company_id' in env[model]._fields and not env[model]._fields['company_id'].related:vals.setdefault('company_id',company.id)
            unknown=set(vals)-set(env[model]._fields)
            if unknown:raise UserError(_('Field tidak tersedia pada %s: %s')%(model,', '.join(sorted(unknown))))
            return keep(env[model].create(vals))
        def operation(record,kind,**vals):
            env['fleetone.component.operation.wizard'].create(dict({'registry_id':record.id,'operation':kind,'date':today,'reference':'CP-%s-%s'%(kind.upper(),record.name)},**vals)).action_confirm()
        def install(record,vehicle,position):
            env['fleetone.component.install.wizard'].create({'registry_id':record.id,'vehicle_id':vehicle.id,'position_id':position.id,'install_date':today,'note':'CP-INSTALL — '+NOTE}).action_confirm()
        def document(record,kind,title,content):
            attachment=create('ir.attachment',{'name':title+'.txt','mimetype':'text/plain','datas':base64.b64encode((NOTE+'\n\n'+content).encode()),'res_model':record._name,'res_id':record.id})
            return create('fleetone.component.attachment',{'name':title,'registry_id':record.id,'template_id':record.template_id.id,'document_type':kind,'document_date':today,'reference':'CP-DOC-'+record.name+'-'+kind,'attachment_id':attachment.id})
        providers=[create('res.partner',{'name':n,'is_company':True,'street':a,'comment':NOTE}) for n,a in [
            ('Nusantara Component Supply','Denpasar — Area Pelatihan'),('Sentra Overhaul Nusantara','Denpasar — Workshop Engine'),('Prima Electrical Service','Denpasar — Workshop Electrical')]]
        cats={code:create('fleetone.component.category',{'name':name,'code':'CP-CAT-'+code}) for code,name in CATEGORIES}
        assemblies={code:create('fleetone.assembly.code',{'name':name,'code':'CP-ASM-'+code}) for code,name in CATEGORIES}
        brands={code:create('fleetone.component.brand',{'name':name,'code':'CP-BRD-'+code}) for code,name in BRANDS}
        warranties={}
        for key,months,km,hours in [('STD',12,100000,0),('HOUR',12,0,2000),('SHORT',6,20000,0)]:
            warranties[key]=create('fleetone.component.warranty',{'name':'Komponen '+key+' — '+str(months)+' Bulan','code':'CP-WAR-'+key,'partner_id':providers[0].id,'warranty_months':months,'warranty_km':km,'warranty_hours':hours,'expiry_rule':'any','start_rule':'install'})
        locations={code:create('fleetone.component.location',{'code':'CP-LOC-'+code,'name':name,'kind':kind,'partner_id':providers[1 if code=='VND' else 2 if code=='VND-E' else 0].id,'address':'Area pelatihan — '+name}) for code,name,kind in LOCATIONS}
        types={};templates={};positions={};assets={}
        for idx,(key,name,category,attrs,price,own) in enumerate(RECIPES):
            type_names={'ENG':'Engine','TUR':'Turbocharger','TRN':'Transmission','DIF':'Differential','ALT':'Alternator','STA':'Starter Motor','BAT':'Battery','ECU':'ECU','HYP':'Hydraulic Pump','FAS':'Fuel Assembly','FUP':'Fuel Pump','INJ':'Injector','CAS':'Cooling Assembly','WAP':'Water Pump','THM':'Thermostat','ACP':'Air Compressor','GPS':'Telematics Device','ACC':'AC Compressor'}
            typ=create('fleetone.component.type',{'name':type_names[key],'code':'CP-TYP-'+key,'category_id':cats[category].id,'note':NOTE});types[key]=typ
            spec=create('fleetone.component.specification',{'name':name+' — Spesifikasi Acuan','code':'CP-SPC-'+key,'type_id':typ.id,'technical_reference':'Lembar latihan CP-'+key,'note':NOTE})
            for seq,(label,value,unit) in enumerate(attrs,1):
                numeric=isinstance(value,(float,int))
                create('fleetone.component.specification.attribute',{'specification_id':spec.id,'sequence':seq*10,'name':label,'value_type':'number' if numeric else 'text','number_value':value if numeric else 0,'text_value':False if numeric else value,'unit':unit,'reference':'CP-TECH-'+key})
            brand=brands['HDA' if own else 'PRM' if category=='ELECTRICAL' else 'NUS']
            model=create('fleetone.component.model',{'name':name+' Series 01','code':'CP-MDL-'+key,'category_id':cats[category].id,'brand_id':brand.id})
            native=create('product.product',{'name':name,'default_code':'CP-PRD-'+key,'company_id':company.id})
            template=create('fleetone.component.template',{'name':name,'code':'CP-PRO-'+key,'category_id':cats[category].id,'assembly_code_id':assemblies[category].id,'component_type_id':typ.id,'specification_id':spec.id,'brand_id':brand.id,'model_id':model.id,'product_id':native.id,'serial_required':True,'pm_enabled':False,'usage_basis':'component' if own else 'vehicle','track_distance':not own,'track_hours':own,'track_cycles':own,'warranty_policy_id':warranties['HOUR' if own else 'STD'].id,'warranty_months':12,'warranty_km':0 if own else 100000,'warranty_hours':2000 if own else 0,'expected_life_km':0 if own else 500000,'manufacturer_name':brand.name,'datasheet':base64.b64encode((NOTE+'\n'+json.dumps(attrs,ensure_ascii=False)).encode()),'datasheet_filename':'CP-'+key+'-specification.txt'})
            templates[key]=template
            positions[key]=create('fleetone.component.position',{'name':name+' Position','code':'CP-POS-'+key,'type_id':typ.id})
            group=[]
            base={'ENG':192,'TUR':410,'ALT':921,'STA':273,'FAS':17,'FUP':318,'INJ':821,'HYP':275}.get(key,100+idx*10)
            for n in range(6):
                number=base+n;name_id='CP-%s-%05d'%(key,number)
                record=create('fleetone.component.registry',{'name':name_id,'serial_no':'CPS-%s-%s-%05d'%(company.id,key,number),'template_id':template.id,'purchase_date':today,'purchase_cost':price,'purchase_vendor_id':providers[0].id,'purchase_reference':'CP-INV-'+key+'-%02d'%(n+1),'condition':'new','warranty_policy_id':warranties['HOUR' if own else 'STD'].id,'warranty_months':12,'warranty_limit_km':0 if own else 100000,'warranty_limit_hours':2000 if own else 0})
                if not (key=='ECU' and n==5):
                    record.action_set_in_stock();operation(record,'place',location_id=locations['WH-A' if n<3 else 'WH-B'].id)
                group.append(record)
            assets[key]=group
            document(group[0],'manual','Spesifikasi '+key,json.dumps(attrs,ensure_ascii=False))
            document(group[0],'invoice','Bukti Pengadaan '+key,'Nilai latihan: Rp%s; bukan invoice dagang.'%price)
        # Only brand-new pack vehicles are ever read/written by this dataset.
        vehicles=[];meters=[]
        for n,plate in [(1,'B 9123 XYZ'),(2,'B 9555 XYZ')]:
            vehicle=keep(env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id':'CP-UNIT-%02d'%n,'license_plate':plate+' / CP','company_id':company.id,'odometer_unit':'kilometers'}))
            vehicles.append(vehicle)
            candidates=env['fleetone.vehicle.meter'].search([('vehicle_id','=',vehicle.id),('meter_type','=','odometer'),('state','=','active'),('active','=',True)],order='is_primary desc,id')
            meter=candidates[:1]
            if not meter:meter=create('fleetone.vehicle.meter',{'vehicle_id':vehicle.id,'name':'Odometer CP-UNIT-%02d'%n,'meter_type':'odometer','uom':'kilometers','is_primary':not bool(env['fleetone.vehicle.meter'].search_count([('vehicle_id','=',vehicle.id),('active','=',True),('state','=','active'),('is_primary','=',True)]))})
            keep(meter);meters.append(meter)
        def post(meter,target):
            last=env['fleetone.vehicle.meter.line'].search([('meter_id','=',meter.id),('state','=','posted')],order='date desc,id desc',limit=1)
            value=last.value if last else 0
            probe=env['fleetone.vehicle.meter.line'].new({'meter_id':meter.id,'value':target,'date':fields.Datetime.now()})
            rule=probe._resolve_validation_policy();maximum=rule['max_jump']
            step=min(1500.0,maximum) if maximum else 1500.0
            if step<100:raise UserError(_('Aturan lonjakan meter <100 pada unit paket. Jalur latihan besar dihentikan tanpa mengubah aturan existing.'))
            values=[]
            if not last:values.append(value if target!=0 else 0)
            while value<target:
                value=min(target,value+step);values.append(value)
            for value in values:
                line=create('fleetone.vehicle.meter.line',{'meter_id':meter.id,'date':fields.Datetime.now(),'value':value,'source':'manual','reference':'CP-READ-'+str(meter.vehicle_id.fleetone_unit_id),'note':NOTE+' Simulasi urutan perjalanan dipadatkan pada tanggal pelatihan.'})
                line.action_post()
            env.invalidate_all()
        post(meters[0],12);post(meters[1],72150)
        # A ten-instance physical assembly, including two subassemblies.
        for child,parent in EDGES:operation(assets[child][0],'attach',parent_id=assets[parent][0].id,position_id=positions[child].id)
        engine=assets['ENG'][0]
        install(engine,vehicles[0],positions['ENG'])
        post(meters[0],185320)
        operation(assets['TUR'][0],'detach',location_id=locations['WS'].id)
        operation(assets['TUR'][1],'attach',parent_id=engine.id,position_id=positions['TUR'].id)
        def service(record,kind,title,parts=0,labor=0,other=0,done=True,external=False,policy=False):
            now=fields.Datetime.now()
            vals={'name':title,'registry_id':record.id,'kind':kind,'provider_id':providers[1].id,'work_detail':NOTE+' Pemeriksaan, tindakan dan pengujian hasil sesuai lembar latihan.','started_at':now-timedelta(minutes=90 if kind=='failure' else 60),'cost_owner':'external' if external else 'local','external_reference':'CP-WO-EXT-001' if external else False,'parts_cost':parts,'labor_cost':labor,'other_cost':other,'policy_id':policy.id if policy else False}
            if kind=='failure':vals.update({'failure_type':'Bearing wear','root_cause':'Temuan latihan: pelumasan tidak mencukupi; bukan hasil pemeriksaan barang nyata.'})
            work=create('fleetone.component.service',vals);work.action_start()
            if done:work.write({'ended_at':fields.Datetime.now()});work.action_complete()
            return work
        service(assets['TUR'][0],'failure','Pemeriksaan Bearing Turbo')
        service(assets['TUR'][0],'repair','Penggantian Bearing Turbo',1800000,500000,100000)
        assets['TUR'][0].write({'condition':'serviceable'})
        engine._action_remove_component(remove_date=today,reason='CP-OVERHAUL',note=NOTE)
        operation(engine,'place',location_id=locations['VND'].id)
        service(engine,'overhaul','Overhaul Engine CP-ENG-00192',3000000,800000,200000)
        engine.write({'condition':'serviceable'});engine.action_set_in_stock()
        operation(engine,'place',location_id=locations['WH-A'].id)
        install(engine,vehicles[1],positions['ENG'])
        policies=[]
        for label,interval,advance,baseline in [('Normal',20000,2000,True),('Upcoming',12000,2000,True),('Due',10000,0,True),('Overdue',5000,500,True),('Review',15000,1000,False)]:
            policy=create('fleetone.component.policy',{'name':'Engine Inspection — '+label,'registry_id':engine.id,'interval_km':interval,'interval_days':180,'advance_km':advance,'advance_days':14})
            if baseline:policy.action_set_baseline()
            policies.append(policy)
        service(engine,'inspect','Pemeriksaan setelah Overhaul',policy=policies[0])
        post(meters[1],82150)
        # Extra available, workshop, vendor, draft and scrapped physical instances.
        operation(assets['ALT'][2],'place',location_id=locations['VND-E'].id);assets['ALT'][2].write({'condition':'repair'})
        service(assets['ALT'][2],'repair','Perbaikan Alternator di Vendor',done=False)
        operation(assets['TRN'][1],'place',location_id=locations['WS'].id);assets['TRN'][1].write({'condition':'overhaul'})
        service(assets['TRN'][1],'overhaul','Overhaul Transmission',done=False)
        service(assets['ECU'][1],'inspect','Inspeksi ECU — Biaya pada WO Eksternal',external=True)
        operation(assets['BAT'][5],'place',location_id=locations['SCR'].id);assets['BAT'][5].action_mark_scrapped()
        # Install/remove/reinstall a root accessory through the existing Replace workflow.
        install(assets['GPS'][0],vehicles[1],positions['GPS'])
        assets['GPS'][0]._action_replace_component(assets['GPS'][1],event_date=today,reason='CP-REPLACE-GPS',note=NOTE)
        operation(assets['GPS'][0],'place',location_id=locations['WH-B'].id)
        install(assets['TRN'][0],vehicles[0],positions['TRN'])
        operation(assets['TRN'][0],'transfer',vehicle_id=vehicles[1].id)
        # Opening is adopted through the owner's Manager wizard, never a direct field write.
        operation(assets['ENG'][4],'adopt',opening_km=50000)
        # Own-hour and cycle counter series; reset keeps total exposure.
        for record in assets['HYP']:
            reading_time=fields.Datetime.now()-timedelta(seconds=10)
            for reading_index,(kind,value,reset) in enumerate( [('hours',0,False),('hours',1250,False),('hours',1300,False),('hours',20,True),('cycles',0,False),('cycles',300,False),('other',78,False)]):
                create('fleetone.component.meter',{'registry_id':record.id,'meter_type':kind,'meter_label':'Oil Temperature degC' if kind=='other' else False,'reading_date':reading_time+timedelta(seconds=reading_index),'value':value,'is_reset':reset,'source':'manual','note':NOTE})
        hp=create('fleetone.component.policy',{'name':'Hydraulic Pump — 500 Hours / 1000 Cycles','registry_id':assets['HYP'][0].id,'interval_hours':500,'interval_cycles':1000,'interval_days':180,'advance_hours':50,'advance_cycles':100})
        hp.action_set_baseline()
        document(engine,'warranty','Garansi Engine CP-ENG-00192','Contoh sertifikat internal latihan; 12 bulan /100000 km. Bukan jaminan vendor nyata.')
        document(engine,'service','Laporan Overhaul CP-ENG-00192','Parts Rp3000000 +labor Rp800000 +other Rp200000 =Rp4000000.')
        document(assets['BAT'][5],'inspection','Persetujuan Scrap Battery','Contoh persetujuan latihan dan pemeriksaan serial.')
        registries=env['fleetone.component.registry'].browse([r.id for rows in assets.values() for r in rows])
        env.invalidate_all()
        registries.action_refresh_component_snapshot()
        for relation in ['event_ids','installation_ids','movement_ids','assembly_link_ids']:
            keep(registries.mapped(relation))
        self._verify_outcome(engine,assets,vehicles,policies)
        return bindings,{'catatan':NOTE,'tanggal_transaksi':'Tanggal UTC saat dijalankan; histori simulasi dipadatkan, bukan perjalanan nyata.','counts':{m:len(ids) for m,ids in sorted(bindings.items())},'engine':{'name':engine.name,'vehicle':engine.vehicle_id.fleetone_unit_id,'lifetime_km':engine.usage_km,'expected_km':195308},'policy_states':{p.name:p.due_state for p in policies},'pump_hours':assets['HYP'][0].usage_hours,'pump_cycles':assets['HYP'][0].usage_cycles,'asset_states':{state:len(registries.filtered(lambda r:r.state==state)) for state in ['draft','in_stock','installed','removed','scrapped']},'scope':'Hanya record baru milik paket. Tidak ada reset, pengubahan sequence, atau perubahan aturan meter global.'}

    def _verify_outcome(self,engine,assets,vehicles,policies):
        if engine.vehicle_id!=vehicles[1] or abs(engine.usage_km-195308)>0.01 or engine.usage_review:
            raise UserError(_('Hasil lifetime engine tidak sesuai kontrak 195308 km. Seluruh pengisian dibatalkan.'))
        expected=['normal','upcoming','due','overdue','review']
        if [p.due_state for p in policies]!=expected:raise UserError(_('Hasil status policy tidak sesuai resep. Seluruh pengisian dibatalkan.'))
        if abs(assets['HYP'][0].usage_hours-1320)>0.01:raise UserError(_('Reset counter jam tidak menghasilkan 1320 jam.'))
        if assets['TUR'][0].parent_id or assets['TUR'][1].parent_id!=engine:raise UserError(_('Hasil penggantian anak tidak konsisten.'))
        if assets['BAT'][5].state!='scrapped':raise UserError(_('Contoh scrap tidak selesai.'))

    def _open(self,model,title):
        self.ensure_one();require_manager(self.env)
        if self.company_id not in self.env.companies:raise AccessError(_('Company tidak aktif.'))
        ids=json.loads(self.binding_json or '{}').get(model,[])
        return {'type':'ir.actions.act_window','name':title,'res_model':model,'view_mode':'list,form','domain':[('id','in',ids)]}
    def action_assets(self):return self._open('fleetone.component.registry','Komponen Paket')
    def action_services(self):return self._open('fleetone.component.service','Service Paket')
    def action_policies(self):return self._open('fleetone.component.policy','Policy Paket')
    def action_vehicles(self):return self._open('fleet.vehicle','Kendaraan Paket')
    def action_documents(self):return self._open('fleetone.component.attachment','Dokumen Paket')
    def action_installations(self):return self._open('fleetone.component.installation','Riwayat Pemasangan Paket')


