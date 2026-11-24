
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.fleetone_mobile.models.common import (
    digest_secret,
    issue_signed_token,
    json_dumps,
    json_loads,
    verify_signed_token,
)
from odoo.addons.fleetone_mobile.models.mobile_sync import OPERATION_SELECTION


@tagged("post_install", "-at_install")
class TestFleetOneMobileContracts(TransactionCase):

    def test_01_owned_models_are_registered(self):
        for model_name in (
            "fleetone.mobile.device", "fleetone.mobile.session", "fleetone.mobile.sync",
            "fleetone.mobile.push", "fleetone.mobile.media", "fleetone.mobile.gps",
        ):
            self.assertIn(model_name, self.env.registry.models)

    def test_02_transient_models_are_registered(self):
        self.assertIn("fleetone.mobile.device.pairing.wizard", self.env.registry.models)
        self.assertIn("fleetone.mobile.push.test.wizard", self.env.registry.models)

    def test_03_operation_whitelist_is_exact(self):
        self.assertEqual(len(OPERATION_SELECTION), 13)
        self.assertEqual(len({key for key, _label in OPERATION_SELECTION}), 13)

    def test_04_trip_inspection_operation_exists(self):
        self.assertIn("trip_inspection_post", dict(OPERATION_SELECTION))

    def test_05_meter_operation_exists(self):
        self.assertIn("meter_reading", dict(OPERATION_SELECTION))

    def test_06_fuel_draft_operation_exists(self):
        self.assertIn("fuel_draft", dict(OPERATION_SELECTION))

    def test_07_alert_operations_exist(self):
        operations = dict(OPERATION_SELECTION)
        self.assertIn("alert_acknowledge", operations)
        self.assertIn("alert_resolve", operations)

    def test_08_no_raw_token_fields_on_session(self):
        fields_map = self.env["fleetone.mobile.session"]._fields
        self.assertNotIn("access_token", fields_map)
        self.assertNotIn("refresh_token", fields_map)
        self.assertIn("access_token_hash", fields_map)
        self.assertIn("refresh_token_hash", fields_map)

    def test_09_no_persistent_pairing_code_field(self):
        self.assertNotIn("pairing_code", self.env["fleetone.mobile.device"]._fields)
        self.assertIn("pairing_code_hash", self.env["fleetone.mobile.device"]._fields)
        self.assertIn("pairing_code", self.env["fleetone.mobile.device.pairing.wizard"]._fields)

    def test_10_digest_secret_is_deterministic(self):
        self.assertEqual(digest_secret("abc"), digest_secret("abc"))
        self.assertNotEqual(digest_secret("abc"), digest_secret("abd"))

    def test_11_json_roundtrip(self):
        payload = {"b": 2, "a": "x"}
        self.assertEqual(json_loads(json_dumps(payload)), payload)

    def test_12_json_rejects_non_object(self):
        with self.assertRaises(ValidationError):
            json_loads("[]")

    def test_13_signed_token_verifies(self):
        token, payload = issue_signed_token(self.env, {"typ": "access", "uid": self.env.user.id}, 120)
        verified = verify_signed_token(self.env, token, expected_type="access")
        self.assertEqual(verified["uid"], payload["uid"])

    def test_14_signed_token_rejects_wrong_type(self):
        token, _payload = issue_signed_token(self.env, {"typ": "access"}, 120)
        with self.assertRaises(ValidationError):
            verify_signed_token(self.env, token, expected_type="refresh")

    def test_15_session_create_is_internal_only(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.mobile.session"].create({})

    def test_16_sync_create_is_internal_only(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.mobile.sync"].create({})

    def test_17_push_create_is_internal_only(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.mobile.push"].create({})

    def test_18_media_create_is_internal_only(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.mobile.media"].create({})

    def test_19_gps_create_is_internal_only(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.mobile.gps"].create({})

    def test_20_device_lifecycle_selection(self):
        values = dict(self.env["fleetone.mobile.device"]._fields["state"].selection)
        self.assertEqual(set(values), {"draft", "pairing", "paired", "suspended", "revoked"})

