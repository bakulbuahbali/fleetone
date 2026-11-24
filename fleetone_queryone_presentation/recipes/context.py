"""Explicit fixture ownership and real business actions, without business-data sudo."""
import hashlib
from datetime import datetime, time, timedelta
from odoo import fields
from odoo.exceptions import UserError

# A non-addon namespace keeps immutable business evidence out of uninstall cleanup.
MODULE = '__fleetone_present__'


class RecipeContext:
    def __init__(self, env, batch, max_rows):
        self.env = env
        self.batch = batch
        self.max_rows = max_rows
        self.today = fields.Date.context_today(env['res.company'].with_context(tz='Asia/Makassar'))
        self.now = fields.Datetime.now()
        self.provenance = []
        self.conditions = {}
        self.rows = []

    def code(self, key):
        raw = '%s:%s:%s' % (self.env.company.id, self.batch, key)
        return 'P' + hashlib.sha256(raw.encode()).hexdigest()[:10].upper()

    def xml_name(self, key):
        return 'c%s_%s_%s' % (self.env.company.id, self.batch.lower(), key)

    def existing(self, key, model):
        record = self.env.ref(MODULE + '.' + self.xml_name(key), raise_if_not_found=False)
        if record:
            if record._name != model or not record.exists():
                raise UserError('Identitas paket tidak cocok: %s. Periksa XML ID.' % key)
            record.check_access('read')
            if 'company_id' in record._fields and record.company_id and record.company_id != self.env.company:
                raise UserError('Company data presentasi tidak cocok: ' + key)
        return record

    def get(self, key, model, values, after=None, adopt=None):
        record = self.existing(key, model)
        ownership = 'reused'
        if not record:
            if len(self.provenance) >= self.max_rows:
                raise UserError('Batas record QueryOne tercapai. Naikkan Row Limit secara eksplisit.')
            if adopt:
                if adopt._name != model:
                    raise UserError('Model hasil provision pemilik data tidak cocok.')
                adopt.check_access('read')
                record = adopt
                ownership = 'reused'
            else:
                record = self.env[model].create(values)
                ownership = 'created'
            # The operator must already be an administrator. This stores ownership,
            # never grants access or rewrites another record's external identity.
            self.env['ir.model.data'].create({
                'module': MODULE, 'name': self.xml_name(key),
                'model': model, 'res_id': record.id, 'noupdate': True,
            })
            if after:
                after(record)
        self.provenance.append({
            'model_name': model, 'res_id': record.id,
            'external_key': self.xml_name(key), 'ownership_type': ownership,
        })
        return record

    def due(self, days=3):
        return self.today + timedelta(days=days)

    def ago(self, days=3):
        return self.now - timedelta(days=days)

    def company(self, values):
        return dict(values, company_id=self.env.company.id)

    def condition(self, number, record, **settings):
        code = 'FO-RMD-%03d' % number
        if code in self.conditions:
            self.conditions[code][0] |= record
        else:
            self.conditions[code] = [record, settings]

    def evidence(self, record, text='Contoh bukti sintetis untuk pelatihan, bukan dokumen resmi.'):
        import base64
        return self.get('evidence_' + record._name.replace('.', '_') + '_' + str(record.id),
            'ir.attachment', {'name': 'Bukti pelatihan.txt', 'res_model': record._name,
                'res_id': record.id, 'type': 'binary', 'datas': base64.b64encode(text.encode()),
                'mimetype': 'text/plain'})
