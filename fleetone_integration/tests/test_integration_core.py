# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError

from .common import IntegrationCase
from odoo.addons.fleetone_integration.services.adapter_registry import INBOUND_TARGETS, OUTBOUND_ADAPTERS


class TestIntegrationCore(IntegrationCase):
    def test_01_persistent_models_exist(self):
        for model in (
            "fleetone.integration.provider", "fleetone.integration.channel",
            "fleetone.integration.mapping", "fleetone.integration.mapping.line",
            "fleetone.integration.event", "fleetone.integration.attempt",
            "fleetone.integration.telemetry.device", "fleetone.integration.telemetry.message",
            "fleetone.integration.sync.profile", "fleetone.integration.sync.run",
        ):
            self.assertIn(model, self.env)

    def test_02_transient_models_exist(self):
        for model in (
            "fleetone.integration.test.connection.wizard",
            "fleetone.integration.manual.payload.wizard",
            "fleetone.integration.retry.events.wizard",
            "fleetone.integration.push.source.wizard",
        ):
            self.assertIn(model, self.env)

    def test_03_outbound_registry_is_fixed(self):
        self.assertGreaterEqual(len(OUTBOUND_ADAPTERS), 40)

    def test_04_inbound_registry_is_fixed(self):
        self.assertEqual(set(INBOUND_TARGETS), {"generic_webhook", "telemetry_gps", "meter_reading", "fuel_ticket", "purchase_ack", "receipt_ack"})

    def test_05_provider_code_normalized(self):
        provider = self.Provider.create({"name": "Lower", "code": "lower", "company_id": self.company.id, "provider_type": "other"})
        self.assertEqual(provider.code, "LOWER")

    def test_06_channel_code_normalized(self):
        channel = self.create_draft_channel(code="lower-channel")
        self.assertEqual(channel.code, "LOWER-CHANNEL")

    def test_07_draft_channel_may_be_incomplete(self):
        channel = self.create_draft_channel()
        self.assertEqual(channel.state, "draft")
        self.assertFalse(channel.credential_secret)

    def test_08_active_inbound_requires_secret(self):
        channel = self.create_draft_channel(run_as_user_id=self.env.user.id)
        with self.assertRaises(ValidationError):
            channel.action_activate()

    def test_09_outbound_requires_allowed_host(self):
        channel = self.create_draft_channel(
            direction="outbound", auth_type="none", endpoint_url="https://example.test/api",
            run_as_user_id=self.env.user.id,
        )
        with self.assertRaises(ValidationError):
            channel.action_activate()

    def test_10_retired_channel_is_locked(self):
        channel = self.create_draft_channel()
        channel.with_context(_fleetone_integration_internal_token=None)  # no semantic effect; clarity only
        channel.sudo().with_context(**__import__("odoo.addons.fleetone_integration.models.common", fromlist=["internal_context"]).internal_context()).write({"state": "retired"})
        with self.assertRaises(AccessError):
            channel.write({"name": "Changed"})

    def test_11_mapping_requires_fixed_direction(self):
        mapping = self.Mapping.create({"name": "M", "code": "M1", "company_id": self.company.id, "direction": "inbound", "adapter_type": "generic_webhook"})
        self.assertEqual(mapping.direction, "inbound")

    def test_12_mapping_has_line_model(self):
        self.assertEqual(self.env["fleetone.integration.mapping.line"]._fields["mapping_id"].comodel_name, "fleetone.integration.mapping")
