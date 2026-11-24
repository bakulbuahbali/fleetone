

# -*- coding: utf-8 -*-

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneDriverIntegration(TransactionCase):
    """Integration tests with HR, Contacts, and the canonical Odoo Fleet Unit."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Integrated Driver Contact"})
        cls.employee = cls.env["hr.employee"].create({
            "name": "Integrated Employee",
            "company_id": cls.env.company.id,
            "fleetone_is_driver": False,
        })

    def _vehicle_model(self):
        model = self.env["fleet.vehicle.model"].search([], limit=1)
        if model:
            return model
        make = self.env["fleet.vehicle.model.brand"].create({"name": "FleetOne Test Make"})
        return self.env["fleet.vehicle.model"].create({
            "name": "FleetOne Test Model",
            "brand_id": make.id,
        })

    def test_18_hr_helper_prepares_driver_values(self):
        self.employee.write({
            "fleetone_employee_no": "H-001",
            "fleetone_is_mechanic": True,
            "fleetone_ro_billing_rate": 125.0,
        })
        vals = self.employee._fleetone_prepare_driver_vals()
        self.assertEqual(vals["employee_id"], self.employee.id)
        self.assertTrue(vals["is_mechanic"])
        self.assertEqual(vals["ro_billing_rate"], 125.0)

    def test_19_hr_action_creates_driver_profile(self):
        self.employee.write({"fleetone_is_driver": True})
        self.assertTrue(self.employee.fleetone_driver_id)
        self.assertEqual(self.employee.fleetone_driver_id.employee_id, self.employee)

    def test_20_hr_sync_updates_linked_driver(self):
        self.employee.write({"fleetone_is_driver": True})
        driver = self.employee.fleetone_driver_id
        self.employee.write({"fleetone_is_mechanic": True, "fleetone_ro_billing_rate": 200.0})
        self.assertTrue(driver.is_mechanic)
        self.assertEqual(driver.ro_billing_rate, 200.0)

    def test_21_partner_explicit_creation_creates_driver(self):
        self.partner.write({"is_fleetone_driver": True})
        driver = self.partner._fleetone_create_driver_record()
        self.assertEqual(driver.partner_id, self.partner)
        self.assertEqual(self.partner.fleetone_driver_id, driver)

    def test_22_vehicle_driver_assignment_syncs_native_partner(self):
        driver = self.env["fleetone.driver"].create({
            "name": "Vehicle Driver",
            "partner_id": self.partner.id,
        })
        driver.action_activate()
        vehicle = self.env["fleet.vehicle"].create({
            "model_id": self._vehicle_model().id,
            "company_id": self.env.company.id,
        })
        vehicle.fleetone_driver_id = driver
        self.assertEqual(vehicle.driver_id, self.partner)
        self.assertEqual(vehicle.fleetone_driver_id, driver)

    def test_23_vehicle_rejects_non_operational_driver(self):
        driver = self.env["fleetone.driver"].create({
            "name": "Draft Vehicle Driver",
            "partner_id": self.partner.id,
        })
        vehicle = self.env["fleet.vehicle"].create({
            "model_id": self._vehicle_model().id,
            "company_id": self.env.company.id,
        })
        with self.assertRaises(ValidationError):
            vehicle.fleetone_driver_id = driver

    def test_24_driver_vehicle_smart_action_is_available(self):
        driver = self.env["fleetone.driver"].create({
            "name": "Navigation Driver",
            "partner_id": self.partner.id,
        })
        action = driver.action_open_vehicles()
        self.assertEqual(action["res_model"], "fleet.vehicle")
        self.assertIn("domain", action)

    def test_25_assignment_bridge_is_bounded_without_later_addon(self):
        vehicle = self.env["fleet.vehicle"].create({
            "model_id": self._vehicle_model().id,
            "company_id": self.env.company.id,
        })
        if not vehicle._assignment_model_available():
            self.assertFalse(vehicle._fleetone_create_assignment_history(self.env["fleetone.driver"]))


    def test_26_mechanic_only_hr_creates_one_profile(self):
        employee = self.env["hr.employee"].create({
            "name": "Mechanic Only", "company_id": self.env.company.id,
            "fleetone_is_driver": False, "fleetone_is_mechanic": True,
            "fleetone_ro_billing_rate": 150.0,
        })
        driver = employee.fleetone_driver_id
        self.assertTrue(driver)
        self.assertTrue(driver.is_mechanic)
        self.assertFalse(driver.is_driver)
        self.assertEqual(driver.ro_billing_rate, 150.0)
        employee.action_create_fleetone_driver()
        self.assertEqual(employee.fleetone_driver_id, driver)
        self.assertEqual(self.env["fleetone.driver"].search_count([
            ("employee_id", "=", employee.id)]), 1)


