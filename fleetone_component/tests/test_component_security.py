# -*- coding: utf-8 -*-

from odoo.exceptions import AccessError

from .common import ComponentCase


class TestFleetOneComponentSecurity(ComponentCase):
    def test_19_reader_cannot_create_registry(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.component.registry"].with_user(self.read_user).create({
                "template_id": self.template.id,
                "company_id": self.env.company.id,
            })

    def test_20_manager_can_execute_lifecycle(self):
        registry = self._registry("SEC-020").with_user(self.manager_user)
        registry.action_set_in_stock()
        self.assertEqual(registry.state, "in_stock")

    def test_21_event_acl_does_not_replace_backend_immutability(self):
        registry = self._registry("SEC-021").with_user(self.manager_user)
        registry.action_set_in_stock()
        event = registry.event_ids[0]
        with self.assertRaises(AccessError):
            event.unlink()

    def test_22_component_record_rules_exist(self):
        for model_name in ("fleetone.component.registry", "fleetone.component.event", "fleetone.component.meter"):
            self.assertTrue(self.env["ir.rule"].search([("model_id.model", "=", model_name), ("active", "=", True)], limit=1))

    def test_23_standard_fleet_user_does_not_receive_component_acl(self):
        component_acl = self.env["ir.model.access"].search([
            ("model_id.model", "=", "fleetone.component.registry"),
            ("group_id", "=", self.env.ref("fleet.fleet_group_user").id),
        ])
        self.assertFalse(component_acl)




