# -*- coding: utf-8 -*-
from odoo.exceptions import ValidationError

from .common import IntegrationCase
from odoo.addons.fleetone_integration.services.adapter_registry import OUTBOUND_ADAPTERS
from odoo.addons.fleetone_integration.services.outbound_http import validate_endpoint


class TestOutboundSync(IntegrationCase):
    def test_01_mobile_is_not_an_outbound_owner_dependency(self):
        self.assertNotIn("fleetone.mobile", OUTBOUND_ADAPTERS)

    def test_02_ai_is_not_an_outbound_owner_dependency(self):
        self.assertNotIn("fleetone.ai.predictive", OUTBOUND_ADAPTERS)

    def test_03_vendor_adapter_exists(self):
        self.assertEqual(OUTBOUND_ADAPTERS["vendor"][0], "fleetone.vendor")

    def test_04_fuel_adapter_exists(self):
        self.assertEqual(OUTBOUND_ADAPTERS["fuel_ticket"][0], "fleetone.fuel.ticket")

    def test_05_reporting_adapter_exists(self):
        self.assertEqual(OUTBOUND_ADAPTERS["reporting_run"][0], "fleetone.reporting.run")

    def test_06_dashboard_adapter_exists(self):
        self.assertEqual(OUTBOUND_ADAPTERS["dashboard_workspace"][0], "fleetone.dashboard.workspace")

    def test_07_https_endpoint_validates_exact_host(self):
        parsed = validate_endpoint("https://api.example.com/hooks", "api.example.com")
        self.assertEqual(parsed.hostname, "api.example.com")

    def test_08_https_endpoint_rejects_host_drift(self):
        with self.assertRaises(ValidationError):
            validate_endpoint("https://evil.example.com/hooks", "api.example.com")

    def test_09_http_rejected_by_default(self):
        with self.assertRaises(ValidationError):
            validate_endpoint("http://api.example.com/hooks", "api.example.com")

    def test_10_embedded_credentials_rejected(self):
        with self.assertRaises(ValidationError):
            validate_endpoint("https://user:pass@api.example.com/hooks", "api.example.com")

    def test_11_profile_model_exists(self):
        self.assertIn("fleetone.integration.sync.profile", self.env)

    def test_12_sync_run_is_read_evidence_model(self):
        self.assertIn("state", self.env["fleetone.integration.sync.run"]._fields)
