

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
    def _register_demo_record(self, dataset, record, logical_key, model_key, step,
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
    def _foundation_context(self, dataset):
        """Return the validated reusable Foundation in Demo-company scope when present.

        Quick and Full intentionally describe the same fictional enterprise.  The
        reusable Quick Foundation therefore owns a small set of canonical masters
        (Company, Customer East, Yard, Customer East site, DemoMotors/Hauler 300,
        Driver A aggregate, Hero A).  Full must ADOPT those exact records rather
        than duplicate them.
        """
        dataset.ensure_one()
        foundation_service = self.env["fleetone.demo.foundation.service"]
        Foundation = self.env["fleetone.demo.foundation"]
        foundations = Foundation.search([
            ("code", "=", foundation_service.FOUNDATION_CODE),
        ])
        if len(foundations) > 1:
            raise ValidationError(
                _("Multiple reusable FleetOne Demo Foundations exist; deterministic Enterprise adoption is blocked.")
            )
        foundation = foundations[:1]
        if not foundation:
            clock = self.env["fleetone.demo.clock"].for_dataset(dataset)
            foundation = foundation_service.bootstrap_for_dataset(dataset, clock)
        if not foundation.company_id:
            raise ValidationError(_("Reusable FleetOne Demo Foundation has no Demo Company binding."))

        scope = self.env["fleetone.demo.company.scope"].activate_for_generation(
            foundation.company_id
        )
        service = self.with_env(scope.env)
        scoped_dataset = dataset.with_env(scope.env)
        scoped_foundation = foundation.with_env(scope.env)
        scoped_foundation_service = scope.env["fleetone.demo.foundation.service"]
        scoped_foundation_service.validate_foundation(scoped_foundation)
        reconciled_company = scoped_foundation_service.reconcile_legacy_company_contract(
            scoped_foundation
        )

        if scoped_dataset.foundation_id and scoped_dataset.foundation_id != scoped_foundation:
            raise ValidationError(
                _("Enterprise Dataset is already bound to a different reusable Demo Foundation.")
            )
        if not scoped_dataset.foundation_id:
            scoped_foundation_service.bind_dataset_references(
                scoped_dataset, scoped_foundation
            )
            # Generate Full can continue to the next Journey inside the same RPC.
            # Invalidate the caller-side Dataset cache so the newly bound Demo
            # Company/Foundation is visible to the shared Journey scope resolver
            # immediately, not only on the next request.
            dataset.invalidate_recordset(["foundation_id", "demo_company_id"])
            scoped_dataset.invalidate_recordset(["foundation_id", "demo_company_id"])
        return service, scoped_dataset, scoped_foundation, reconciled_company

    @api.model
    def _foundation_anchor(self, dataset, anchor_key, expected_model):
        dataset.ensure_one()
        foundation = dataset.foundation_id
        if not foundation:
            return False
        rows = foundation.record_ids.filtered(
            lambda row: row.logical_anchor_key == anchor_key
        )
        if len(rows) != 1:
            raise ValidationError(
                _("Reusable Foundation anchor %(key)s must exist exactly once.", key=anchor_key)
            )
        record = self.env["fleetone.demo.foundation.service"]._literal_anchor_record(rows).exists()
        if not record or record._name != expected_model:
            raise ValidationError(
                _("Reusable Foundation anchor %(key)s expected %(expected)s.", key=anchor_key, expected=expected_model)
            )
        return record

    @api.model
    def _register_reference(self, dataset, record, logical_key, model_key, step):
        return self._register_demo_record(
            dataset, record, logical_key, model_key, step,
            ownership_type="reference_only", strategy="REFERENCE_ONLY", priority=0,
        )

    @api.model
    def _assert_shared_company(self, company, refs):
        self.env["fleetone.demo.safety"].assert_safe_email(company.email)
        expected = {
            "name": "PT Nusantara Logistics Demo",
            "email": "office@example.invalid",
            "phone": "000-DEMO-NLD-100",
        }
        for field_name, value in expected.items():
            if (company[field_name] or "") != value:
                raise ValidationError(
                    _("Reusable Demo Company semantic drift on %(field)s.", field=field_name)
                )
        if company.country_id != refs["country"]:
            raise ValidationError(_("Reusable Demo Company country does not match the Enterprise contract."))
        return True

    @api.model
    def _assert_shared_partner(self, partner, company, refs):
        if partner.name != "PT Ritel Timur Demo" or partner.email != "operations-east@example.invalid":
            raise ValidationError(_("Reusable Customer East identity drifted."))
        if partner.company_id != company or partner.country_id != refs["country"]:
            raise ValidationError(_("Reusable Customer East company/country relation drifted."))
        if not partner.customer_rank or not partner.fleetone_is_fleet_customer:
            raise ValidationError(_("Reusable Customer East no longer satisfies Fleet customer semantics."))
        return True

    @api.model
    def _assert_shared_location(self, location, company, code, name, location_type,
                                partner=False):
        if location.company_id != company or location.code != code or location.name != name:
            raise ValidationError(_("Reusable Enterprise location identity drifted: %s") % code)
        if not location.active or location.location_type != location_type:
            raise ValidationError(_("Reusable Enterprise location semantic drifted: %s") % code)
        if partner and location.partner_id != partner:
            raise ValidationError(_("Reusable Enterprise customer-site relation drifted: %s") % code)
        return True

    @api.model
    def _assert_shared_driver_a(self, dataset, company, refs, locations):
        partner = self._foundation_anchor(dataset, "FND-DRIVER-PARTNER-A", "res.partner")
        employee = self._foundation_anchor(dataset, "FND-DRIVER-EMPLOYEE-A", "hr.employee")
        driver = self._foundation_anchor(dataset, "FND-DRIVER-A", "fleetone.driver")
        history = self._foundation_anchor(
            dataset, "FND-DRIVER-ACTIVATION-A", "fleetone.driver.status.history"
        )
        if partner.name != "Bima Pratama Demo" or partner.email != "bima.driver@example.invalid":
            raise ValidationError(_("Reusable Driver A partner identity drifted."))
        if employee.name != "Bima Pratama Demo" or employee.work_email != "bima.driver@example.invalid":
            raise ValidationError(_("Reusable Driver A employee identity drifted."))
        if partner.company_id != company or employee.company_id != company or driver.company_id != company:
            raise ValidationError(_("Reusable Driver A company relation drifted."))
        if driver.code != "NLD-DRV-A" or driver.partner_id != partner or driver.employee_id != employee:
            raise ValidationError(_("Reusable Driver A deterministic relation drifted."))
        if driver.department_id != refs["department"] or driver.home_location_id != locations["LOC-NLD-YARD"]:
            raise ValidationError(_("Reusable Driver A department/home-location relation drifted."))
        if history not in driver.status_history_ids:
            raise ValidationError(_("Reusable Driver A activation history relation drifted."))
        return {"partner": partner, "employee": employee, "driver": driver, "history": history}

    @api.model
    def _assert_shared_hero_a(self, dataset, company, refs, locations, partners,
                              models_by_name):
        vehicle = self._foundation_anchor(dataset, "FND-HERO-A", "fleet.vehicle")
        if (
            vehicle.company_id != company
            or vehicle.fleetone_unit_id != "NLD-A001"
            or vehicle.license_plate != "DEMO-A001"
            or vehicle.model_id != models_by_name["Hauler 300"]
            or vehicle.fleetone_location_id != locations["LOC-NLD-YARD"]
            or vehicle.fleetone_customer_id != partners["CUSTOMER-EAST"]
            or vehicle.fleetone_department_id != refs["department"]
            or vehicle.fleetone_pm_group_id != refs["pm_group"]
        ):
            raise ValidationError(_("Reusable Hero A deterministic relation drifted."))
        return vehicle

    @api.model
    def _assert_no_unproven_company_collision(self):
        matches = self.env["res.company"].with_context(active_test=False).search([
            ("name", "=", "PT Nusantara Logistics Demo"),
        ])
        if matches:
            raise ValidationError(
                _(
                    "Canonical Demo Company already exists but is not bound to the validated "
                    "reusable FleetOne Demo Foundation. Automatic name-based adoption is refused; "
                    "provenance must be reconciled explicitly."
                )
            )
        return True


    @api.model
    def _generate_company(self, dataset, refs):
        foundation_context = self._foundation_context(dataset)
        if foundation_context:
            service, scoped_dataset, foundation, reconciled_company = foundation_context
            company = foundation.company_id
            service._assert_shared_company(company, {
                key: record.with_env(service.env) for key, record in refs.items()
            })
            service._register_reference(
                scoped_dataset, company, "COMPANY-NLD", "enterprise.company",
                "master.company",
            )
            scoped_dataset.with_context(
                **internal_context(), _fleetone_demo_operation_internal=True
            ).write({"demo_company_id": company.id})
            return company, 0, reconciled_company

        self._assert_no_unproven_company_collision()
        company = self.env["fleetone.demo.safety"].create_demo_company({
            "name": "PT Nusantara Logistics Demo",
            "email": "office@example.invalid",
            "phone": "000-DEMO-NLD-100",
            "street": "Jalan Armada Demo No. 100, Kawasan Operasi Fiktif",
            "city": "Surabaya",
            "country_id": refs["country"].id,
        })
        self._register_demo_record(
            dataset, company, "COMPANY-NLD", "enterprise.company",
            "master.company", strategy="RESET_UNSUPPORTED", priority=100,
        )
        dataset.with_context(
            **internal_context(), _fleetone_demo_operation_internal=True
        ).write({"demo_company_id": company.id})
        return company, 1, 0


    @api.model
    def _generate_partners(self, dataset, company, refs):
        records = {}
        created = 0
        safety = self.env["fleetone.demo.safety"]
        shared_customer = self._foundation_anchor(
            dataset, "FND-CUSTOMER-EAST", "res.partner"
        )
        if shared_customer:
            self._assert_shared_partner(shared_customer, company, refs)

        for key, name, email, kind in self.PARTNERS:
            safety.assert_safe_email(email)
            if key == "CUSTOMER-EAST" and shared_customer:
                self._register_reference(
                    dataset, shared_customer, key, "enterprise.partner",
                    "master.partners",
                )
                records[key] = shared_customer
                continue

            vals = {
                "name": name, "is_company": True, "email": email,
                "company_id": company.id, "country_id": refs["country"].id,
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
            self._register_demo_record(dataset, rec, key, "enterprise.partner", "master.partners", priority=200)
            records[key] = rec
            created += 1
        return records, created


    @api.model
    def _generate_locations(self, dataset, company, refs, partners):
        result = {}
        created = 0
        shared = {
            "LOC-NLD-YARD": self._foundation_anchor(
                dataset, "FND-LOC-YARD", "fleetone.location"
            ),
            "LOC-NLD-CUST-E": self._foundation_anchor(
                dataset, "FND-LOC-CUST-E", "fleetone.location"
            ),
        }
        for key, code, name, location_type, flags in self.LOCATIONS:
            existing = shared.get(key)
            if existing:
                partner = partners["CUSTOMER-EAST"] if key == "LOC-NLD-CUST-E" else False
                self._assert_shared_location(
                    existing, company, code, name, location_type, partner=partner
                )
                self._register_reference(
                    dataset, existing, key, "enterprise.location", "master.locations"
                )
                result[key] = existing
                continue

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
            self._register_demo_record(dataset, rec, key, "enterprise.location", "master.locations", priority=300)
            result[key] = rec
            created += 1

        company.write({
            "fleetone_default_location_id": result["LOC-NLD-YARD"].id,
            "fleetone_default_class_id": refs["class"].id,
            "fleetone_default_unit_status_id": refs["status"].id,
            "fleetone_default_department_id": refs["department"].id,
            "fleetone_default_pm_group_id": refs["pm_group"].id,
            "fleetone_default_cost_code_id": refs["cost"].id,
        })
        return result, created


    @api.model
    def _generate_vehicle_models(self, dataset):
        created = 0
        brand = self._foundation_anchor(
            dataset, "FND-VEHICLE-BRAND", "fleet.vehicle.model.brand"
        )
        if brand:
            if brand.name != "DemoMotors":
                raise ValidationError(_("Reusable DemoMotors brand identity drifted."))
            self._register_reference(
                dataset, brand, "BRAND-DEMOMOTORS", "enterprise.vehicle.brand",
                "master.vehicle_models",
            )
        else:
            brand = self.env["fleet.vehicle.model.brand"].create({"name": "DemoMotors"})
            self._register_demo_record(dataset, brand, "BRAND-DEMOMOTORS", "enterprise.vehicle.brand",
                           "master.vehicle_models", priority=400)
            created += 1

        shared_model = self._foundation_anchor(
            dataset, "FND-VEHICLE-MODEL-A", "fleet.vehicle.model"
        )
        result = {}
        for name in ("Hauler 300", "Hauler 420", "Tanker 250", "Cargo 220"):
            key = "MODEL-" + name.upper().replace(" ", "-").replace(".", "")
            if name == "Hauler 300" and shared_model:
                if shared_model.name != name or shared_model.brand_id != brand:
                    raise ValidationError(_("Reusable Hauler 300 model identity drifted."))
                self._register_reference(
                    dataset, shared_model, key, "enterprise.vehicle.model",
                    "master.vehicle_models",
                )
                result[name] = shared_model
                continue
            model = self.env["fleet.vehicle.model"].create({"name": name, "brand_id": brand.id})
            self._register_demo_record(dataset, model, key, "enterprise.vehicle.model",
                           "master.vehicle_models", priority=410)
            result[name] = model
            created += 1
        return result, created


    @api.model
    def _generate_people(self, dataset, clock, company, refs, locations):
        people = {}
        created = 0
        safety = self.env["fleetone.demo.safety"]
        shared_a = False
        if dataset.foundation_id:
            shared_a = self._assert_shared_driver_a(
                dataset, company, refs, locations
            )

        for letter, name, email in self.PEOPLE:
            safety.assert_safe_email(email)
            if letter == "A" and shared_a:
                self._register_reference(
                    dataset, shared_a["partner"], "PARTNER-DRV-A",
                    "enterprise.partner", "master.people",
                )
                self._register_reference(
                    dataset, shared_a["employee"], "EMP-DRV-A",
                    "enterprise.employee", "master.people",
                )
                self._register_reference(
                    dataset, shared_a["driver"], "DRV-A",
                    "enterprise.driver", "master.people",
                )
                self._register_reference(
                    dataset, shared_a["history"], "DRVHIST-A",
                    "enterprise.driver.activation", "master.people",
                )
                people[letter] = shared_a
                continue

            partner = self.env["res.partner"].create({
                "name": name, "is_company": False, "email": email,
                "company_id": company.id, "country_id": refs["country"].id,
            })
            self._register_demo_record(
                dataset, partner, "PARTNER-DRV-"+letter, "enterprise.partner",
                "master.people", priority=500
            )
            employee = self.env["hr.employee"].create({
                "name": name, "company_id": company.id, "work_email": email,
            })
            self._register_demo_record(
                dataset, employee, "EMP-DRV-"+letter, "enterprise.employee",
                "master.people", priority=500
            )
            driver = self.env["fleetone.driver"].create({
                "company_id": company.id, "name": name, "code": "NLD-DRV-"+letter,
                "state": "draft", "driver_type": "employee",
                "partner_id": partner.id, "employee_id": employee.id,
                "department_id": refs["department"].id,
                "home_location_id": locations["LOC-NLD-YARD"].id,
                "is_driver": True, "is_mechanic": False,
                "date_hired": clock.date_offset(-180 - (ord(letter)-65)*20),
            })
            self._register_demo_record(
                dataset, driver, "DRV-"+letter, "enterprise.driver",
                "master.people", priority=510
            )
            before = driver.status_history_ids
            driver.action_activate()
            history = driver.status_history_ids - before
            if len(history) != 1:
                raise ValidationError(
                    _("Driver activation side-effect could not be attributed exactly.")
                )
            self._register_demo_record(
                dataset, history, "DRVHIST-"+letter, "enterprise.driver.activation",
                "master.people", ownership_type="side_effect_owned",
                strategy="RESET_UNSUPPORTED", priority=515,
            )
            people[letter] = {
                "partner": partner,
                "employee": employee,
                "driver": driver,
                "history": history,
            }
            created += 4
        return people, created


    @api.model
    def _generate_heroes(self, dataset, clock, company, refs, locations,
                         partners, models_by_name):
        heroes = {}
        created = 0
        shared_a = False
        if dataset.foundation_id:
            shared_a = self._assert_shared_hero_a(
                dataset, company, refs, locations, partners, models_by_name
            )

        for letter, unit, plate, model_name, story in self.HEROES:
            if letter == "A" and shared_a:
                self._register_reference(
                    dataset, shared_a, "HERO-A", "enterprise.vehicle",
                    "master.hero_units",
                )
                heroes[letter] = shared_a
                continue

            customer = (
                partners["CUSTOMER-EAST"]
                if letter in ("A", "C", "E")
                else partners["CUSTOMER-WEST"]
            )
            vehicle = self.env["fleet.vehicle"].with_context(
                fleetone_vehicle_master_action=True
            ).create({
                "company_id": company.id,
                "fleetone_unit_id": unit,
                "license_plate": plate,
                "model_id": models_by_name[model_name].id,
                "fleetone_unit_type": "vehicle",
                "fleetone_class_id": refs["class"].id,
                "fleetone_status_id": refs["status"].id,
                "fleetone_department_id": refs["department"].id,
                "fleetone_location_id": locations["LOC-NLD-YARD"].id,
                "fleetone_customer_id": customer.id,
                "fleetone_pm_group_id": refs["pm_group"].id,
                "fleetone_vehicle_condition_id": refs["condition"].id,
                "fleetone_in_service_date": clock.date_offset(
                    -365 - (ord(letter)-65)*30
                ),
                "fleetone_vehicle_lifecycle_state": "draft",
            })
            self._register_demo_record(
                dataset, vehicle, "HERO-"+letter, "enterprise.vehicle",
                "master.hero_units", priority=600
            )
            vehicle.action_fleetone_put_in_service()
            heroes[letter] = vehicle
            created += 1
        return heroes, created

    @api.model
    def _generate_people_and_heroes(self, dataset, clock, company, refs, locations,
                                    partners, models_by_name):
        """Backward-compatible aggregate implemented through the same bounded stages."""
        people, _created_people = self._generate_people(
            dataset, clock, company, refs, locations
        )
        heroes, _created_heroes = self._generate_heroes(
            dataset, clock, company, refs, locations, partners, models_by_name
        )
        return people, heroes

    @api.model
    def _active_step_rows(self, dataset, step):
        return self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("generation_step", "=", step),
            ("registry_state", "=", "active"),
        ])

    @api.model
    def _assert_stage_empty_or_complete(self, dataset, step, expected):
        rows = self._active_step_rows(dataset, step)
        if not rows:
            return False
        if len(rows) != expected:
            raise ValidationError(
                _("Enterprise stage %(step)s is PARTIAL: expected %(expected)s active registry rows, found %(found)s.",
                  step=step, expected=expected, found=len(rows))
            )
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in rows:
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter or adapter.get("model_name") != row.model_name:
                raise ValidationError(_("Enterprise stage identity binding drift: %s") % row.logical_demo_key)
            if not adapters._fleetone_demo_phase25_rebind_probe(row):
                raise ValidationError(_("Enterprise stage target is missing: %s") % row.logical_demo_key)
        return True

    @api.model
    def _registry_target(self, dataset, logical_key, model_name):
        row = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("logical_demo_key", "=", logical_key),
            ("registry_state", "=", "active"),
        ])
        if len(row) != 1:
            raise ValidationError(
                _("Enterprise logical key %(key)s is not bound exactly once.", key=logical_key)
            )
        if row.model_name != model_name:
            raise ValidationError(
                _("Enterprise logical key %(key)s expected %(expected)s but is bound to %(actual)s.",
                  key=logical_key, expected=model_name, actual=row.model_name)
            )
        record = self.env[model_name].browse(row.record_id).exists()
        if not record:
            raise ValidationError(_("Enterprise logical target is missing: %s") % logical_key)
        return record

    @api.model
    def _resolve_company(self, dataset):
        return self._registry_target(dataset, "COMPANY-NLD", "res.company")

    @api.model
    def _resolve_partners(self, dataset):
        return {
            key: self._registry_target(dataset, key, "res.partner")
            for key, name, email, kind in self.PARTNERS
        }

    @api.model
    def _resolve_locations(self, dataset):
        return {
            key: self._registry_target(dataset, key, "fleetone.location")
            for key, code, name, location_type, flags in self.LOCATIONS
        }

    @api.model
    def _resolve_vehicle_models(self, dataset):
        result = {}
        for name in ("Hauler 300", "Hauler 420", "Tanker 250", "Cargo 220"):
            key = "MODEL-" + name.upper().replace(" ", "-").replace(".", "")
            result[name] = self._registry_target(dataset, key, "fleet.vehicle.model")
        return result

    @api.model
    def _resolve_people(self, dataset):
        result = {}
        for letter, name, email in self.PEOPLE:
            result[letter] = {
                "partner": self._registry_target(dataset, "PARTNER-DRV-"+letter, "res.partner"),
                "employee": self._registry_target(dataset, "EMP-DRV-"+letter, "hr.employee"),
                "driver": self._registry_target(dataset, "DRV-"+letter, "fleetone.driver"),
                "history": self._registry_target(
                    dataset, "DRVHIST-"+letter, "fleetone.driver.status.history"
                ),
            }
        return result

    @api.model
    def _resolve_heroes(self, dataset):
        return {
            letter: self._registry_target(dataset, "HERO-"+letter, "fleet.vehicle")
            for letter, unit, plate, model_name, story in self.HEROES
        }

    @api.model
    def _scoped_stage_service(self, dataset, company, clock):
        scope = self.env["fleetone.demo.company.scope"].activate_for_generation(company)
        return (
            self.with_env(scope.env),
            dataset.with_env(scope.env),
            clock.with_env(scope.env),
            company.with_env(scope.env),
        )

    @api.model
    def generate_enterprise_stage(self, dataset, clock, stage):
        """Execute one deterministic enterprise master stage.

        Existing complete stages are adopted. Partial stages fail closed and are
        never blindly replayed.
        """
        dataset.ensure_one()
        if dataset.profile == "quick":
            raise ValidationError(_("Enterprise stages are not used by Quick."))

        refs = self._source_refs()
        if stage == "company":
            if self._assert_stage_empty_or_complete(dataset, "master.company", 1):
                return {"created": 0, "company": self._resolve_company(dataset)}
            company, created, reconciled = self._generate_company(dataset, refs)
            return {
                "created": created,
                "reconciled": reconciled,
                "company": company,
            }

        company = self._resolve_company(dataset)
        service, dataset, clock, company = self._scoped_stage_service(dataset, company, clock)
        refs = {key: record.with_env(service.env) for key, record in refs.items()}

        if stage == "partners":
            if service._assert_stage_empty_or_complete(dataset, "master.partners", 8):
                return {"created": 0, "partners": service._resolve_partners(dataset)}
            partners, created = service._generate_partners(dataset, company, refs)
            return {"created": created, "partners": partners}

        if stage == "locations":
            if service._assert_stage_empty_or_complete(dataset, "master.locations", 7):
                return {"created": 0, "locations": service._resolve_locations(dataset)}
            partners = service._resolve_partners(dataset)
            locations, created = service._generate_locations(dataset, company, refs, partners)
            return {"created": created, "locations": locations}

        if stage == "vehicle_models":
            if service._assert_stage_empty_or_complete(dataset, "master.vehicle_models", 5):
                return {"created": 0, "vehicle_models": service._resolve_vehicle_models(dataset)}
            models_by_name, created = service._generate_vehicle_models(dataset)
            return {"created": created, "vehicle_models": models_by_name}

        if stage == "people":
            if service._assert_stage_empty_or_complete(dataset, "master.people", 24):
                return {"created": 0, "people": service._resolve_people(dataset)}
            locations = service._resolve_locations(dataset)
            people, created = service._generate_people(dataset, clock, company, refs, locations)
            return {"created": created, "people": people}

        if stage == "heroes":
            if service._assert_stage_empty_or_complete(dataset, "master.hero_units", 6):
                return {"created": 0, "heroes": service._resolve_heroes(dataset)}
            partners = service._resolve_partners(dataset)
            locations = service._resolve_locations(dataset)
            vehicle_models = service._resolve_vehicle_models(dataset)
            heroes, created = service._generate_heroes(
                dataset, clock, company, refs, locations, partners, vehicle_models
            )
            return {"created": created, "heroes": heroes}

        raise ValidationError(_("Unknown Enterprise bounded stage: %s") % stage)

    @api.model
    def generate_enterprise_baseline(self, dataset, clock):
        """Backward-compatible baseline orchestration over bounded stages."""
        if dataset.profile == "quick":
            raise ValidationError(_("Enterprise baseline is not used by Quick."))
        results = {}
        for stage in ("company", "partners", "locations", "vehicle_models", "people", "heroes"):
            results[stage] = self.generate_enterprise_stage(dataset, clock, stage)
        company = self._resolve_company(dataset)
        scope = self.env["fleetone.demo.company.scope"].activate_for_generation(company)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        return {
            "company": company.with_env(scope.env),
            "refs": {key: record.with_env(scope.env) for key, record in service._source_refs().items()},
            "partners": service._resolve_partners(dataset),
            "locations": service._resolve_locations(dataset),
            "people": service._resolve_people(dataset),
            "heroes": service._resolve_heroes(dataset),
            "profile": dataset.profile,
            "presentation_story": "PT Nusantara Logistics Demo / Hero Units A-F",
            "bounded_stage_results": results,
        }


