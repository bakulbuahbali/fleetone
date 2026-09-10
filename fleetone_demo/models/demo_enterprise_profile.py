# -*- coding: utf-8 -*-
"""Source-backed Sales/Full/Training enterprise master spine and baseline operations.

This is intentionally not a fake analytics generator. It creates source records and
lets Reporting/KPI/Dashboard/AI readiness remain explicit until their owner flows are
runtime-proven.
"""
from odoo import api, models, _
from odoo.exceptions import ValidationError
from .demo_internal import internal_context


class FleetOneDemoEnterpriseProfile(models.AbstractModel):
    _name = "fleetone.demo.enterprise.profile"
    _description = "FleetOne Demo Enterprise Profile Generator"

    HEROES = (
        ("A", "NLD-A001", "DEMO-A001", "Hauler 300", "Healthy / Normal Operation"),
        ("B", "NLD-B002", "DEMO-B002", "Hauler 420", "Preventive Maintenance"),
        ("C", "NLD-C003", "DEMO-C003", "Tanker 250", "Fuel / Fluid Exception"),
        ("D", "NLD-D004", "DEMO-D004", "Cargo 220", "Governance / Compliance"),
        ("E", "NLD-E005", "DEMO-E005", "Hauler 420", "Recall"),
        ("F", "NLD-F006", "DEMO-F006", "Hauler 420", "AI Predictive Risk"),
    )

    PEOPLE = (
        ("A", "Bima Pratama Demo", "bima.driver@example.invalid"),
        ("B", "Raka Mahendra Demo", "raka.driver@example.invalid"),
        ("C", "Satria Wicaksana Demo", "satria.driver@example.invalid"),
        ("D", "Nanda Prakoso Demo", "nanda.driver@example.invalid"),
        ("E", "Arya Kurnia Demo", "arya.driver@example.invalid"),
        ("F", "Fajar Santoso Demo", "fajar.driver@example.invalid"),
    )

    PARTNERS = (
        ("VENDOR-PARTS", "PT Suku Cadang Prima Demo", "parts@example.invalid", "supplier"),
        ("VENDOR-FUEL", "PT Energi Armada Demo", "fuel@example.invalid", "supplier"),
        ("VENDOR-REPAIR", "PT Bengkel Mitra Teknik Demo", "repair@example.invalid", "supplier"),
        ("VENDOR-TIRE", "PT Ban Nusantara Demo", "tire@example.invalid", "supplier"),
        ("VENDOR-TELEM", "PT Telematika Armada Demo", "telematics@example.invalid", "supplier"),
        ("CUSTOMER-EAST", "PT Ritel Timur Demo", "operations-east@example.invalid", "customer"),
        ("CUSTOMER-WEST", "PT Industri Barat Demo", "operations-west@example.invalid", "customer"),
        ("INSURER-DEMO", "PT Proteksi Armada Demo", "claims@example.invalid", "supplier"),
    )

    LOCATIONS = (
        ("LOC-NLD-HO", "NLD-HO", "NLD Head Office & Admin Center", "office", {}),
        ("LOC-NLD-YARD", "NLD-YARD", "NLD Main Yard & Fleet Pool", "yard",
         {"is_default": True, "is_trip_origin": True, "is_trip_destination": True}),
        ("LOC-NLD-WS", "NLD-WS", "NLD Central Workshop & Garage", "workshop",
         {"is_workshop": True, "is_trip_destination": True}),
        ("LOC-NLD-FUEL", "NLD-FUEL", "NLD Internal Fuel Site", "fuel_site",
         {"is_fuel_site": True}),
        ("LOC-NLD-WH", "NLD-WH", "NLD Central Parts Warehouse", "warehouse", {}),
        ("LOC-NLD-CUST-E", "NLD-CUST-E", "NLD East Customer Job Site", "customer_site",
         {"is_trip_destination": True}),
        ("LOC-NLD-CUST-W", "NLD-CUST-W", "NLD West Customer Job Site", "customer_site",
         {"is_trip_destination": True}),
    )

    @api.model
    def _register(self, dataset, record, logical_key, model_key, step,
                  ownership_type="created_owned", strategy="RESET_UNSUPPORTED",
                  priority=100):
        return self.env["fleetone.demo.registry.service"].register_exact(
            dataset=dataset,
            model_key=model_key,
            record=record,
            logical_demo_key=logical_key,
            generation_step=step,
            ownership_type=ownership_type,
            delete_strategy=strategy,
            delete_priority=priority,
        )

    @api.model
    def _ref(self, xmlid, expected):
        rec = self.env.ref(xmlid, raise_if_not_found=False)
        if not rec or rec._name != expected:
            raise ValidationError(_("Missing enterprise source reference: %s") % xmlid)
        return rec

    @api.model
    def _source_refs(self):
        return {
            "country": self._ref("base.id", "res.country"),
            "class": self._ref("fleetone_base.fleetone_class_code_heavy_duty", "fleetone.class.code"),
            "status": self._ref("fleetone_base.fleetone_unit_status_active", "fleetone.unit.status"),
            "department": self._ref("fleetone_base.fleetone_department_operations", "fleetone.department"),
            "pm_group": self._ref("fleetone_base.fleetone_pm_group_a_service", "fleetone.pm.group"),
            "cost": self._ref("fleetone_base.fleetone_cost_code_repair", "fleetone.cost.code"),
            "condition": self._ref("fleetone_vehicle.vehicle_condition_good", "fleetone.vehicle.condition"),
        }

    @api.model
    def _generate_company(self, dataset, refs):
        company = self.env["fleetone.demo.safety"].create_demo_company({
            "name": "PT Nusantara Logistics Demo",
            "email": "office@nusantara-logistics.example.invalid",
            "phone": "000-DEMO-NLD-100",
            "street": "Jalan Armada Demo No. 100, Kawasan Operasi Fiktif",
            "city": "Surabaya",
            "country_id": refs["country"].id,
        })
        self._register(
            dataset, company, "COMPANY-NLD", "enterprise.company",
            "master.company", strategy="RESET_UNSUPPORTED", priority=100,
        )
        dataset.with_context(
            **internal_context(), _fleetone_demo_operation_internal=True
        ).write({"demo_company_id": company.id})
        return company

    @api.model
    def _generate_partners(self, dataset, company, refs):
        records = {}
        for key, name, email, kind in self.PARTNERS:
            vals = {
                "name": name, "is_company": True, "email": email,
                "company_id": company.id, "country_id": refs["country"].id,
                "fleetone_is_fleet_partner": True,
            }
            if kind == "supplier":
                vals["supplier_rank"] = 1
            else:
                vals["customer_rank"] = 1
                vals["fleetone_is_fleet_customer"] = True
            if key == "VENDOR-PARTS":
                vals["fleetone_is_parts_vendor"] = True
            elif key == "VENDOR-FUEL":
                vals["fleetone_is_fuel_vendor"] = True
            elif key == "VENDOR-REPAIR":
                vals.update({
                    "fleetone_is_repair_vendor": True,
                    "fleetone_is_service_vendor": True,
                })
            elif key == "VENDOR-TIRE":
                vals["fleetone_is_tire_vendor"] = True
            elif key == "VENDOR-TELEM":
                vals["fleetone_is_service_vendor"] = True
            elif key == "INSURER-DEMO":
                vals["fleetone_is_insurer"] = True
            rec = self.env["res.partner"].create(vals)
            self._register(dataset, rec, key, "enterprise.partner", "master.partners", priority=200)
            records[key] = rec
        return records

    @api.model
    def _generate_locations(self, dataset, company, refs, partners):
        result = {}
        for key, code, name, location_type, flags in self.LOCATIONS:
            vals = {
                "company_id": company.id, "code": code, "name": name,
                "location_type": location_type, "city": "Surabaya",
                "country_id": refs["country"].id, "active": True,
            }
            vals.update(flags)
            if key == "LOC-NLD-CUST-E":
                vals["partner_id"] = partners["CUSTOMER-EAST"].id
            elif key == "LOC-NLD-CUST-W":
                vals["partner_id"] = partners["CUSTOMER-WEST"].id
            rec = self.env["fleetone.location"].create(vals)
            self._register(dataset, rec, key, "enterprise.location", "master.locations", priority=300)
            result[key] = rec
        company.write({
            "fleetone_default_location_id": result["LOC-NLD-YARD"].id,
            "fleetone_default_class_id": refs["class"].id,
            "fleetone_default_unit_status_id": refs["status"].id,
            "fleetone_default_department_id": refs["department"].id,
            "fleetone_default_pm_group_id": refs["pm_group"].id,
            "fleetone_default_cost_code_id": refs["cost"].id,
        })
        return result

    @api.model
    def _generate_vehicle_models(self, dataset):
        brand = self.env["fleet.vehicle.model.brand"].create({"name": "DemoMotors"})
        self._register(dataset, brand, "BRAND-DEMOMOTORS", "enterprise.vehicle.brand",
                       "master.vehicle_models", priority=400)
        result = {}
        for name in ("Hauler 300", "Hauler 420", "Tanker 250", "Cargo 220"):
            model = self.env["fleet.vehicle.model"].create({"name": name, "brand_id": brand.id})
            key = "MODEL-" + name.upper().replace(" ", "-").replace(".", "")
            self._register(dataset, model, key, "enterprise.vehicle.model",
                           "master.vehicle_models", priority=410)
            result[name] = model
        return result

    @api.model
    def _generate_people_and_heroes(self, dataset, clock, company, refs, locations,
                                    partners, models_by_name):
        people = {}
        for letter, name, email in self.PEOPLE:
            partner = self.env["res.partner"].create({
                "name": name, "is_company": False, "email": email,
                "company_id": company.id, "country_id": refs["country"].id,
            })
            self._register(dataset, partner, "PARTNER-DRV-"+letter, "enterprise.partner",
                           "master.people", priority=500)
            employee = self.env["hr.employee"].create({
                "name": name, "company_id": company.id, "work_email": email,
            })
            self._register(dataset, employee, "EMP-DRV-"+letter, "enterprise.employee",
                           "master.people", priority=500)
            driver = self.env["fleetone.driver"].create({
                "company_id": company.id, "name": name, "code": "NLD-DRV-"+letter,
                "state": "draft", "driver_type": "employee",
                "partner_id": partner.id, "employee_id": employee.id,
                "department_id": refs["department"].id,
                "home_location_id": locations["LOC-NLD-YARD"].id,
                "is_driver": True, "is_mechanic": False,
                "date_hired": clock.date_offset(-180 - (ord(letter)-65)*20),
            })
            self._register(dataset, driver, "DRV-"+letter, "enterprise.driver",
                           "master.people", priority=510)
            before = driver.status_history_ids
            driver.action_activate()
            history = driver.status_history_ids - before
            if len(history) != 1:
                raise ValidationError(
                    _("Driver activation side-effect could not be attributed exactly.")
                )
            self._register(
                dataset, history, "DRVHIST-"+letter, "enterprise.driver.activation",
                "master.people", ownership_type="side_effect_owned",
                strategy="RESET_UNSUPPORTED", priority=515,
            )
            people[letter] = {"partner": partner, "employee": employee, "driver": driver}

        heroes = {}
        for letter, unit, plate, model_name, story in self.HEROES:
            customer = partners["CUSTOMER-EAST"] if letter in ("A","C","E") else partners["CUSTOMER-WEST"]
            vehicle = self.env["fleet.vehicle"].with_context(
                fleetone_vehicle_master_action=True
            ).create({
                "company_id": company.id, "fleetone_unit_id": unit,
                "license_plate": plate, "model_id": models_by_name[model_name].id,
                "fleetone_unit_type": "vehicle",
                "fleetone_class_id": refs["class"].id,
                "fleetone_status_id": refs["status"].id,
                "fleetone_department_id": refs["department"].id,
                "fleetone_location_id": locations["LOC-NLD-YARD"].id,
                "fleetone_customer_id": customer.id,
                "fleetone_pm_group_id": refs["pm_group"].id,
                "fleetone_vehicle_condition_id": refs["condition"].id,
                "fleetone_in_service_date": clock.date_offset(-365 - (ord(letter)-65)*30),
                "fleetone_vehicle_lifecycle_state": "draft",
            })
            self._register(dataset, vehicle, "HERO-"+letter, "enterprise.vehicle",
                           "master.hero_units", priority=600)
            vehicle.action_fleetone_put_in_service()
            heroes[letter] = vehicle
        return people, heroes

    @api.model
    def generate_enterprise_baseline(self, dataset, clock):
        if dataset.profile == "quick":
            raise ValidationError(_("Enterprise baseline is not used by Quick."))
        refs = self._source_refs()
        company = self._generate_company(dataset, refs)
        scope = self.env["fleetone.demo.company.scope"].activate_for_generation(company)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        clock = clock.with_env(scope.env)
        company = company.with_env(scope.env)
        refs = {key: record.with_env(scope.env) for key, record in refs.items()}
        partners = service._generate_partners(dataset, company, refs)
        locations = service._generate_locations(dataset, company, refs, partners)
        vehicle_models = service._generate_vehicle_models(dataset)
        people, heroes = service._generate_people_and_heroes(
            dataset, clock, company, refs, locations, partners, vehicle_models
        )
        return {
            "company": company,
            "refs": refs,
            "partners": partners,
            "locations": locations,
            "people": people,
            "heroes": heroes,
            "profile": dataset.profile,
            "presentation_story": "PT Nusantara Logistics Demo / Hero Units A-F",
        }







