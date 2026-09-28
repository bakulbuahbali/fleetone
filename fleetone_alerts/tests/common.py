# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase
from odoo.addons.fleetone_alerts.models.common import internal_context


class AlertsCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.user = cls.env.user
        cls.channel = cls.env['fleetone.alert.channel'].sudo().create({
            'name': 'Test In-App', 'code': 'TEST-INAPP', 'channel_type': 'in_app'
        })
        cls.rule = cls.env['fleetone.alert.rule'].sudo().create({
            'name': 'Test Tire Rule', 'code': 'TEST-TIRE', 'source_type': 'tire',
            'default_severity': 'warning', 'company_id': cls.company.id,
            'channel_ids': [(6, 0, cls.channel.ids)],
        })

    def make_event(self, suffix='1', **extra):
        vals = {
            'title': 'Test Alert ' + suffix,
            'company_id': self.company.id,
            'rule_id': self.rule.id,
            'source_model': 'fleetone.tire',
            'source_res_id': 900000 + int(suffix),
            'source_reference': 'TIRE-' + suffix,
            'dedupe_key': f'test:{self.rule.id}:{suffix}',
            'severity': 'warning',
            'message': 'Prepared test alert.',
            'responsible_user_id': self.user.id,
            'owner_user_id': self.user.id,
        }
        vals.update(extra)
        return self.env['fleetone.alert.event'].sudo().with_context(**internal_context()).create(vals)

