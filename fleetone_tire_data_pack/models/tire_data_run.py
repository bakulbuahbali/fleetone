"""Explicit, atomic starter data installation through the actual domain APIs."""
import hashlib
import json
import math
from datetime import datetime, time, timedelta
from dateutil.relativedelta import relativedelta
import pytz
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError
from odoo.addons.fleetone_tire.models.common import require_tire_manager, get_vehicle_distance_snapshot
from .catalogue_data import CATEGORIES, BRANDS, SPECS, APPLICATIONS, product_recipe

_RUN_TOKEN = object()
KEY = 'TIRE-STARTER-2026'
FINGERPRINT = hashlib.sha256(repr((CATEGORIES, BRANDS, SPECS)).encode()).hexdigest()
NOTE = 'Data latihan operasional; kombinasi produk dan angka teknis belum diverifikasi terhadap katalog pabrikan. Bukan bukti persetujuan pemakaian.'


class TireDataRun(models.Model):
    _name = 'fleetone.tire.data.run'
    _description = 'FleetOne Tire Data Pack'
    _rec_name = 'name'

    name = fields.Char(default='Paket Ban Operasional', required=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda s: s.env.company)
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    reference_date = fields.Date(required=True, default=fields.Date.context_today)
    heavy_truck_unit_cost = fields.Monetary(required=True, default=lambda s: 5500000 if s.env.company.currency_id.name == 'IDR' else 550,
        string='Harga Acuan Heavy Truck', help='Contoh nominal dalam mata uang company, bukan kurs atau harga pasar.')
    vehicle_id = fields.Many2one('fleet.vehicle', string='Unit Pemasangan (Opsional)',
        domain="[('company_id','=',company_id),('fleetone_unit_id','!=',False)]")
    state = fields.Selection([('draft','Belum Diisi'),('done','Selesai')], default='draft', readonly=True, required=True)
    pack_key = fields.Char(default=KEY, readonly=True, required=True)
    dataset_fingerprint = fields.Char(readonly=True)
    binding_json = fields.Text(readonly=True, copy=False)
    result_summary = fields.Text(readonly=True, copy=False)
    completed_at = fields.Datetime(readonly=True, copy=False)
    asset_count = fields.Integer(readonly=True, copy=False)
    product_count = fields.Integer(readonly=True, copy=False)
    _company_key_unique = models.Constraint('UNIQUE(company_id, pack_key)', 'Satu paket hanya boleh dibuat satu kali per company. Buka record paket yang sudah ada.')

    @api.onchange('company_id')
    def _onchange_company(self):
        self.vehicle_id = False
        self.heavy_truck_unit_cost = 5500000 if self.company_id.currency_id.name == 'IDR' else 550

    @api.model_create_multi
    def create(self, vals_list):
        require_tire_manager(self.env)
        protected = {'state', 'dataset_fingerprint', 'binding_json', 'result_summary', 'completed_at', 'asset_count', 'product_count'}
        for vals in vals_list:
            if vals.get('state', 'draft') != 'draft' or any(vals.get(k) for k in protected-{'state'}) or vals.get('pack_key', KEY) != KEY:
                raise AccessError(_('Status dan hasil paket hanya dapat ditulis oleh tombol pengisian.'))
        return super().create(vals_list)

    def write(self, vals):
        require_tire_manager(self.env)
        if self.env.context.get('_tire_data_run_token') is not _RUN_TOKEN:
            if {'state','pack_key','dataset_fingerprint','binding_json','result_summary','completed_at','asset_count','product_count'}.intersection(vals):
                raise AccessError(_('Hasil paket dikendalikan oleh workflow.'))
            if self.filtered(lambda r: r.state == 'done'):
                raise UserError(_('Paket selesai tidak dapat diubah; data operasional dikelola dari menu Tire.'))
        return super().write(vals)

    def unlink(self):
        require_tire_manager(self.env)
        if self.filtered(lambda r: r.state == 'done'):
            raise UserError(_('Record paket selesai dipertahankan sebagai bukti pengisian.'))
        return super().unlink()

    def _bindings(self):
        return json.loads(self.binding_json or '{}')

    def _event_time(self):
        zone = pytz.timezone(self.env.user.tz or 'UTC')
        return zone.localize(datetime.combine(self.reference_date, time(10))).astimezone(pytz.UTC).replace(tzinfo=None)

    def _preflight(self):
        self.ensure_one()
        require_tire_manager(self.env)
        if self.company_id not in self.env.companies:
            raise AccessError(_('Aktifkan company tujuan sebelum mengisi paket.'))
        if not math.isfinite(self.heavy_truck_unit_cost) or self.heavy_truck_unit_cost <= 0:
            raise UserError(_('Harga acuan harus positif dan finite dalam mata uang company.'))
        if self.reference_date < fields.Date.to_date('2026-10-01'):
            raise UserError(_('Tanggal paket minimal 1 Oktober 2026 untuk contoh batch produksi 3426.'))
        required = {
            'fleetone.tire.category': ['code','name','company_id'],
            'fleetone.tire.type': ['category_id','application'],
            'fleetone.tire.specification': ['type_id','size','construction','tube_type'],
            'fleetone.tire.brand': ['manufacturer_id'],
            'fleetone.tire.pattern': ['brand_id','application'],
            'fleetone.tire.product': ['specification_id','pattern_id','definition_id','retreadable','maximum_retread_count'],
            'fleetone.tire': ['tire_product_id','manufacturer_serial','custody_status','manufacturing_week','warranty_end'],
            'fleetone.tire.location': ['custody_vendor_id','address'],
            'fleetone.tire.move.wizard': ['operation','target_location_id','event_date'],
            'fleetone.tire.flat': ['repair_description','vendor_id','cost'],
            'fleetone.tire.retread': ['tread_depth_after','anticipated_distance_after'],
            'fleetone.tire.inspection': ['tread_depth','recommendation'],
        }
        for model, columns in required.items():
            if model not in self.env or any(col not in self.env[model]._fields for col in columns):
                raise UserError(_('Kontrak model %s belum lengkap. Upgrade fleetone_tire 19.0.3.0.0 lebih dahulu.') % model)
        options = dict(self.env['fleetone.tire.move.wizard']._fields['operation'].selection)
        if 'relocate' not in options:
            raise UserError(_('Operasi Relocate belum terpasang pada server.'))
        if self.vehicle_id:
            if self.vehicle_id.company_id != self.company_id or not self.vehicle_id.active or not self.vehicle_id.fleetone_unit_id:
                raise UserError(_('Pilih Unit FleetOne aktif dari company yang sama.'))
            existing = self.env['fleetone.tire'].with_context(active_test=False).search_count([('vehicle_id','=',self.vehicle_id.id),('state','=','mounted')])
            if existing:
                raise UserError(_('Pilih unit latihan tanpa ban Mounted agar tidak menimpa posisi kendaraan yang sudah dipakai.'))
            meter, value, date, uom = get_vehicle_distance_snapshot(self.env, self.vehicle_id)
            if not meter or not date:
                raise UserError(_('Unit pilihan harus mempunyai odometer aktif dengan bacaan sah yang sudah diposting.'))
        # Fixed identifiers are reserved; existing business records are never adopted or overwritten.
        for model in ['fleetone.tire.category','fleetone.tire.type','fleetone.tire.specification',
                      'fleetone.tire.manufacturer','fleetone.tire.brand','fleetone.tire.pattern',
                      'fleetone.tire.definition','fleetone.tire.product','fleetone.tire.location','fleetone.vendor']:
            if self.env[model].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('code','=like','TP-%')]):
                raise UserError(_('Kode TP- sudah digunakan pada %s. Tidak ada data existing yang diubah; pilih company latihan lain atau periksa konflik kode.') % model)
        ids = ['TR%06d%04d' % (self.company_id.id, n) for n in range(1,289)]
        if any(len(v)>15 for v in ids) or self.env['fleetone.tire'].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('tire_id','in',ids)]):
            raise UserError(_('Tire ID paket berbenturan atau melebihi 15 karakter. Tidak ada sequence produksi yang diubah.'))
        serials = ['NS-%s-%05d' % (self.company_id.id, n) for n in range(1,289)]
        if self.env['fleetone.tire'].with_context(active_test=False).search_count([('company_id','=',self.company_id.id),('manufacturer_serial','in',serials)]):
            raise UserError(_('Manufacturer Serial paket sudah dipakai. Periksa data existing sebelum pengisian.'))

    def action_generate(self):
        self.ensure_one()
        require_tire_manager(self.env)
        if self.company_id not in self.env.companies:
            raise AccessError(_('Company tujuan tidak aktif dalam akses saat ini.'))
        self.env.cr.execute('SELECT id FROM fleetone_tire_data_run WHERE id = %s FOR UPDATE', [self.id])
        self.invalidate_recordset()
        if self.state == 'done':
            if self.dataset_fingerprint != FINGERPRINT:
                raise UserError(_('Versi dataset berbeda; record selesai tidak boleh dijalankan ulang dengan resep baru.'))
            for model, ids in self._bindings().items():
                if len(self.env[model].with_context(active_test=False).browse(ids).exists()) != len(ids):
                    raise UserError(_('Sebagian data paket telah dihapus pada %s. Tidak dilakukan regenerasi parsial.') % model)
            return self.action_assets()
        self._preflight()
        # All domain writes and their audit events live in one database transaction.
        with self.env.cr.savepoint():
            env = self.with_company(self.company_id).with_context(allowed_company_ids=[self.company_id.id],
                tracking_disable=True, mail_create_nolog=True, mail_notrack=True).env
            bindings, counts = self._populate(env)
            self.with_context(_tire_data_run_token=_RUN_TOKEN).write({
                'state':'done', 'dataset_fingerprint':FINGERPRINT,
                'binding_json':json.dumps(bindings, sort_keys=True), 'result_summary':json.dumps(counts, indent=2, ensure_ascii=False),
                'asset_count':288, 'product_count':36, 'completed_at':fields.Datetime.now(),
            })
        return self.action_assets()

    def _populate(self, env):
        company = self.company_id
        bindings = {}

        def create(model, values):
            values = dict(values)
            if 'company_id' in env[model]._fields:
                values.setdefault('company_id', company.id)
            unknown = set(values) - set(env[model]._fields)
            if unknown:
                raise UserError(_('Field tidak tersedia pada %s: %s') % (model, ', '.join(sorted(unknown))))
            rec = env[model].create(values)
            bindings.setdefault(model, []).extend(rec.ids)
            return rec

        cats = {code:create('fleetone.tire.category', {'code':'TP-CAT-'+code,'name':name,'note':NOTE}) for code,name in CATEGORIES}
        types = {}
        for cat, app in sorted({(row[0],row[1]) for row in SPECS}):
            types[(cat,app)] = create('fleetone.tire.type', {'code':'TP-TYP-'+cat+'-'+app.upper(),
                'name':dict(CATEGORIES)[cat]+' — '+APPLICATIONS[app], 'category_id':cats[cat].id, 'application':app, 'note':NOTE})
        brands = {}
        for n, name in enumerate(BRANDS,1):
            maker = create('fleetone.tire.manufacturer', {'code':'TP-MFG-%02d'%n, 'name':name, 'note':NOTE})
            brands[name] = create('fleetone.tire.brand', {'code':'TP-BRD-%02d'%n, 'name':name, 'manufacturer_id':maker.id,'note':NOTE})
        vendors = []
        for code,name,street in [('REPAIR','CV Sentra Ban Nusantara','Area layanan Denpasar — Bay 2'),('RETREAD','PT Casing Prima Vulkanisir','Area layanan Denpasar — Bay 4')]:
            partner = create('res.partner', {'name':name,'is_company':True,'street':street,'supplier_rank':1,'comment':NOTE})
            vendors.append(create('fleetone.vendor', {'code':'TP-VND-'+code,'partner_id':partner.id,'is_parts_supplier':True}))
        locations = {}
        for code,name,kind,address,vendor in [
            ('DPS-NEW','Denpasar — Rak Ban Baru','inventory','Gudang Denpasar, Rak A-01',False),
            ('BDG-NEW','Bandung — Rak Ban Baru','inventory','Gudang Bandung, Rak A-01',False),
            ('SBY-NEW','Surabaya — Rak Ban Baru','inventory','Gudang Surabaya, Rak A-01',False),
            ('DPS-SVC','Denpasar — Rak Ban Layak Pakai','inventory','Gudang Denpasar, Rak B-02',False),
            ('SPARE','Denpasar — Rak Spare','spare','Gudang Denpasar, Rak S-01',False),
            ('REPAIR','Sentra Ban Nusantara — Repair','repair','Area layanan Denpasar — Bay 2',vendors[0]),
            ('RETREAD','Casing Prima — Retread','repair','Area layanan Denpasar — Bay 4',vendors[1]),
            ('DISPOSAL','Denpasar — Area Disposal','other','Area karantina casing, D-01',False),
        ]:
            locations[code] = create('fleetone.tire.location', {'code':'TP-LOC-'+code,'name':name,'location_kind':kind,
                'is_mounted':False,'address':address,'custody_vendor_id':vendor.id if vendor else False,'note':NOTE})
        for side in ['left','right']:
            create('fleetone.tire.location', {'code':'TP-A1-'+side[0].upper(),
                'name':'Axle 1 Front '+side.title(),'location_kind':'vehicle','is_mounted':True,
                'axle_number':1,'side':side,'wheel_position':'single','note':'Posisi steer; periksa fitment terhadap kendaraan.'})
        slots = []
        for side,wheel in [('left','inner'),('left','outer'),('right','inner'),('right','outer')]:
            slots.append(create('fleetone.tire.location', {'code':'TP-A2-'+side[0].upper()+'-'+wheel[0].upper(),
                'name':'Axle 2 '+side.title()+' '+wheel.title(),'location_kind':'vehicle','is_mounted':True,
                'axle_number':2,'side':side,'wheel_position':wheel,'note':'Posisi untuk unit latihan yang telah diperiksa konfigurasi axle-nya.'}))
        event_time = self._event_time()
        mount_candidates = []
        final_scrap = False
        for index in range(1,37):
            r = product_recipe(index)
            depth, minimum, life, ratio, retreadable = r['profile']
            price = company.currency_id.round(self.heavy_truck_unit_cost * ratio)
            title = r['brand']+' '+r['pattern']+' '+r['size']
            spec_values = {'code':'TP-SPC-%03d'%index,'name':r['size']+' — '+APPLICATIONS[r['application']],
                'type_id':types[(r['category'],r['application'])].id,'size':r['size'],'width_mm':r['width'],
                'aspect_ratio':r['ratio'],'rim_diameter_inch':r['rim'],'construction':r['construction'],'tube_type':r['tube'],
                'technical_reference':'REF-TIRE-%03d'%index,'note':NOTE}
            if index == 1:
                spec_values.update(load_index='156/150',speed_rating='L',ply_rating='18 PR')
            spec = create('fleetone.tire.specification', spec_values)
            definition = create('fleetone.tire.definition', {'code':'TP-DEF-%03d'%index,'name':r['size']+' '+APPLICATIONS[r['application']],
                'size':r['size'],'application':r['application'],'tread_uom':'mm','new_tread_depth':depth,
                'minimum_tread_depth':minimum,'anticipated_distance':life,'distance_uom':'kilometers','note':NOTE})
            pattern = create('fleetone.tire.pattern', {'code':'TP-PAT-%03d'%index,'name':r['pattern'],
                'brand_id':brands[r['brand']].id,'application':r['application'],'terrain':'Profil operasi latihan','note':NOTE})
            product = create('fleetone.tire.product', {'code':'TP-PRD-%03d'%index,'name':title,'specification_id':spec.id,
                'pattern_id':pattern.id,'definition_id':definition.id,'purchase_uom_id':env.ref('uom.product_uom_unit').id,
                'standard_cost':price,'last_purchase_price':price,'warranty_months':12,
                'warranty_terms':'Contoh ketentuan internal; evaluasi klaim berdasarkan bukti pemasok.',
                'expected_life_km':life,'expected_life_hours':0,'original_tread_depth':depth,'minimum_tread_depth':minimum,
                'retreadable':retreadable,'maximum_retread_count':2 if retreadable else 0,'evidence_reference':'REF-TIRE-%03d'%index,'note':NOTE})
            asset_values = []
            for item in range(1,9):
                n = (index-1)*8+item
                location = locations[['DPS-NEW','BDG-NEW','SBY-NEW','SPARE','DPS-SVC','DPS-SVC','DPS-SVC','DPS-SVC'][item-1]]
                values = {'tire_id':'TR%06d%04d'%(company.id,n),'tire_product_id':product.id,'location_id':location.id,
                    'manufacturer_serial':'NS-%s-%05d'%(company.id,n),'dot_code':'3426','manufacturing_week':34,'manufacturing_year':2026,
                    'purchase_date':self.reference_date-timedelta(days=30),'purchase_cost':price,'purchase_vendor_id':vendors[0].id,
                    'warranty_start':self.reference_date-timedelta(days=30),'warranty_end':self.reference_date-timedelta(days=30)+relativedelta(months=12),
                    'note':NOTE+' Jarak sebelum saldo awal belum diimpor; Actual Distance hanya mengikuti bukti meter setelah pemasangan.'}
                if item >= 5:
                    values['current_tread_depth'] = max(minimum+1, depth*0.75)
                asset_values.append(dict(values, company_id=company.id))
            asset_records = env['fleetone.tire'].create(asset_values)
            bindings.setdefault('fleetone.tire', []).extend(asset_records.ids)
            assets = list(asset_records)
            for item,target in [(5,'REPAIR'),(6,'RETREAD')]:
                w = env['fleetone.tire.move.wizard'].create({'tire_id':assets[item-1].id,'operation':'relocate',
                    'target_location_id':locations[target].id,'event_date':event_time,'note':'SJ-BAN-%03d-%02d'%(index,item)})
                w.action_confirm()
            flat = create('fleetone.tire.flat', {'tire_id':assets[4].id,'vendor_id':vendors[0].id,'event_date':event_time,
                'cause':'impact' if r['construction']=='solid' else 'puncture','repairable':True,'repair_description':'Pemeriksaan dan perbaikan casing saldo awal.',
                'cost':company.currency_id.round(price*0.03),'note':'BA-REPAIR-%03d'%index})
            flat.action_post()
            if retreadable:
                retread = create('fleetone.tire.retread', {'tire_id':assets[5].id,'vendor_id':vendors[1].id,'event_date':self.reference_date,
                    'retread_batch':'RT-%03d'%index,'tread_depth_after':depth-1,'anticipated_distance_after':life*0.6,
                    'cost':company.currency_id.round(price*0.32),'note':'Penerimaan pekerjaan casing saldo awal; jarak sebelum pengisian belum tersedia.'})
                retread.action_post()
            else:
                inspection = create('fleetone.tire.inspection', {'tire_id':assets[5].id,'inspection_date':self.reference_date,
                    'tread_depth':assets[5].current_tread_depth,'condition':'watch','recommendation':'repair',
                    'note':'Pemeriksaan casing di lokasi vendor; produk tidak diizinkan retread dalam paket.'})
                inspection.action_post()
            for asset in assets[6:]:
                inspection = create('fleetone.tire.inspection', {'tire_id':asset.id,'inspection_date':self.reference_date,
                    'tread_depth':asset.current_tread_depth,'condition':'replace' if index==36 and asset==assets[6] else 'good',
                    'recommendation':'replace' if index==36 and asset==assets[6] else 'continue',
                    'note':'Sidewall rusak; casing ditolak pada QC penerimaan.' if index==36 and asset==assets[6] else 'QC penerimaan saldo awal; satuan tapak mm.'})
                inspection.action_post()
            if r['category']=='HT' and r['application']=='drive':
                mount_candidates.extend(assets[6:8])
            if index == 36:
                final_scrap = assets[6]
        # Lifecycle evidence is generated through owner actions, never raw state writes.
        env['fleetone.tire.scrap.wizard'].create({'tire_id':final_scrap.id,'scrap_location_id':locations['DISPOSAL'].id,
            'scrap_date':self.reference_date,'reason':'Casing ditolak pada pemeriksaan fisik saldo awal; BA-SCRAP-001.'}).action_confirm()
        if self.vehicle_id:
            for asset, slot in zip(mount_candidates[:4],slots):
                env['fleetone.tire.move.wizard'].create({'tire_id':asset.id,'operation':'mount','target_vehicle_id':self.vehicle_id.id,
                    'target_location_id':slot.id,'event_date':event_time,'note':'PASANG-BAN-001; konfigurasi axle diverifikasi operator.'}).action_confirm()
            a,b = mount_candidates[:2]
            env['fleetone.tire.move.wizard'].create({'tire_id':a.id,'operation':'rotate','target_vehicle_id':self.vehicle_id.id,
                'target_location_id':b.location_id.id,'swap_tire_id':b.id,'event_date':event_time,'note':'ROTASI-BAN-001; pertukaran dua posisi axle 2.'}).action_confirm()
        # Store ids of domain-generated movement evidence for navigation and rerun integrity.
        tire_ids = bindings['fleetone.tire']
        bindings['fleetone.tire.move'] = env['fleetone.tire.move'].search([('tire_id','in',tire_ids)]).ids
        counts = {model:len(ids) for model,ids in bindings.items()}
        counts['mounted_at_creation'] = 4 if self.vehicle_id else 0
        counts['historical_distance_loaded'] = 0
        return bindings, counts

    def _open_model(self, model):
        self.ensure_one()
        require_tire_manager(self.env)
        return {'type':'ir.actions.act_window','name':self.name,'res_model':model,'view_mode':'list,form',
            'domain':[('id','in',self._bindings().get(model,[]))], 'context':dict(self.env.context,active_test=False)}

    def action_assets(self):
        return self._open_model('fleetone.tire')

    def action_products(self):
        return self._open_model('fleetone.tire.product')
