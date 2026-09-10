# -*- coding: utf-8 -*-
"""Quick reset-safe supporting masters created after reusable Foundation binding."""
from odoo import api, models, _
from odoo.exceptions import ValidationError

class FleetOneDemoQuickMasterGenerator(models.AbstractModel):
    _name="fleetone.demo.quick.master.generator"
    _description="FleetOne Demo Quick Reset-Safe Master Supplement"
    CONTRACT_VERSION="2026.09.01.P24B-E1"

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







