
# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneMobileSecurity(TransactionCase):

    def test_01_mobile_user_group_exists(self):
        self.assertTrue(self.env.ref("fleetone_mobile.group_fleetone_mobile_user"))

    def test_02_mobile_supervisor_implies_user(self):
        supervisor = self.env.ref("fleetone_mobile.group_fleetone_mobile_supervisor")
        self.assertIn(self.env.ref("fleetone_mobile.group_fleetone_mobile_user"), supervisor.implied_ids)

    def test_03_mobile_manager_implies_supervisor(self):
        manager = self.env.ref("fleetone_mobile.group_fleetone_mobile_manager")
        self.assertIn(self.env.ref("fleetone_mobile.group_fleetone_mobile_supervisor"), manager.implied_ids)

    def test_04_mobile_admin_implies_manager(self):
        admin = self.env.ref("fleetone_mobile.group_fleetone_mobile_admin")
        self.assertIn(self.env.ref("fleetone_mobile.group_fleetone_mobile_manager"), admin.implied_ids)

    def test_05_mobile_user_does_not_imply_trip_user(self):
        mobile = self.env.ref("fleetone_mobile.group_fleetone_mobile_user")
        self.assertNotIn(self.env.ref("fleetone_trip.group_fleetone_trip_user"), mobile.trans_implied_ids)

    def test_06_mobile_user_does_not_imply_assignment_user(self):
        mobile = self.env.ref("fleetone_mobile.group_fleetone_mobile_user")
        self.assertNotIn(self.env.ref("fleetone_assignment.group_fleetone_assignment_user"), mobile.trans_implied_ids)

    def test_07_mobile_user_does_not_imply_workshop_technician(self):
        mobile = self.env.ref("fleetone_mobile.group_fleetone_mobile_user")
        self.assertNotIn(self.env.ref("fleetone_workshop.group_fleetone_workshop_technician"), mobile.trans_implied_ids)

    def test_08_mobile_user_does_not_imply_fuel_user(self):
        mobile = self.env.ref("fleetone_mobile.group_fleetone_mobile_user")
        self.assertNotIn(self.env.ref("fleetone_fuel.group_fleetone_fuel_user"), mobile.trans_implied_ids)

    def test_09_mobile_user_does_not_imply_alert_operator(self):
        mobile = self.env.ref("fleetone_mobile.group_fleetone_mobile_user")
        self.assertNotIn(self.env.ref("fleetone_alerts.group_fleetone_alerts_operator"), mobile.trans_implied_ids)

    def test_10_session_hash_fields_are_manager_restricted(self):
        field = self.env["fleetone.mobile.session"]._fields["refresh_token_hash"]
        self.assertIn("fleetone_mobile.group_fleetone_mobile_manager", field.groups)

    def test_11_device_uuid_hash_is_manager_restricted(self):
        field = self.env["fleetone.mobile.device"]._fields["device_uuid_hash"]
        self.assertIn("fleetone_mobile.group_fleetone_mobile_manager", field.groups)

    def test_12_record_rule_models_exist(self):
        for xmlid in (
            "rule_mobile_device_user_own", "rule_mobile_session_user_own",
            "rule_mobile_sync_user_own", "rule_mobile_push_user_own",
            "rule_mobile_media_user_own", "rule_mobile_gps_user_own",
        ):
            self.assertTrue(self.env.ref("fleetone_mobile.%s" % xmlid))

