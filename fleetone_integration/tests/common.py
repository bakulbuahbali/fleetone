# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase

from odoo.addons.fleetone_integration.models.common import internal_context


class IntegrationCase(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.Provider = cls.env["fleetone.integration.provider"].sudo()
        cls.Channel = cls.env["fleetone.integration.channel"].sudo()
        cls.Mapping = cls.env["fleetone.integration.mapping"].sudo()
        cls.Event = cls.env["fleetone.integration.event"].sudo()
        cls.Attempt = cls.env["fleetone.integration.attempt"].sudo()
        cls.Device = cls.env["fleetone.integration.telemetry.device"].sudo()
        cls.Message = cls.env["fleetone.integration.telemetry.message"].sudo()
        cls.Profile = cls.env["fleetone.integration.sync.profile"].sudo()
        cls.Run = cls.env["fleetone.integration.sync.run"].sudo()
        cls.provider = cls.Provider.create({
            "name": "Test External Provider",
            "code": "TEST-PROVIDER",
            "company_id": cls.company.id,
            "provider_type": "other",
        })

    def create_draft_channel(self, **extra):
        values = {
            "name": "Test Channel",
            "code": "TEST-CHANNEL",
            "company_id": self.company.id,
            "provider_id": self.provider.id,
            "direction": "inbound",
            "auth_type": "hmac_sha256",
            "inbound_adapter_type": "generic_webhook",
        }
        values.update(extra)
        return self.Channel.create(values)

    def create_event(self, suffix="1", **extra):
        values = {
            "company_id": self.company.id,
            "channel_id": extra.pop("channel_id", self.create_draft_channel(code=f"EVENT-CH-{suffix}").id),
            "direction": "inbound",
            "adapter_type": "generic_webhook",
            "idempotency_key": f"TEST:{suffix}",
            "payload_hash": "a" * 64,
            "payload_json": "{}",
            "state": "received",
        }
        values.update(extra)
        return self.Event.with_context(**internal_context()).create(values)
