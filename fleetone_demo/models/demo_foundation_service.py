

# -*- coding: utf-8 -*-
"""Reusable Quick Foundation: stable company/driver/unit anchors retained across Reset/Rebuild."""
import hashlib, json
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from .demo_internal import internal_context

class FleetOneDemoFoundationService(models.AbstractModel):
    _name = "fleetone.demo.foundation.service"
    _description = "FleetOne Demo Reusable Foundation Service"
    FOUNDATION_CODE = "NLD-QUICK-FOUNDATION-V1"
    FOUNDATION_CONTRACT_VERSION = "2026.09.09.Foundation.2"
    CANONICAL_COMPANY_EMAIL = "office@example.invalid"
    LEGACY_COMPANY_EMAIL = "office@" + "nusantara-logistics.example.invalid"
    WORKSHOP_ANCHOR_CODE = "FND-LOC-WORKSHOP"
    WORKSHOP_LOCATION_CODE = "NLD-QWS"

    REFERENCES = (
        ("REF-COUNTRY-ID", "res.country", "base.id"),
        ("REF-CLASS-HD", "fleetone.class.code", "fleetone_base.fleetone_class_code_heavy_duty"),
        ("REF-STATUS-ACTIVE", "fleetone.unit.status", "fleetone_base.fleetone_unit_status_active"),
        ("REF-DEPT-OPS", "fleetone.department", "fleetone_base.fleetone_department_operations"),
        ("REF-PM-A", "fleetone.pm.group", "fleetone_base.fleetone_pm_group_a_service"),
        ("REF-COST-REPAIR", "fleetone.cost.code", "fleetone_base.fleetone_cost_code_repair"),
        ("REF-COND-GOOD", "fleetone.vehicle.condition", "fleetone_vehicle.vehicle_condition_good"),
    )

    @api.model
    def _record_fingerprint(self, record, logical_key):
        values = {"logical_key":logical_key,"model":record._name,"id":record.id,"display":record.display_name}
        for field in ("code","name","fleetone_unit_id","license_plate","state","company_id"):
            if field in record._fields:
                value = record[field]
                if getattr(value, "_name", None): value = value.id
                values[field] = value
        return hashlib.sha256(json.dumps(values,sort_keys=True,default=str).encode()).hexdigest()

    @api.model
    def _anchor(self, foundation, sequence, code, model_key, record, owner, note=""):
        Anchor = self.env["fleetone.demo.foundation.record"].with_context(_fleetone_demo_foundation_internal=True)
        return Anchor.create({
            "foundation_id":foundation.id,"anchor_sequence":sequence,"anchor_code":code,
            "anchor_type":"reference_only" if model_key == "foundation.reference" else "created_reusable",
            "model_key":model_key,"model_name":record._name,"record_id":record.id,
            "logical_anchor_key":code,"source_owner_addon":owner,
            "display_label":record.display_name,
            "identity_fingerprint":self._record_fingerprint(record,code),
            "state":"active","bootstrap_note":note,
        })

    @api.model
    def _literal_anchor_record(self, anchor):
        rid=anchor.record_id; name=anchor.model_name
        if name=="res.company": return self.env["res.company"].browse(rid)
        if name=="res.partner": return self.env["res.partner"].browse(rid)
        if name=="fleetone.location": return self.env["fleetone.location"].browse(rid)
        if name=="stock.warehouse": return self.env["stock.warehouse"].browse(rid)
        if name=="fleet.vehicle.model.brand": return self.env["fleet.vehicle.model.brand"].browse(rid)
        if name=="fleet.vehicle.model": return self.env["fleet.vehicle.model"].browse(rid)
        if name=="hr.employee": return self.env["hr.employee"].browse(rid)
        if name=="fleetone.driver": return self.env["fleetone.driver"].browse(rid)
        if name=="fleetone.driver.status.history": return self.env["fleetone.driver.status.history"].browse(rid)
        if name=="fleet.vehicle": return self.env["fleet.vehicle"].browse(rid)
        if name=="res.country": return self.env["res.country"].browse(rid)
        if name=="fleetone.class.code": return self.env["fleetone.class.code"].browse(rid)
        if name=="fleetone.unit.status": return self.env["fleetone.unit.status"].browse(rid)
        if name=="fleetone.department": return self.env["fleetone.department"].browse(rid)
        if name=="fleetone.pm.group": return self.env["fleetone.pm.group"].browse(rid)
        if name=="fleetone.cost.code": return self.env["fleetone.cost.code"].browse(rid)
        if name=="fleetone.vehicle.condition": return self.env["fleetone.vehicle.condition"].browse(rid)
        raise ValidationError(_("Unsupported Foundation anchor model: %s") % name)

    @api.model
    def reconcile_legacy_company_contract(self, foundation):
        """Boundedly reconcile the one runtime-proven legacy Demo Company email.

        The reusable Foundation is retained across Quick Reset/Rebuild, so source
        upgrades do not recreate its Company.  A Company created by the historical
        19.0.3.0.4 payload can therefore still carry the old subdomain address even
        after newer source uses the reserved exact ``@example.invalid`` host.

        Reconciliation is deliberately provenance-gated: only the canonical
        Foundation Company anchor, with the known historical value and otherwise
        intact deterministic identity, may be changed.  Unknown drift is blocked.
        """
        foundation.ensure_one()
        if foundation.code != self.FOUNDATION_CODE or foundation.state != "ready":
            raise ValidationError(_("Legacy Demo Company reconciliation requires the canonical Ready Foundation."))

        company_rows = foundation.record_ids.filtered(
            lambda row: row.logical_anchor_key == "FND-COMPANY"
        )
        if len(company_rows) != 1:
            raise ValidationError(_("Reusable Foundation must contain exactly one FND-COMPANY anchor."))

        company = self._literal_anchor_record(company_rows).exists()
        if (
            not company
            or company._name != "res.company"
            or company != foundation.company_id
        ):
            raise ValidationError(_("Reusable Foundation Company provenance is inconsistent."))

        refs = self._resolve_refs()
        if (
            company.name != "PT Nusantara Logistics Demo"
            or (company.phone or "") != "000-DEMO-NLD-100"
            or company.country_id != refs["REF-COUNTRY-ID"]
        ):
            raise ValidationError(
                _("Reusable Demo Company identity drift prevents bounded legacy reconciliation.")
            )

        current_email = (company.email or "").strip().lower()
        if current_email == self.CANONICAL_COMPANY_EMAIL:
            self.env["fleetone.demo.safety"].assert_safe_email(company.email)
            return 0

        if current_email != self.LEGACY_COMPANY_EMAIL:
            raise ValidationError(
                _(
                    "Reusable Demo Company email drift is not the recognized legacy contract; "
                    "automatic reconciliation is refused."
                )
            )

        self.env["fleetone.demo.safety"].assert_safe_email(self.CANONICAL_COMPANY_EMAIL)
        company.write({"email": self.CANONICAL_COMPANY_EMAIL})
        if (company.email or "").strip().lower() != self.CANONICAL_COMPANY_EMAIL:
            raise ValidationError(_("Reusable Demo Company legacy email reconciliation did not persist."))

        return 1

    @api.model
    def _resolve_refs(self):
        result={}
        for key,model_name,xmlid in self.REFERENCES:
            rec=self.env.ref(xmlid,raise_if_not_found=False)
            if not rec or rec._name != model_name:
                raise ValidationError(_("Foundation source reference missing/incompatible: %s") % xmlid)
            result[key]=rec
        return result

    @api.model
    def _ensure_standard_stock_warehouse(self, company):
        """Create the Demo Company's canonical Odoo Stock warehouse via the owner API.

        Odoo 19 does not create a warehouse for every newly-created company.  Quick
        needs Stock locations and picking types, but these are standard Stock-owned
        side effects and must be produced by ``stock.warehouse.create()`` rather than
        fabricated by FleetOne Demo.  The resulting warehouse belongs to the reusable
        Foundation and therefore survives Quick Reset/Rebuild.
        """
        company.ensure_one()
        Warehouse = self.env["stock.warehouse"].with_context(active_test=False)
        warehouses = Warehouse.search([("company_id", "=", company.id)])
        if len(warehouses) > 1:
            raise ValidationError(
                _("Demo Company has multiple Stock warehouses before Foundation bootstrap; deterministic Quick setup is refused.")
            )
        warehouse = warehouses[:1]
        if not warehouse:
            warehouse = self.env["stock.warehouse"].create({
                "name": "NLD Main Parts & Operations Warehouse",
                "code": "NLDQ",
                "company_id": company.id,
                "partner_id": company.partner_id.id,
            })
        if not warehouse.active:
            raise ValidationError(_("Demo Foundation Stock warehouse must be active."))
        self._validate_standard_stock_warehouse(warehouse, company)
        return warehouse

    @api.model
    def _validate_standard_stock_warehouse(self, warehouse, company):
        warehouse.ensure_one(); company.ensure_one()
        if warehouse.company_id != company:
            raise ValidationError(_("Demo Foundation Stock warehouse belongs to the wrong company."))
        required = (
            ("view_location_id", _("View Location")),
            ("lot_stock_id", _("Stock Location")),
            ("in_type_id", _("Receipts Operation Type")),
            ("int_type_id", _("Internal Transfer Operation Type")),
            ("out_type_id", _("Delivery Operation Type")),
        )
        missing = [label for field_name, label in required if not warehouse[field_name]]
        if missing:
            raise ValidationError(
                _("Demo Foundation Stock warehouse is incomplete: %s") % ", ".join(missing)
            )
        return True

    @api.model
    def _validate_quick_workshop_location(self, location, company):
        """Validate the retained Quick Workshop location against owner semantics."""
        location.ensure_one(); company.ensure_one()
        if location._name != "fleetone.location":
            raise ValidationError(_("Quick Workshop Foundation anchor must be a FleetOne Location."))
        if location.company_id != company:
            raise ValidationError(_("Quick Workshop Foundation location must belong to the Demo Company."))
        if location.code != self.WORKSHOP_LOCATION_CODE:
            raise ValidationError(_("Quick Workshop Foundation location code drifted from %s.") % self.WORKSHOP_LOCATION_CODE)
        if not location.active or location.location_type != "workshop" or not location.is_workshop:
            raise ValidationError(_("Quick Workshop Foundation location must remain an active Workshop location."))
        return True

    @api.model
    def _ensure_quick_workshop_anchor(self, foundation, preferred_record=False, allow_create=True):
        """Ensure the non-deletable Workshop master is retained by the reusable Foundation.

        ``fleetone.location`` has no owner unlink grant in the current FleetOne Base
        security contract, so it can never truthfully be a Quick ``DIRECT_RESETTABLE``
        root.  The reusable Foundation is the canonical home for such stable master
        configuration, exactly like the Yard and Customer Site anchors.
        """
        foundation.ensure_one()
        company = foundation.company_id
        if not company:
            raise ValidationError(_("Reusable Demo Foundation has no Demo Company binding."))
        existing = foundation.record_ids.filtered(
            lambda row: row.logical_anchor_key == self.WORKSHOP_ANCHOR_CODE
        )
        if len(existing) > 1:
            raise ValidationError(_("Quick Workshop Foundation anchor is duplicated."))
        if existing:
            record = self._literal_anchor_record(existing).exists()
            if not record:
                raise ValidationError(_("Quick Workshop Foundation anchor target is missing."))
            self._validate_quick_workshop_location(record, company)
            return record

        record = preferred_record.exists() if preferred_record else self.env["fleetone.location"]
        if record:
            record.ensure_one()
            self._validate_quick_workshop_location(record, company)
        else:
            matches = self.env["fleetone.location"].with_context(active_test=False).search([
                ("company_id", "=", company.id),
                ("code", "=", self.WORKSHOP_LOCATION_CODE),
            ])
            if len(matches) > 1:
                raise ValidationError(_("Multiple NLD-QWS FleetOne Locations exist; deterministic Foundation adoption is refused."))
            record = matches[:1]
            if record:
                self._validate_quick_workshop_location(record, company)
            elif allow_create:
                # Normal runtime owner API; no sudo/private-token bypass.
                record = self.env["fleetone.location"].create({
                    "company_id": company.id,
                    "code": self.WORKSHOP_LOCATION_CODE,
                    "name": "NLD Quick Workshop",
                    "location_type": "workshop",
                    "active": True,
                    "is_workshop": True,
                    "is_trip_destination": True,
                })
                self._validate_quick_workshop_location(record, company)
            else:
                return self.env["fleetone.location"]

        self._anchor(
            foundation, 45, self.WORKSHOP_ANCHOR_CODE, "foundation.location",
            record, "fleetone_base",
            "Retained Quick Workshop master; FleetOne Location is intentionally non-deletable by owner ACL.",
        )
        foundation.with_context(_fleetone_demo_foundation_internal=True).write({
            "baseline_fingerprint": self._baseline_fingerprint(foundation),
            "readiness_summary": (
                "Reusable Quick Foundation ready; Driver/Unit/Workshop anchors are retained across Reset/Rebuild."
            ),
        })
        return record

    @api.model
    def migrate_v30_workshop_anchor(self):
        """Adopt the v29 Workshop Location into Foundation and reclassify registry truth.

        Upgrade migration changes only FleetOne Demo control/ownership evidence.  It
        never deletes or mutates the FleetOne Location business record.  The exact
        pre-v30 registry target is reused as the new Foundation anchor, preserving
        the existing generated Quick Dataset so users can continue with Validate →
        Reset Preview → Reset → Rebuild after upgrading v30.
        """
        Foundation = self.env["fleetone.demo.foundation"]
        Registry = self.env["fleetone.demo.record"]
        foundations = Foundation.search([("code", "=", self.FOUNDATION_CODE)])
        for foundation in foundations:
            legacy_rows = Registry.search([
                ("logical_demo_key", "=", "QUICK/MASTER/WORKSHOP-LOCATION"),
                ("model_name", "=", "fleetone.location"),
            ])
            legacy_rows = legacy_rows.filtered(
                lambda row: row.dataset_id.foundation_id == foundation
                or (row.dataset_id.demo_company_id and row.dataset_id.demo_company_id == foundation.company_id)
            )
            preferred = self.env["fleetone.location"]
            if legacy_rows:
                target_ids = set(legacy_rows.mapped("record_id"))
                if len(target_ids) != 1:
                    raise ValidationError(_("v30 Workshop migration found multiple legacy Workshop targets for one Foundation."))
                preferred = self.env["fleetone.location"].browse(next(iter(target_ids))).exists()
                if not preferred:
                    raise ValidationError(_("v30 Workshop migration legacy FleetOne Location target is missing."))

            workshop = self._ensure_quick_workshop_anchor(
                foundation, preferred_record=preferred, allow_create=False
            )
            if not workshop:
                # Existing Foundation without generated v29 payload: runtime bootstrap
                # will create the anchor via the normal owner API under the operator.
                continue

            for row in legacy_rows:
                if row.record_id != workshop.id:
                    raise ValidationError(_("v30 Workshop migration registry target does not match Foundation target."))
                conflict = Registry.search([
                    ("dataset_id", "=", row.dataset_id.id),
                    ("logical_demo_key", "=", "FOUNDATION/" + self.WORKSHOP_ANCHOR_CODE),
                    ("id", "!=", row.id),
                ], limit=1)
                if conflict:
                    raise ValidationError(_("v30 Workshop migration found a duplicate Foundation reference slot."))
                row.with_context(**internal_context()).write({
                    "company_id": workshop.company_id.id,
                    "model_key": "foundation.reference",
                    "model_name": "fleetone.location",
                    "record_id": workshop.id,
                    "logical_demo_key": "FOUNDATION/" + self.WORKSHOP_ANCHOR_CODE,
                    "generation_step": "foundation.bind",
                    "ownership_type": "reference_only",
                    "delete_strategy": "REFERENCE_ONLY",
                    "delete_priority": 0,
                    "display_label": workshop.display_name,
                    "parent_logical_key": False,
                    "provenance_model_key": False,
                    "provenance_record_id": False,
                    "registry_state": "active",
                    "reset_result": "v30_foundation_adopted",
                    "reset_note": (
                        "Migrated from v29 created-owned Workshop Location to retained Foundation reference; "
                        "business record was not deleted or security-bypassed."
                    ),
                    "binding_revision": row.binding_revision + 1,
                })
            foundation.with_context(_fleetone_demo_foundation_internal=True).write({
                "baseline_fingerprint": self._baseline_fingerprint(foundation),
            })
        return True


    @api.model
    def bootstrap_for_dataset(self, dataset, clock):
        """Controlled shared Foundation bootstrap for Quick and Enterprise datasets.

        Enterprise is allowed to establish/adopt the same canonical fictional Foundation
        before downstream bounded producers run. This does not create a second dataset or
        an alternate generator; ownership remains with the reusable Foundation.
        """
        dataset.ensure_one()
        if dataset.profile == "quick":
            return self.bootstrap_for_quick(dataset, clock)
        return self.with_context(_fleetone_demo_enterprise_foundation_bootstrap=True).bootstrap_for_quick(dataset, clock)

    @api.model
    def bootstrap_for_quick(self, dataset, clock):
        dataset.ensure_one()
        if dataset.profile != "quick" and not self.env.context.get("_fleetone_demo_enterprise_foundation_bootstrap"):
            raise ValidationError(_("Reusable Foundation bootstrap is limited to Quick or the controlled Enterprise bootstrap path."))
        Foundation=self.env["fleetone.demo.foundation"]
        foundation=Foundation.search([("code","=",self.FOUNDATION_CODE)],limit=1)
        if foundation:
            if not foundation.company_id:
                raise ValidationError(_("Reusable Demo Foundation has no Demo Company binding."))
            scope = self.env["fleetone.demo.company.scope"].activate_for_generation(
                foundation.company_id
            )
            service = self.with_env(scope.env)
            scoped_foundation = foundation.with_env(scope.env)
            scoped_dataset = dataset.with_env(scope.env)
            service._ensure_quick_workshop_anchor(scoped_foundation)
            service.validate_foundation(scoped_foundation)
            service.bind_dataset_references(scoped_dataset, scoped_foundation)
            return scoped_foundation
        foundation=Foundation.with_context(_fleetone_demo_foundation_internal=True).create({
            "name":"PT Nusantara Logistics Demo — Quick Reusable Foundation",
            "code":self.FOUNDATION_CODE,"state":"bootstrapping",
            "source_contract_version":dataset.source_contract_version,
            "generator_version":dataset.generator_version,
            "bootstrap_started_at":fields.Datetime.now(),"bootstrap_by_id":self.env.user.id,
        })
        refs=self._resolve_refs(); country=refs["REF-COUNTRY-ID"]
        company=self.env["fleetone.demo.safety"].create_demo_company({
            "name":"PT Nusantara Logistics Demo",
            "email":"office@example.invalid",
            "phone":"000-DEMO-NLD-100","street":"Jalan Armada Demo No. 100, Kawasan Operasi Fiktif",
            "city":"Surabaya","country_id":country.id,
            # Quick smoke must not silently inherit Fuel/Fluid company-level meter requirements.
            # Full/Training scenarios may still require canonical meter evidence explicitly.
            "fleetone_fuel_require_meter":False,
            "fleetone_fluid_require_meter":False,
        })
        scope = self.env["fleetone.demo.company.scope"].activate_for_generation(company)
        service = self.with_env(scope.env)
        dataset = dataset.with_env(scope.env)
        clock = clock.with_env(scope.env)
        foundation = foundation.with_env(scope.env)
        company = company.with_env(scope.env)
        refs = {key: record.with_env(scope.env) for key, record in refs.items()}
        country = refs["REF-COUNTRY-ID"]
        warehouse = service._ensure_standard_stock_warehouse(company)
        safety = service.env["fleetone.demo.safety"]
        safety.assert_safe_email("operations-east@example.invalid")
        safety.assert_safe_email("bima.driver@example.invalid")
        customer=service.env["res.partner"].create({
            "name":"PT Ritel Timur Demo","is_company":True,"customer_rank":1,
            "email":"operations-east@example.invalid","company_id":company.id,"country_id":country.id,
            "fleetone_is_fleet_partner":True,"fleetone_is_fleet_customer":True,
        })
        yard=service.env["fleetone.location"].create({
            "company_id":company.id,"code":"NLD-YARD","name":"NLD Main Yard & Fleet Pool",
            "location_type":"yard","street":"Jalan Pool Demo No. 10","city":"Surabaya",
            "country_id":country.id,"active":True,"is_default":True,"is_trip_origin":True,"is_trip_destination":True,
        })
        custloc=service.env["fleetone.location"].create({
            "company_id":company.id,"code":"NLD-CUST-E","name":"NLD East Customer Job Site",
            "location_type":"customer_site","street":"Jalan Customer Timur Demo No. 51","city":"Surabaya",
            "country_id":country.id,"active":True,"is_trip_destination":True,"partner_id":customer.id,
        })
        workshop=service.env["fleetone.location"].create({
            "company_id":company.id,"code":service.WORKSHOP_LOCATION_CODE,"name":"NLD Quick Workshop",
            "location_type":"workshop","active":True,"is_workshop":True,"is_trip_destination":True,
        })
        service._validate_quick_workshop_location(workshop, company)
        company.write({
            "fleetone_default_location_id":yard.id,"fleetone_default_class_id":refs["REF-CLASS-HD"].id,
            "fleetone_default_unit_status_id":refs["REF-STATUS-ACTIVE"].id,"fleetone_default_department_id":refs["REF-DEPT-OPS"].id,
            "fleetone_default_pm_group_id":refs["REF-PM-A"].id,"fleetone_default_cost_code_id":refs["REF-COST-REPAIR"].id,
        })
        brand=service.env["fleet.vehicle.model.brand"].create({"name":"DemoMotors"})
        model=service.env["fleet.vehicle.model"].create({"name":"Hauler 300","brand_id":brand.id})
        partner=service.env["res.partner"].create({
            "name":"Bima Pratama Demo","is_company":False,"email":"bima.driver@example.invalid",
            "company_id":company.id,"country_id":country.id,
        })
        employee=service.env["hr.employee"].create({"name":"Bima Pratama Demo","company_id":company.id,"work_email":"bima.driver@example.invalid"})
        driver=service.env["fleetone.driver"].create({
            "company_id":company.id,"name":"Bima Pratama Demo","code":"NLD-DRV-A","state":"draft","driver_type":"employee",
            "partner_id":partner.id,"employee_id":employee.id,"department_id":refs["REF-DEPT-OPS"].id,
            "home_location_id":yard.id,"is_driver":True,"is_mechanic":False,"date_hired":clock.date_offset(-180),
        })
        before=driver.status_history_ids
        driver.action_activate()
        activation=driver.status_history_ids-before
        if len(activation)!=1:
            raise ValidationError(_("Foundation Driver activation side-effect could not be attributed exactly."))
        vehicle=service.env["fleet.vehicle"].with_context(fleetone_vehicle_master_action=True).create({
            "company_id":company.id,"fleetone_unit_id":"NLD-A001","license_plate":"DEMO-A001","model_id":model.id,
            "fleetone_unit_type":"vehicle","fleetone_class_id":refs["REF-CLASS-HD"].id,"fleetone_status_id":refs["REF-STATUS-ACTIVE"].id,
            "fleetone_department_id":refs["REF-DEPT-OPS"].id,"fleetone_location_id":yard.id,"fleetone_customer_id":customer.id,
            "fleetone_pm_group_id":refs["REF-PM-A"].id,"fleetone_vehicle_condition_id":refs["REF-COND-GOOD"].id,
            "fleetone_in_service_date":clock.date_offset(-365),"fleetone_vehicle_lifecycle_state":"draft",
        })
        vehicle.action_fleetone_put_in_service()
        anchors=[
            (10,"FND-COMPANY","foundation.company",company,"base"),
            (15,"FND-STOCK-WAREHOUSE","foundation.stock.warehouse",warehouse,"stock",
             "Canonical Odoo Stock warehouse created by stock.warehouse owner API; retained across Quick Reset/Rebuild."),
            (20,"FND-CUSTOMER-EAST","foundation.customer",customer,"contacts"),
            (30,"FND-LOC-YARD","foundation.location",yard,"fleetone_base"),(40,"FND-LOC-CUST-E","foundation.location",custloc,"fleetone_base"),
            (45,service.WORKSHOP_ANCHOR_CODE,"foundation.location",workshop,"fleetone_base",
             "Retained Quick Workshop master; FleetOne Location is intentionally non-deletable by owner ACL."),
            (50,"FND-VEHICLE-BRAND","foundation.vehicle.brand",brand,"fleet"),(60,"FND-VEHICLE-MODEL-A","foundation.vehicle.model",model,"fleet"),
            (70,"FND-DRIVER-PARTNER-A","foundation.driver.partner",partner,"contacts"),(80,"FND-DRIVER-EMPLOYEE-A","foundation.driver.employee",employee,"hr"),
            (90,"FND-DRIVER-A","foundation.driver",driver,"fleetone_driver"),(100,"FND-DRIVER-ACTIVATION-A","foundation.driver.activation",activation,"fleetone_driver"),
            (110,"FND-HERO-A","foundation.vehicle",vehicle,"fleetone_vehicle"),
        ]
        for args in anchors: service._anchor(foundation,*args)
        seq=200
        for key,rec in refs.items():
            service._anchor(foundation,seq,key,"foundation.reference",rec,rec._name.split('.')[0],"Installed source reference; reference-only.")
            seq+=10
        fingerprint=service._baseline_fingerprint(foundation)
        foundation.with_context(_fleetone_demo_foundation_internal=True).write({
            "company_id":company.id,"state":"ready","bootstrap_finished_at":fields.Datetime.now(),
            "baseline_fingerprint":fingerprint,"readiness_summary":"Reusable Quick Foundation ready; Driver/Unit/Workshop anchors are retained across Reset/Rebuild.",
        })
        service.bind_dataset_references(dataset,foundation)
        return foundation

    @api.model
    def _baseline_fingerprint(self, foundation):
        rows=foundation.record_ids.sorted(lambda r:(r.anchor_sequence,r.logical_anchor_key))
        raw="|".join(f"{r.logical_anchor_key}:{r.model_name}:{r.record_id}:{r.identity_fingerprint}" for r in rows)
        return hashlib.sha256(raw.encode()).hexdigest()

    @api.model
    def validate_foundation(self, foundation):
        foundation.ensure_one()
        if foundation.state != "ready": raise ValidationError(_("Demo Foundation is not Ready."))
        if foundation.company_id.fleetone_fuel_require_meter:
            raise ValidationError(_("Reusable Quick Foundation requires company-level Fuel meter evidence to remain disabled; Quick controls meter policy through its Demo Fuel Type."))
        if foundation.company_id.fleetone_fluid_require_meter:
            raise ValidationError(_("Reusable Quick Foundation requires company-level Fluid meter evidence to remain disabled; Quick controls meter policy through its Demo Fluid Type."))
        for anchor in foundation.record_ids:
            rec=self._literal_anchor_record(anchor).exists()
            if not rec: raise ValidationError(_("Foundation anchor missing: %s") % anchor.logical_anchor_key)
            if anchor.logical_anchor_key == "FND-STOCK-WAREHOUSE":
                self._validate_standard_stock_warehouse(rec, foundation.company_id)
            if self._record_fingerprint(rec,anchor.logical_anchor_key) != anchor.identity_fingerprint:
                raise ValidationError(_("Foundation anchor identity changed: %s") % anchor.logical_anchor_key)
        if self._baseline_fingerprint(foundation) != foundation.baseline_fingerprint:
            raise ValidationError(_("Foundation baseline fingerprint changed."))
        foundation.with_context(_fleetone_demo_foundation_internal=True).write({"last_validated_at":fields.Datetime.now()})
        return True

    @api.model
    def bind_dataset_references(self, dataset, foundation):
        dataset.ensure_one(); foundation.ensure_one()
        registry=self.env["fleetone.demo.registry.service"]
        for anchor in foundation.record_ids:
            rec=self._literal_anchor_record(anchor).exists()
            if not rec: raise ValidationError(_("Cannot bind missing Foundation anchor: %s") % anchor.logical_anchor_key)
            registry.register_reference(dataset,rec,"FOUNDATION/"+anchor.logical_anchor_key,"foundation.bind",model_key="foundation.reference")
        dataset.with_context(**internal_context(),_fleetone_demo_operation_internal=True).write({
            "foundation_id":foundation.id,"demo_company_id":foundation.company_id.id,
        })
        return True

    @api.model
    def assert_dataset_binding(self, dataset):
        dataset.ensure_one()
        if not dataset.foundation_id: raise ValidationError(_("Dataset has no bound Foundation."))
        self.validate_foundation(dataset.foundation_id)
        rows=self.env["fleetone.demo.record"].search([("dataset_id","=",dataset.id),("ownership_type","=","reference_only")])
        expected={"FOUNDATION/"+r.logical_anchor_key for r in dataset.foundation_id.record_ids}
        actual={r.logical_demo_key for r in rows if r.registry_state=="active"}
        missing=expected-actual
        if missing: raise ValidationError(_("Dataset Foundation reference binding incomplete: %s") % ", ".join(sorted(missing)))
        return True


