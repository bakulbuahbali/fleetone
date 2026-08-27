# -*- coding: utf-8 -*-
import time

from odoo.exceptions import AccessError, ValidationError

from .common import IntegrationCase
from odoo.addons.fleetone_integration.models.common import redact_headers, redact_payload
from odoo.addons.fleetone_integration.services.auth_signature import sign_hmac, verify_api_key, verify_hmac


class TestInboundSecurity(IntegrationCase):
    def test_01_api_key_accepts_exact_secret(self):
        self.assertTrue(verify_api_key("secret", "secret"))

    def test_02_api_key_rejects_wrong_secret(self):
        with self.assertRaises(AccessError):
            verify_api_key("secret", "wrong")

    def test_03_hmac_roundtrip(self):
        timestamp = str(int(time.time()))
        body = b'{"event":1}'
        signature = sign_hmac("secret", timestamp, body)
        self.assertTrue(verify_hmac("secret", signature, timestamp, body, 300))

    def test_04_hmac_rejects_bad_signature(self):
        timestamp = str(int(time.time()))
        with self.assertRaises(AccessError):
            verify_hmac("secret", "bad", timestamp, b"{}", 300)

    def test_05_hmac_rejects_old_timestamp(self):
        timestamp = str(int(time.time()) - 5000)
        signature = sign_hmac("secret", timestamp, b"{}")
        with self.assertRaises(AccessError):
            verify_hmac("secret", signature, timestamp, b"{}", 300)

    def test_06_payload_redacts_password(self):
        self.assertEqual(redact_payload({"password": "x"})["password"], "***REDACTED***")

    def test_07_payload_redaction_is_recursive(self):
        self.assertEqual(redact_payload({"nested": {"access_token": "x"}})["nested"]["access_token"], "***REDACTED***")

    def test_08_header_redacts_custom_api_key(self):
        result = redact_headers({"X-Custom-Key": "secret", "X-Other": "ok"}, "X-Custom-Key")
        self.assertEqual(result["X-Custom-Key"], "***REDACTED***")
        self.assertEqual(result["X-Other"], "ok")

    def test_09_inbound_event_direct_create_forbidden(self):
        channel = self.create_draft_channel()
        with self.assertRaises(AccessError):
            self.env["fleetone.integration.event"].create({
                "company_id": self.company.id, "channel_id": channel.id, "direction": "inbound",
                "adapter_type": "generic_webhook", "idempotency_key": "x", "payload_hash": "a" * 64,
                "payload_json": "{}",
            })

    def test_10_max_payload_setting_has_consumer(self):
        channel = self.create_draft_channel()
        self.assertGreaterEqual(channel._max_payload_bytes(), 64 * 1024)

    def test_11_channel_mapping_adapter_must_match(self):
        mapping = self.Mapping.create({"name": "GPS", "code": "GPS", "company_id": self.company.id, "direction": "inbound", "adapter_type": "telemetry_gps"})
        with self.assertRaises(ValidationError):
            self.create_draft_channel(mapping_id=mapping.id, inbound_adapter_type="generic_webhook")

    def test_12_none_auth_is_not_operational_inbound(self):
        channel = self.create_draft_channel(auth_type="none", run_as_user_id=self.env.user.id)
        with self.assertRaises(ValidationError):
            channel.action_activate()
