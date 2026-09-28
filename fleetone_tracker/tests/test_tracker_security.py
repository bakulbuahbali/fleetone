# -*- coding: utf-8 -*-

from datetime import datetime

from odoo.exceptions import AccessError, UserError, ValidationError

from .common import FleetOneTrackerCase


class TestFleetOneTrackerSecurity(FleetOneTrackerCase):

    def test_37_tracker_user_cannot_write_tracker_master(self):
        vehicle = self._new_vehicle("TRK-SEC-037")
        user = self._new_tracker_user("user37", "fleetone_tracker.group_fleetone_tracker_user")
        with self.assertRaises(AccessError):
            vehicle.tracker_unit_id.with_user(user).write({"note": "bypass"})

    def test_38_manager_cannot_forge_location_context_bypass(self):
        vehicle = self._new_vehicle("TRK-SEC-038")
        manager = self._new_tracker_user("manager38", "fleetone_tracker.group_fleetone_tracker_manager")
        with self.assertRaises(UserError):
            vehicle.tracker_unit_id.with_user(manager).with_context(
                fleetone_tracker_transfer_write=True
            ).write({"current_location_id": self.location_a.id})

    def test_39_manager_cannot_forge_device_lifecycle_context(self):
        manager = self._new_tracker_user("manager39", "fleetone_tracker.group_fleetone_tracker_manager")
        device = self.env["fleetone.vehicle.tracker.device"].with_user(manager).create({
            "name": "Security Device 39", "code": "GPS-SEC-039"
        })
        with self.assertRaises(UserError):
            device.with_user(manager).with_context(
                fleetone_tracker_device_workflow=True
            ).write({"state": "retired"})

    def test_40_manager_cannot_forge_assignment_workflow_context(self):
        vehicle = self._new_vehicle("TRK-SEC-040")
        manager = self._new_tracker_user("manager40", "fleetone_tracker.group_fleetone_tracker_manager")
        device = self.env["fleetone.vehicle.tracker.device"].with_user(manager).create({
            "name": "Security Device 40", "code": "GPS-SEC-040"
        })
        assignment = self.env["fleetone.vehicle.tracker.assignment"].with_user(manager).create({
            "device_id": device.id, "vehicle_id": vehicle.id,
        })
        with self.assertRaises(UserError):
            assignment.with_user(manager).with_context(
                fleetone_tracker_assignment_workflow=True
            ).write({"date_end": datetime(2026, 8, 18).date()})

    def test_41_tracker_user_can_transfer_through_controlled_wizard(self):
        vehicle = self._new_vehicle("TRK-SEC-041")
        user = self._new_tracker_user("user41", "fleetone_tracker.group_fleetone_tracker_user")
        self._transfer(vehicle.tracker_unit_id, self.location_a, user=user)
        self.assertEqual(vehicle.tracker_unit_id.current_location_id, self.location_a)

    def test_42_device_history_has_no_create_acl(self):
        model = self.env["ir.model"]._get("fleetone.vehicle.tracker.history")
        create_acl = self.env["ir.model.access"].search([
            ("model_id", "=", model.id), ("perm_create", "=", True)
        ])
        self.assertFalse(create_acl)

    def test_43_company_record_rules_cover_all_tracker_models(self):
        models = {
            "fleetone.tracker.unit",
            "fleetone.tracker.location",
            "fleetone.tracker.rate",
            "fleetone.tracker.history",
            "fleetone.vehicle.tracker.device",
            "fleetone.vehicle.tracker.assignment",
            "fleetone.vehicle.tracker.history",
        }
        ruled = set(self.env["ir.rule"].search([
            ("model_id.model", "in", list(models))
        ]).mapped("model_id.model"))
        self.assertEqual(ruled, models)

    def test_44_tool_tracker_models_are_not_owned_by_addon_11(self):
        # Future Tool addons may coexist later; this only verifies addon #11 did
        # not register those model identities as its own model XML IDs.
        model_data = self.env["ir.model.data"].search([
            ("module", "=", "fleetone_tracker"),
            ("name", "in", [
                "model_fleetone_tool_inventory",
                "model_fleetone_tool_kit",
                "model_fleetone_tool_assignment",
            ]),
        ])
        self.assertFalse(model_data)

    def test_45_tracker_master_view_disables_manual_create(self):
        view = self.env.ref("fleetone_tracker.view_fleetone_tracker_unit_list")
        self.assertIn('create="false"', view.arch_db)

    def test_46_tracker_history_view_disables_manual_create(self):
        view = self.env.ref("fleetone_tracker.view_fleetone_tracker_history_list")
        self.assertIn('create="false"', view.arch_db)

    def test_47_standard_unmanaged_vehicle_does_not_get_tracker_master(self):
        vehicle = self.env["fleet.vehicle"].create({"model_id": self.vehicle_model.id})
        self.assertFalse(vehicle.tracker_unit_id)

    def test_48_tracker_device_assignment_requires_managed_unit(self):
        vehicle = self.env["fleet.vehicle"].create({"model_id": self.vehicle_model.id})
        device = self.env["fleetone.vehicle.tracker.device"].create({
            "name": "Security Device 48", "code": "GPS-SEC-048"
        })
        with self.assertRaises(ValidationError):
            self.env["fleetone.vehicle.tracker.assignment"].create({
                "device_id": device.id, "vehicle_id": vehicle.id,
            })

