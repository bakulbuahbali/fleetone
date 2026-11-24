# -*- coding: utf-8 -*-

from odoo.exceptions import ValidationError

from .common import ComponentCase


class TestFleetOneComponentMaster(ComponentCase):
    def test_01_component_models_are_registered(self):
        for model_name in (
            "fleetone.component.category", "fleetone.component.brand", "fleetone.component.model",
            "fleetone.component.template", "fleetone.component.registry", "fleetone.component.event",
            "fleetone.component.warranty", "fleetone.component.meter", "fleetone.component.attachment",
        ):
            self.assertIn(model_name, self.env)

    def test_02_vehicle_transferred_contract_models_are_owned_here(self):
        self.assertIn("fleetone.vehicle.component.type", self.env)
        self.assertIn("fleetone.vehicle.component", self.env)

    def test_03_serial_required_is_enforced(self):
        serial_template = self.template.copy({"name": "Serialized Engine", "code": "SER-ENG", "serial_required": True})
        with self.assertRaises(ValidationError):
            self.env["fleetone.component.registry"].create({
                "template_id": serial_template.id,
                "company_id": self.env.company.id,
            })

    def test_04_compatibility_type_builds_canonical_template(self):
        compat = self.env["fleetone.vehicle.component.type"].create({
            "name": "Legacy PTO",
            "code": "LPTO",
            "company_id": self.env.company.id,
        })
        self.assertTrue(compat.template_id)
        self.assertEqual(compat.template_id.code, "LPTO")

    def test_05_registry_starts_in_draft(self):
        registry = self._registry("MASTER-005")
        self.assertEqual(registry.state, "draft")

    def test_06_warranty_end_date_follows_month_limit(self):
        registry = self._registry("MASTER-006")
        registry.write({"warranty_start_date": "2026-01-15", "warranty_months": 12})
        self.assertEqual(str(registry.warranty_end_date), "2027-01-15")




