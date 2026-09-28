# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.addons.fleetone_alerts.models.common import internal_context
from .common import AlertsCase


class TestAlertSecurityUI(AlertsCase):
    def test_01_viewer_group_exists(self): self.assertTrue(self.env.ref('fleetone_alerts.group_fleetone_alerts_viewer'))
    def test_02_operator_group_exists(self): self.assertTrue(self.env.ref('fleetone_alerts.group_fleetone_alerts_operator'))
    def test_03_auditor_group_exists(self): self.assertTrue(self.env.ref('fleetone_alerts.group_fleetone_alerts_auditor'))
    def test_04_manager_group_exists(self): self.assertTrue(self.env.ref('fleetone_alerts.group_fleetone_alerts_manager'))
    def test_05_admin_group_exists(self): self.assertTrue(self.env.ref('fleetone_alerts.group_fleetone_alerts_admin'))
    def test_06_historical_acl_external_id_exists(self): self.assertTrue(self.env.ref('fleetone_alerts.access_fleetone_alerts_fleetone_alerts'))
    def test_07_alert_center_action_exists(self): self.assertEqual(self.env.ref('fleetone_alerts.action_alert_event').res_model,'fleetone.alert.event')
    def test_08_alert_report_exists(self): self.assertEqual(self.env.ref('fleetone_alerts.action_report_alert_event').model,'fleetone.alert.event')
    def test_09_digest_report_exists(self): self.assertEqual(self.env.ref('fleetone_alerts.action_report_alert_digest').model,'fleetone.alert.digest')
    def test_10_event_statusbar_states(self): self.assertEqual(set(dict(self.env['fleetone.alert.event']._fields['state'].selection)),{'open','acknowledged','resolved','dismissed'})
    def test_11_digest_internal_create(self):
        digest=self.env['fleetone.alert.digest'].sudo().with_context(**internal_context()).create({'name':'TEST-DIGEST','company_id':self.company.id,'generated_by_id':self.user.id,'recipient_user_id':self.user.id,'minimum_severity':'warning'})
        self.assertEqual(digest.delivery_state,'prepared')
    def test_12_digest_unlink_blocked(self):
        digest=self.env['fleetone.alert.digest'].sudo().with_context(**internal_context()).create({'name':'TEST-DIGEST-2','company_id':self.company.id,'generated_by_id':self.user.id,'recipient_user_id':self.user.id,'minimum_severity':'warning'})
        with self.assertRaises(AccessError): digest.unlink()
    def test_13_search_view_ids_exist(self):
        for xmlid in ('view_alert_event_search','view_alert_rule_search','view_alert_channel_search','view_alert_subscription_search','view_alert_delivery_search','view_alert_execution_search','view_alert_digest_search'):
            self.assertTrue(self.env.ref('fleetone_alerts.'+xmlid))
    def test_14_main_form_ids_exist(self):
        for xmlid in ('view_alert_event_form','view_alert_rule_form','view_alert_channel_form','view_alert_subscription_form','view_alert_delivery_form','view_alert_execution_form','view_alert_digest_form'):
            self.assertTrue(self.env.ref('fleetone_alerts.'+xmlid))

