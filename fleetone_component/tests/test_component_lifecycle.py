# -*- coding: utf-8 -*-

from odoo.exceptions import AccessError, UserError, ValidationError

from .common import ComponentCase


class TestFleetOneComponentLifecycle(ComponentCase):
    def test_07_direct_installed_create_is_blocked(self):
        vehicle = self._managed_vehicle("CMP-007")
        with self.assertRaises(AccessError):
            self.env["fleetone.component.registry"].create({
                "template_id": self.template.id,
                "company_id": self.env.company.id,
                "state": "installed",
                "vehicle_id": vehicle.id,
            })

    def test_08_receive_creates_immutable_lifecycle_evidence(self):
        registry = self._registry("LIFE-008").with_user(self.manager_user)
        registry.action_set_in_stock()
        self.assertEqual(registry.state, "in_stock")
        self.assertTrue(registry.event_ids.filtered(lambda e: e.event_type == "receive"))

    def test_09_install_uses_controlled_action(self):
        registry = self._registry("LIFE-009").with_user(self.manager_user)
        vehicle = self._managed_vehicle("CMP-009")
        registry.action_set_in_stock()
        registry._action_install_component(vehicle, "2026-08-01", 12000.0, 500.0, "Install test")
        self.assertEqual(registry.state, "installed")
        self.assertEqual(registry.vehicle_id, vehicle)
        self.assertEqual(registry.install_odometer_km, 12000.0)

    def test_10_direct_lifecycle_write_is_blocked(self):
        registry = self._registry("LIFE-010")
        with self.assertRaises(AccessError):
            registry.write({"state": "in_stock"})

    def test_11_remove_preserves_vehicle_snapshot_in_event(self):
        registry = self._registry("LIFE-011").with_user(self.manager_user)
        vehicle = self._managed_vehicle("CMP-011")
        registry.action_set_in_stock()
        registry._action_install_component(vehicle, "2026-08-01", 100.0, 10.0)
        registry._action_remove_component("2026-08-02", 150.0, 12.0, "Test", "Removed")
        self.assertEqual(registry.state, "removed")
        self.assertFalse(registry.vehicle_id)
        remove_event = registry.event_ids.filtered(lambda e: e.event_type == "remove")[-1]
        self.assertEqual(remove_event.vehicle_id, vehicle)

    def test_12_replace_is_atomic_business_operation(self):
        old = self._registry("LIFE-012-A").with_user(self.manager_user)
        new = self._registry("LIFE-012-B").with_user(self.manager_user)
        vehicle = self._managed_vehicle("CMP-012")
        old.action_set_in_stock(); new.action_set_in_stock()
        old._action_install_component(vehicle, "2026-08-01", 100.0, 10.0)
        old._action_replace_component(new, "2026-08-03", 200.0, 20.0, "Scheduled replacement")
        self.assertEqual(old.state, "removed")
        self.assertEqual(new.state, "installed")
        self.assertEqual(new.vehicle_id, vehicle)

    def test_13_installed_component_cannot_be_scrapped(self):
        registry = self._registry("LIFE-013").with_user(self.manager_user)
        vehicle = self._managed_vehicle("CMP-013")
        registry.action_set_in_stock(); registry._action_install_component(vehicle)
        with self.assertRaises(UserError):
            registry.action_mark_scrapped()

    def test_14_component_with_history_cannot_be_deleted(self):
        registry = self._registry("LIFE-014").with_user(self.manager_user)
        registry.action_set_in_stock()
        with self.assertRaises(UserError):
            registry.unlink()

    def test_15_lifecycle_event_cannot_be_created_manually(self):
        registry = self._registry("LIFE-015")
        with self.assertRaises(AccessError):
            self.env["fleetone.component.event"].create({
                "registry_id": registry.id,
                "template_id": self.template.id,
                "company_id": self.env.company.id,
                "event_type": "install",
                "vehicle_id": self._managed_vehicle("CMP-015").id,
            })

    def test_16_event_history_is_immutable(self):
        registry = self._registry("LIFE-016").with_user(self.manager_user)
        registry.action_set_in_stock()
        event = registry.event_ids[0]
        with self.assertRaises(AccessError):
            event.write({"description": "Rewritten history"})

    def test_17_component_code_is_immutable_after_lifecycle(self):
        registry = self._registry("LIFE-017").with_user(self.manager_user)
        registry.action_set_in_stock()
        other_template = self.template.copy({"name": "Other", "code": "OTHER-17"})
        with self.assertRaises(AccessError):
            registry.write({"template_id": other_template.id})

    def test_18_cross_company_install_is_blocked(self):
        registry = self._registry("LIFE-018").with_user(self.manager_user)
        registry.action_set_in_stock()
        other_company = self.env["res.company"].create({"name": "Component Other Company"})
        vehicle = self.env["fleet.vehicle"].with_company(other_company).with_context(
            fleetone_vehicle_master_action=True
        ).create({"fleetone_unit_id": "CMP-018", "company_id": other_company.id})
        with self.assertRaises(ValidationError):
            registry._action_install_component(vehicle)




