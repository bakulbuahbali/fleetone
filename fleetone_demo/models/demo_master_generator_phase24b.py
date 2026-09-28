

# -*- coding: utf-8 -*-
"""Quick reset-safe supporting masters created after reusable Foundation binding."""
from odoo import api, models, _
from odoo.exceptions import ValidationError

class FleetOneDemoQuickMasterGenerator(models.AbstractModel):
    _name="fleetone.demo.quick.master.generator"
    _description="FleetOne Demo Quick Reset-Safe Master Supplement"
    CONTRACT_VERSION="2026.09.01.P24B-E1"

    # Exact reusable support-master identities consumed by Enterprise bounded
    # producers that intentionally reuse the proven Quick transaction payloads.
    # These are implementation prerequisites, not a second Enterprise dataset.
    ENTERPRISE_SUPPORT_MASTER_SPECS = (
        ("QUICK/MASTER/STOCK-LOC/A", "stock.location", "quick.stock.location"),
        ("QUICK/MASTER/STOCK-LOC/B", "stock.location", "quick.stock.location"),
        *tuple((f"QUICK/MASTER/PRODUCT/{i:02d}", "product.product", "quick.product") for i in range(1, 7)),
        *tuple((f"QUICK/MASTER/PART/{i:02d}", "fleetone.part", "quick.part") for i in range(1, 7)),
        ("QUICK/MASTER/FUEL-TYPE", "fleetone.fuel.type", "quick.fuel.type"),
        ("QUICK/MASTER/FLUID-TYPE", "fleetone.fluid.type", "quick.fluid.type"),
        ("QUICK/MASTER/TIRE-MANUFACTURER", "fleetone.tire.manufacturer", "quick.tire.manufacturer"),
        ("QUICK/MASTER/TIRE-DEFINITION", "fleetone.tire.definition", "quick.tire.definition"),
        ("QUICK/MASTER/TIRE-LOCATION", "fleetone.tire.location", "quick.tire.location"),
        ("QUICK/MASTER/PM-REPAIR-CODE", "fleetone.pm.repair.code", "quick.pm.repair.code"),
        ("QUICK/MASTER/TICKLER-CATEGORY", "fleetone.vehicle.tickler.category", "quick.tickler.category"),
        ("QUICK/MASTER/TOOL-CATEGORY", "fleetone.tool.category", "quick.tool.category"),
        ("QUICK/MASTER/VENDOR", "res.partner", "quick.vendor"),
    )

    @api.model
    def _adopt_complete_enterprise_support_master_set(self, dataset, foundation):
        """Adopt a complete prior support-master set as reference-only evidence.

        The reusable Foundation can be shared by multiple Demo Dataset records.  If
        another Dataset already owns the complete deterministic Quick support-master
        set for the same Demo Company, Enterprise must reuse those exact records
        rather than create duplicate company masters.  A partial or ambiguous set is
        fail-closed.
        """
        dataset.ensure_one(); foundation.ensure_one()
        company = foundation.company_id
        Registry = self.env["fleetone.demo.record"]
        resolved = {}
        present = 0
        missing = []
        for logical_key, model_name, model_key in self.ENTERPRISE_SUPPORT_MASTER_SPECS:
            rows = Registry.search([
                ("dataset_id", "!=", dataset.id),
                ("company_id", "=", company.id),
                ("logical_demo_key", "=", logical_key),
                ("registry_state", "=", "active"),
            ])
            targets = {}
            for row in rows:
                if row.model_name != model_name:
                    raise ValidationError(_(
                        "Reusable support-master model drift for %(key)s: expected %(expected)s, found %(actual)s.",
                        key=logical_key, expected=model_name, actual=row.model_name,
                    ))
                record = self.env[model_name].browse(row.record_id).exists()
                if record:
                    targets[(record._name, record.id)] = record
            if not targets:
                missing.append(logical_key)
                continue
            present += 1
            if len(targets) != 1:
                raise ValidationError(_(
                    "Reusable support-master identity is ambiguous for %(key)s: %(count)s active targets.",
                    key=logical_key, count=len(targets),
                ))
            resolved[logical_key] = (next(iter(targets.values())), model_key)

        if not present:
            return False
        if missing:
            raise ValidationError(_(
                "Reusable Enterprise support-master set is PARTIAL; refusing duplicate creation. Missing: %s"
            ) % ", ".join(missing))

        registry = self.env["fleetone.demo.registry.service"]
        for logical_key, _model_name, _model_key in self.ENTERPRISE_SUPPORT_MASTER_SPECS:
            record, model_key = resolved[logical_key]
            registry.register_reference(
                dataset, record, logical_key, "quick.master.supplement", model_key=model_key
            )
        return True

    @api.model
    def ensure_enterprise_support_master_supplement(self, dataset, clock, foundation):
        """Resolve or establish the complete reset-safe support-master contract.

        Quick keeps its explicit Journey 30 ownership.  Enterprise may consume the
        same bounded transaction payloads, so it needs the same 23 prerequisites.
        This method either resolves the current Dataset's complete set, adopts one
        complete prior set as reference-only, creates a new set only when no prior
        evidence exists, or blocks on partial state.
        """
        dataset.ensure_one(); foundation.ensure_one()
        if dataset.profile == "quick":
            raise ValidationError(_("Enterprise support-master bootstrap is not used by Quick."))

        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("generation_step", "=", "quick.master.supplement"),
            ("registry_state", "=", "active"),
        ])
        expected = len(self.ENTERPRISE_SUPPORT_MASTER_SPECS)
        if rows:
            if len(rows) != expected:
                raise ValidationError(_(
                    "Enterprise support-master set is PARTIAL: expected %(expected)s active rows, found %(found)s.",
                    expected=expected, found=len(rows),
                ))
            return self.resolve_quick_master_supplement(dataset, clock, foundation)

        if self._adopt_complete_enterprise_support_master_set(dataset, foundation):
            return self.resolve_quick_master_supplement(dataset, clock, foundation)

        return self.generate_quick_master_supplement(dataset, clock, foundation)

    @api.model
    def _reg(self,dataset,model_key,record,key,priority):
        return self.env["fleetone.demo.registry.service"].register_exact(
            dataset=dataset,model_key=model_key,record=record,logical_demo_key=key,
            generation_step="quick.master.supplement",ownership_type="created_owned",
            delete_strategy="DIRECT_RESETTABLE",delete_priority=priority)

    @api.model
    def generate_quick_master_supplement(self,dataset,clock,foundation):
        dataset.ensure_one(); foundation.ensure_one()
        company=foundation.company_id
        anchors={r.logical_anchor_key:self.env["fleetone.demo.foundation.service"]._literal_anchor_record(r) for r in foundation.record_ids}
        yard=anchors["FND-LOC-YARD"]; hero=anchors["FND-HERO-A"]
        warehouse=self.env["stock.warehouse"].search([("company_id","=",company.id)],limit=1)
        if not warehouse:
            raise ValidationError(_("Quick requires the standard Stock warehouse created for the Demo Company."))
        loc1=self.env["stock.location"].create({"name":"NLD Quick Parts A","location_id":warehouse.view_location_id.id,"usage":"internal","company_id":company.id,"fleetone_inventory_enabled":True})
        loc2=self.env["stock.location"].create({"name":"NLD Quick Parts B","location_id":warehouse.view_location_id.id,"usage":"internal","company_id":company.id,"fleetone_inventory_enabled":True})
        self._reg(dataset,"quick.stock.location",loc1,"QUICK/MASTER/STOCK-LOC/A",8050)
        self._reg(dataset,"quick.stock.location",loc2,"QUICK/MASTER/STOCK-LOC/B",8049)
        unit_uom=self.env.ref("uom.product_uom_unit")
        litre=self.env.ref("uom.product_uom_litre",raise_if_not_found=False) or unit_uom
        parts=[]; products=[]
        for i in range(1,7):
            product=self.env["product.product"].create({"name":f"NLD Quick Part {i:02d}","default_code":f"NLD-QP-{i:02d}","is_storable":True,"company_id":company.id,"uom_id":unit_uom.id})
            part=self.env["fleetone.part"].create({"product_id":product.id,"company_id":company.id})
            products.append(product);parts.append(part)
            self._reg(dataset,"quick.part",part,f"QUICK/MASTER/PART/{i:02d}",8030+i)
            self._reg(dataset,"quick.product",product,f"QUICK/MASTER/PRODUCT/{i:02d}",8020+i)
        fuel_type=self.env["fleetone.fuel.type"].create({"name":"Demo Diesel","code":"DEMO-DIESEL","company_id":company.id,"uom_id":litre.id,"require_meter":False})
        fluid_type=self.env["fleetone.fluid.type"].create({"name":"Demo Engine Oil","code":"DEMO-OIL","company_id":company.id,"category":"engine_oil","uom_id":litre.id,"integration_mode":"external","meter_required":False})
        self._reg(dataset,"quick.fuel.type",fuel_type,"QUICK/MASTER/FUEL-TYPE",8010)
        self._reg(dataset,"quick.fluid.type",fluid_type,"QUICK/MASTER/FLUID-TYPE",8011)
        manufacturer=self.env["fleetone.tire.manufacturer"].create({"company_id":company.id,"code":"DEMO-TIRE","name":"Demo Tire Works"})
        definition=self.env["fleetone.tire.definition"].create({"company_id":company.id,"code":"DEMO-11R22","name":"Demo 11R22.5","size":"11R22.5","application":"all_position","tread_uom":"mm","new_tread_depth":16.0,"minimum_tread_depth":3.0,"anticipated_distance":100000.0,"distance_uom":"kilometers"})
        tireloc=self.env["fleetone.tire.location"].create({"company_id":company.id,"code":"DEMO-TIRE-INV","name":"Demo Tire Inventory","is_mounted":False,"location_kind":"inventory"})
        self._reg(dataset,"quick.tire.manufacturer",manufacturer,"QUICK/MASTER/TIRE-MANUFACTURER",8001)
        self._reg(dataset,"quick.tire.location",tireloc,"QUICK/MASTER/TIRE-LOCATION",8002)
        self._reg(dataset,"quick.tire.definition",definition,"QUICK/MASTER/TIRE-DEFINITION",8003)
        repair_code=self.env["fleetone.pm.repair.code"].create({"company_id":company.id,"code":"DEMO-PM-CHECK","name":"Demo PM Safety Check","estimated_hours":1.0,"criticality":"routine"})
        tickcat=self.env["fleetone.vehicle.tickler.category"].create({"company_id":company.id,"code":"DEMO-OBS","name":"Demo Observation"})
        toolcat=self.env["fleetone.tool.category"].create({"company_id":company.id,"code":"DEMO-TOOLS","name":"Demo Tools","requires_serial":True,"requires_inspection":False,"requires_calibration":False})
        self.env["fleetone.demo.safety"].assert_safe_email("quick-parts@example.invalid")
        vendor=self.env["res.partner"].create({"name":"PT Suku Cadang Quick Demo","is_company":True,"supplier_rank":1,"email":"quick-parts@example.invalid","company_id":company.id,"fleetone_is_fleet_partner":True,"fleetone_is_parts_vendor":True})
        self._reg(dataset,"quick.pm.repair.code",repair_code,"QUICK/MASTER/PM-REPAIR-CODE",8004)
        self._reg(dataset,"quick.tickler.category",tickcat,"QUICK/MASTER/TICKLER-CATEGORY",8005)
        self._reg(dataset,"quick.tool.category",toolcat,"QUICK/MASTER/TOOL-CATEGORY",8006)
        self._reg(dataset,"quick.vendor",vendor,"QUICK/MASTER/VENDOR",8000)
        assignment_type=self.env.ref("fleetone_assignment.assignment_type_operational",raise_if_not_found=False)
        assignment_policy=self.env.ref("fleetone_assignment.assignment_policy_dispatch_flexible",raise_if_not_found=False)
        if not assignment_type or not assignment_policy:
            raise ValidationError(_("Quick Assignment source default XML IDs are unavailable."))
        return {"company":company,"anchors":anchors,"hero":hero,"yard":yard,"stock_a":loc1,"stock_b":loc2,"products":products,"parts":parts,"unit_uom":unit_uom,"litre":litre,"fuel_type":fuel_type,"fluid_type":fluid_type,"tire_manufacturer":manufacturer,"tire_definition":definition,"tire_location":tireloc,"repair_code":repair_code,"tickler_category":tickcat,"tool_category":toolcat,"vendor":vendor,"assignment_type":assignment_type,"assignment_policy":assignment_policy}


    @api.model
    def _resolve_registry_target(self, dataset, logical_key, model_name):
        """Resolve one active Demo-owned target through a fixed expected model."""
        row = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("logical_demo_key", "=", logical_key),
            ("registry_state", "=", "active"),
        ])
        if len(row) != 1:
            raise ValidationError(
                _("Quick master logical key %(key)s is not bound exactly once.", key=logical_key)
            )
        if row.model_name != model_name:
            raise ValidationError(
                _("Quick master logical key %(key)s expected %(expected)s but is bound to %(actual)s.",
                  key=logical_key, expected=model_name, actual=row.model_name)
            )
        record = self.env[model_name].browse(row.record_id).exists()
        if not record:
            raise ValidationError(_("Quick master target is missing: %s") % logical_key)
        return record

    @api.model
    def resolve_quick_master_supplement(self, dataset, clock, foundation):
        """Reconstruct the E1 result from deterministic registry identities.

        This is the migration/idempotency read path.  It never creates a record,
        never falls back to database IDs as identity, and refuses partial/ambiguous
        legacy state.
        """
        dataset.ensure_one(); foundation.ensure_one()
        company = foundation.company_id
        anchors = {
            row.logical_anchor_key:
                self.env["fleetone.demo.foundation.service"]._literal_anchor_record(row)
            for row in foundation.record_ids
        }
        yard = anchors["FND-LOC-YARD"]
        hero = anchors["FND-HERO-A"]
        stock_a = self._resolve_registry_target(dataset, "QUICK/MASTER/STOCK-LOC/A", "stock.location")
        stock_b = self._resolve_registry_target(dataset, "QUICK/MASTER/STOCK-LOC/B", "stock.location")
        products = [
            self._resolve_registry_target(dataset, f"QUICK/MASTER/PRODUCT/{i:02d}", "product.product")
            for i in range(1, 7)
        ]
        parts = [
            self._resolve_registry_target(dataset, f"QUICK/MASTER/PART/{i:02d}", "fleetone.part")
            for i in range(1, 7)
        ]
        fuel_type = self._resolve_registry_target(dataset, "QUICK/MASTER/FUEL-TYPE", "fleetone.fuel.type")
        fluid_type = self._resolve_registry_target(dataset, "QUICK/MASTER/FLUID-TYPE", "fleetone.fluid.type")
        manufacturer = self._resolve_registry_target(
            dataset, "QUICK/MASTER/TIRE-MANUFACTURER", "fleetone.tire.manufacturer"
        )
        definition = self._resolve_registry_target(
            dataset, "QUICK/MASTER/TIRE-DEFINITION", "fleetone.tire.definition"
        )
        tireloc = self._resolve_registry_target(
            dataset, "QUICK/MASTER/TIRE-LOCATION", "fleetone.tire.location"
        )
        repair_code = self._resolve_registry_target(
            dataset, "QUICK/MASTER/PM-REPAIR-CODE", "fleetone.pm.repair.code"
        )
        tickcat = self._resolve_registry_target(
            dataset, "QUICK/MASTER/TICKLER-CATEGORY", "fleetone.vehicle.tickler.category"
        )
        toolcat = self._resolve_registry_target(
            dataset, "QUICK/MASTER/TOOL-CATEGORY", "fleetone.tool.category"
        )
        vendor = self._resolve_registry_target(dataset, "QUICK/MASTER/VENDOR", "res.partner")
        unit_uom = self.env.ref("uom.product_uom_unit")
        litre = self.env.ref("uom.product_uom_litre", raise_if_not_found=False) or unit_uom
        assignment_type = self.env.ref(
            "fleetone_assignment.assignment_type_operational", raise_if_not_found=False
        )
        assignment_policy = self.env.ref(
            "fleetone_assignment.assignment_policy_dispatch_flexible", raise_if_not_found=False
        )
        if not assignment_type or not assignment_policy:
            raise ValidationError(_("Quick Assignment source default XML IDs are unavailable."))
        return {
            "company": company,
            "anchors": anchors,
            "hero": hero,
            "yard": yard,
            "stock_a": stock_a,
            "stock_b": stock_b,
            "products": products,
            "parts": parts,
            "unit_uom": unit_uom,
            "litre": litre,
            "fuel_type": fuel_type,
            "fluid_type": fluid_type,
            "tire_manufacturer": manufacturer,
            "tire_definition": definition,
            "tire_location": tireloc,
            "repair_code": repair_code,
            "tickler_category": tickcat,
            "tool_category": toolcat,
            "vendor": vendor,
            "assignment_type": assignment_type,
            "assignment_policy": assignment_policy,
        }


