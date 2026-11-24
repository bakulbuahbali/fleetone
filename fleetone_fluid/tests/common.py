# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase


class FluidCommonCase(TransactionCase):
    """Small deterministic fixture for tests that do not need physical stock."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.write({
            "fleetone_fluid_require_meter": False,
            "fleetone_fluid_post_meter_reading": False,
        })
        cls.uom = cls.env.ref("uom.product_uom_litre")
        cls.brand = cls.env["fleet.vehicle.model.brand"].create({"name": "Fluid Test Brand"})
        cls.vehicle_model = cls.env["fleet.vehicle.model"].create({
            "name": "Fluid Test Model",
            "brand_id": cls.brand.id,
        })
        cls.vehicle = cls.env["fleet.vehicle"].create({
            "model_id": cls.vehicle_model.id,
            "license_plate": "FLUID-TEST",
            "company_id": cls.company.id,
        })
        cls.fluid_type = cls.env["fleetone.fluid.type"].create({
            "name": "Test Coolant",
            "code": "test coolant",
            "company_id": cls.company.id,
            "category": "coolant",
            "uom_id": cls.uom.id,
            "integration_mode": "external",
            "meter_required": False,
        })

    def new_external_ticket(self, **overrides):
        values = {
            "company_id": self.company.id,
            "vehicle_id": self.vehicle.id,
            "fluid_type_id": self.fluid_type.id,
            "inventory_mode": "external",
            "uom_id": self.uom.id,
            "quantity": 2.0,
            "external_unit_cost": 10.0,
        }
        values.update(overrides)
        return self.env["fleetone.fluid.ticket"].create(values)


