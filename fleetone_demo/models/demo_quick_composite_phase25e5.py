# -*- coding: utf-8 -*-
"""Phase25E5 final Quick composite assembly inside the Phase7 DOMAIN_PAYLOAD."""
from odoo import api, models, _
from odoo.exceptions import ValidationError
class FleetOneDemoQuickComposite(models.AbstractModel):
    _name="fleetone.demo.quick.composite";_description="FleetOne Demo Final Quick Composite"
    PHASE25E5_CONTRACT_VERSION="2026.09.09.30E5"
    @api.model
    def _foundation(self,dataset,clock): return self.env["fleetone.demo.foundation.service"].bootstrap_for_quick(dataset,clock)
    @api.model
    def _e1(self,dataset,clock,foundation): return self.env["fleetone.demo.quick.master.generator"].generate_quick_master_supplement(dataset,clock,foundation)
    @api.model
    def _assert_quick_actor_bridge(self, company, driver, employee):
        """Validate the dual Driver/HR actor bridge before building Quick transactions.

        FleetOne operational workflows use ``fleetone.driver`` where the domain
        owns Driver lifecycle, while Fuel intentionally stores ``hr.employee`` in
        ``driver_id``.  Foundation keeps both anchors; this guard prevents numeric
        record IDs from one model being accidentally supplied to the other model.
        """
        company.ensure_one(); driver.ensure_one(); employee.ensure_one()
        if driver.company_id != company:
            raise ValidationError(_("Quick Driver anchor must belong to the Demo Company."))
        if employee.company_id != company:
            raise ValidationError(_("Quick HR Employee anchor must belong to the Demo Company."))
        if driver.employee_id != employee:
            raise ValidationError(_("Quick Driver and HR Employee Foundation anchors are not linked consistently."))
        return True

    @api.model
    def _resolve_quick_supplies_consumption_location(self, company):
        """Resolve Quick Supplies consumption using owner-equivalent precedence.

        FleetOne Supplies treats ``stock.stock_location_inventory`` as optional:
        company configuration first, then the optional XML ID, then a stock.location
        search.  Quick mirrors that semantics without importing predecessor-private
        tokens or weakening the Supplies header contract.
        """
        company.ensure_one()
        configured=company.fleetone_supplies_consumption_location_id
        if configured:
            if not configured.active or configured.usage!="inventory":
                raise ValidationError(_("Configured FleetOne Supplies Consumption Location must be an active Inventory/Loss location."))
            if configured.company_id and configured.company_id!=company:
                raise ValidationError(_("Configured FleetOne Supplies Consumption Location must be shared or belong to the Demo Company."))
            return configured

        standard=self.env.ref("stock.stock_location_inventory",raise_if_not_found=False)
        if standard and standard._name=="stock.location" and standard.active and standard.usage=="inventory" and (not standard.company_id or standard.company_id==company):
            return standard

        fallback=self.env["stock.location"].search([
            ("active","=",True),
            ("usage","=","inventory"),
            "|",
            ("company_id","=",False),
            ("company_id","=",company.id),
        ],order="id",limit=1)
        if not fallback:
            raise ValidationError(_("Quick Supplies requires an active Inventory/Loss location shared with or belonging to the Demo Company. Configure FleetOne Supplies Consumption Location or provide a compatible Odoo Stock location."))
        return fallback

    @api.model
    def _build_prerequisites(self,dataset,clock,f):
        company=f["company"];a=f["anchors"];hero=f["hero"]
        driver=a["FND-DRIVER-A"];employee=a["FND-DRIVER-EMPLOYEE-A"]
        self._assert_quick_actor_bridge(company, driver, employee)
        supplies_consumption=self._resolve_quick_supplies_consumption_location(company)
        # FleetOne Location is an owner-retained master (no owner unlink ACL).  Quick
        # therefore consumes the reusable Foundation Workshop anchor instead of
        # falsely registering it as a DIRECT_RESETTABLE payload root.
        workshop_loc=a["FND-LOC-WORKSHOP"]
        return {
          "inventory_master_vals":[{"company_id":company.id,"part_id":p.id,"location_id":f["stock_a"].id if i<3 else f["stock_b"].id} for i,p in enumerate(f["parts"])],
          "fuel_ticket_vals":[{"name":f"NLD-Q-FUEL-{i+1:02d}","company_id":company.id,"vehicle_id":hero.id,"driver_id":employee.id,"fuel_type_id":f["fuel_type"].id,"transaction_date":clock.datetime_offset(-3+i),"quantity":40.0+i*5,"uom_id":f["litre"].id,"source_kind":"external_vendor","external_unit_cost":1.50+i*0.05} for i in range(2)],
          "fluid_ticket_vals":[{"name":"NLD-Q-FLUID-01","company_id":company.id,"vehicle_id":hero.id,"fluid_type_id":f["fluid_type"].id,"transaction_date":clock.datetime_offset(-2),"quantity":4.0,"uom_id":f["litre"].id,"inventory_mode":"external","external_unit_cost":12.50}],
          "transfer_vals":[{"name":"NLD-Q-TRF-01","company_id":company.id,"transaction_date":clock.date_offset(-1),"source_location_id":f["stock_a"].id,"destination_location_id":f["stock_b"].id}],
          "supplies_vals":[{"name":"NLD-Q-SUP-01","company_id":company.id,"transaction_date":clock.date_offset(-1),"employee_id":employee.id,"recipient_id":driver.id,"source_location_id":f["stock_a"].id,"consumption_location_id":supplies_consumption.id}],
          "purchase_order_vals":[{"name":"NLD-Q-RFQ-01","company_id":company.id,"partner_id":f["vendor"].id,"date_order":clock.datetime_offset(-1)}],
          "purchase_line_vals":[{"product_id":f["products"][0].id,"name":"NLD Quick replacement part","product_qty":2.0,"product_uom_id":f["unit_uom"].id,"price_unit":100.0,"date_planned":clock.datetime_offset(2)}],
          "tire_vals":[{"company_id":company.id,"tire_id":f"NLDQTIRE{i:06d}","definition_id":f["tire_definition"].id,"manufacturer_id":f["tire_manufacturer"].id,"location_id":f["tire_location"].id} for i in range(1,5)],
          "pm_schedule_vals":[{"company_id":company.id,"vehicle_id":hero.id,"pm_group_id":a["REF-PM-A"].id,"repair_code_id":f["repair_code"].id,"repair_code":f["repair_code"].code,"service_level":1,"frequency":"each","schedule_type":"floating","interval_days":30,"responsible_user_id":False}],
          "workshop_site_vals":[{"company_id":company.id,"code":"NLD-QWS","name":"NLD Quick Workshop Site","location_id":workshop_loc.id,"manager_user_id":self.env.user.id,"daily_capacity_hours":8.0}],
          "tickler_vals":[{"code":"NLD-Q-TICK-01","name":"Quick cracked headlight review","company_id":company.id,"vehicle_id":hero.id,"repair_code_id":f["repair_code"].id,"category_id":f["tickler_category"].id,"responsible_id":self.env.user.id,"due_date":clock.date_offset(5),"lead_days":3,"escalation_days":2}],
          "tool_inventory_vals":[{"code":f"NLD-Q-TOOL-{i:02d}","name":f"Quick Diagnostic Tool {i}","company_id":company.id,"category_id":f["tool_category"].id,"category":"measurement","tool_type":"meter","serial_number":f"NLD-QT-{i}","asset_tag":f"NLD-QA-{i}","criticality":"normal","stock_location_id":f["stock_a"].id,"purchase_price":100.0,"replacement_cost":150.0} for i in (1,2)],
          "tool_assignment_vals":[{"name":"NLD-Q-TA-01","company_id":company.id,"responsible_user_id":self.env.user.id,"employee_id":employee.id,"vehicle_id":hero.id,"driver_id":driver.id}],
          "assignment_vals":[{"name":"NLD-Q-ASG-01","title":"Quick Yard Dispatch","company_id":company.id,"assignment_type_id":f["assignment_type"].id,"policy_id":f["assignment_policy"].id,"responsible_user_id":self.env.user.id,"location_id":f["yard"].id}],
          "trip_vals":[{"name":"NLD-Q-TRIP-01","title":"Quick Customer Run","company_id":company.id,"responsible_user_id":self.env.user.id,"vehicle_id":hero.id,"driver_id":driver.id,"origin_location_id":f["yard"].id,"destination_location_id":a["FND-LOC-CUST-E"].id,"planned_start":clock.datetime_offset(0,8),"planned_end":clock.datetime_offset(0,12)}],}
    @api.model
    def assemble_quick_payload(self,dataset,clock):
        foundation=self._foundation(dataset,clock);self.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)
        e1=self._e1(dataset,clock,foundation);p=self._build_prerequisites(dataset,clock,e1)
        result=self.env["fleetone.demo.quick.transaction.generator"].generate_quick_transactions(dataset,clock,p)
        return {"foundation_id":foundation.id,"quick_transaction_groups":sorted(result)}







