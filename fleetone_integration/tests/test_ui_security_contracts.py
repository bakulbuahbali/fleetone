# -*- coding: utf-8 -*-
from .common import IntegrationCase


class TestUISecurityContracts(IntegrationCase):
    def test_01_viewer_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.group_fleetone_integration_viewer"))

    def test_02_operator_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.group_fleetone_integration_operator"))

    def test_03_auditor_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.group_fleetone_integration_auditor"))

    def test_04_manager_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.group_fleetone_integration_manager"))

    def test_05_admin_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.group_fleetone_integration_admin"))

    def test_06_historical_acl_external_id_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.access_fleetone_integration_fleetone_integration"))

    def test_07_event_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.action_integration_event"))

    def test_08_channel_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.action_integration_channel"))

    def test_09_device_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.action_integration_device"))

    def test_10_sync_profile_action_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.action_integration_sync_profile"))

    def test_11_event_report_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.action_report_integration_event"))

    def test_12_sync_run_report_exists(self):
        self.assertTrue(self.env.ref("fleetone_integration.action_report_integration_sync_run"))
