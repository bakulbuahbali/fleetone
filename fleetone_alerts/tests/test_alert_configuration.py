# -*- coding: utf-8 -*-
from odoo.exceptions import UserError, ValidationError
from .common import AlertsCase


class TestAlertConfiguration(AlertsCase):
    def test_01_channel_code_normalized(self):
        channel = self.env['fleetone.alert.channel'].sudo().create({'name':'Normalized','code':'  lower-code ','channel_type':'in_app'})
        self.assertEqual(channel.code, 'LOWER-CODE')

    def test_02_rule_code_normalized(self):
        rule = self.env['fleetone.alert.rule'].sudo().create({'name':'Normalized','code':'  mixed ','source_type':'tire'})
        self.assertEqual(rule.code, 'MIXED')

    def test_03_channel_activity_requires_type(self):
        with self.assertRaises(ValidationError):
            self.env['fleetone.alert.channel'].sudo().create({'name':'Bad Activity','code':'BAD-ACT','channel_type':'activity'})

    def test_04_email_channel_requires_template(self):
        with self.assertRaises(ValidationError):
            self.env['fleetone.alert.channel'].sudo().create({'name':'Bad Email','code':'BAD-MAIL','channel_type':'email'})

    def test_05_rule_parameters_nonnegative(self):
        with self.assertRaises(ValidationError):
            self.env['fleetone.alert.rule'].sudo().create({'name':'Bad','code':'BAD-PARAM','source_type':'tire','lead_days':-1})

    def test_06_rule_channel_relation(self):
        self.assertIn(self.channel, self.rule.channel_ids)

    def test_07_subscription_create(self):
        sub = self.env['fleetone.alert.subscription'].sudo().create({'name':'Mine','company_id':self.company.id,'user_id':self.user.id,'rule_id':self.rule.id,'channel_ids':[(6,0,self.channel.ids)]})
        self.assertEqual(sub.user_id, self.user)

    def test_08_subscription_duplicate_blocked(self):
        vals={'name':'One','company_id':self.company.id,'user_id':self.user.id,'rule_id':self.rule.id}
        self.env['fleetone.alert.subscription'].sudo().create(vals)
        vals['name']='Two'
        with self.assertRaises(ValidationError):
            self.env['fleetone.alert.subscription'].sudo().create(vals)

    def test_09_subscription_user_action(self):
        sub=self.env['fleetone.alert.subscription'].sudo().create({'name':'Action','company_id':self.company.id,'user_id':self.user.id,'rule_id':self.rule.id})
        self.assertEqual(sub.action_open_user()['res_model'],'res.users')

    def test_10_rule_with_history_cannot_delete(self):
        self.make_event('10')
        with self.assertRaises(UserError):
            self.rule.unlink()

    def test_11_channel_referenced_cannot_delete(self):
        with self.assertRaises(UserError):
            self.channel.unlink()

    def test_12_default_cooldown_field_present(self):
        self.assertIn('cooldown_hours', self.env['fleetone.alert.rule']._fields)

    def test_13_all_source_types_exposed(self):
        selection=dict(self.env['fleetone.alert.rule']._fields['source_type'].selection)
        self.assertGreaterEqual(len(selection), 22)

    def test_14_config_settings_fields_present(self):
        Settings=self.env['res.config.settings']
        for name in ('fleetone_alerts_auto_evaluate','fleetone_alerts_batch_size','fleetone_alerts_default_cooldown_hours','fleetone_alerts_auto_daily_digest'):
            self.assertIn(name, Settings._fields)

    def test_15_compliance_certificate_source_type_present(self):
        selection = dict(self.env["fleetone.alert.rule"]._fields["source_type"].selection)
        self.assertEqual(
            selection["compliance_certification"],
            "Compliance Certificate Expiry",
        )


