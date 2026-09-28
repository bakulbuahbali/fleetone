

# -*- coding: utf-8 -*-
from odoo import api,fields,models,_
from odoo.exceptions import ValidationError
from .demo_internal import internal_context,require_demo_viewer


class FleetOneDemoCompatibilityService(models.AbstractModel):
    _name="fleetone.demo.compatibility.service"
    _description="FleetOne Demo Source Compatibility Service"

    OFFICIAL_40=("fleetone_base","fleetone_security","fleetone_vendor","fleetone_cost","fleetone_vehicle","fleetone_component","fleetone_driver","fleetone_license_cert","fleetone_license","fleetone_documents","fleetone_tracker","fleetone_meter","fleetone_inventory","fleetone_fluid","fleetone_fuel","fleetone_transfer","fleetone_supplies","fleetone_purchase","fleetone_tire","fleetone_pm","fleetone_tickler","fleetone_repair","fleetone_workshop","fleetone_maintenance_history","fleetone_recall","fleetone_assignment","fleetone_trip","fleetone_payroll_time","fleetone_violation","fleetone_tool_inventory","fleetone_tool","fleetone_contract","fleetone_insurance","fleetone_compliance","fleetone_alerts","fleetone_reporting","fleetone_dashboard","fleetone_integration","fleetone_mobile","fleetone_ai_predictive")
    CRITICAL_MODELS=("res.company","stock.warehouse","stock.location","product.product","fleet.vehicle","fleetone.driver","fleetone.location","fleetone.inventory.master","fleetone.fuel.type","fleetone.fuel.ticket","fleetone.fluid.type","fleetone.fluid.ticket","fleetone.inventory.transfer","fleetone.supplies.tx","purchase.order","purchase.order.line","fleetone.tire","fleetone.pm.repair.code","fleetone.vehicle.pm.schedule","fleetone.workshop.site","fleetone.vehicle.tickler","fleetone.recall.campaign","fleetone.alert.rule","fleetone.alert.event","fleetone.tool.inventory","fleetone.tool.assignment","fleetone.assignment","fleetone.trip","fleetone.tickler.event","fleetone.tool.event","fleetone.tool.assignment.event","fleetone.assignment.history","fleetone.trip.event","fleetone.reporting.report","fleetone.reporting.kpi","fleetone.dashboard.workspace")
    CRITICAL_FIELDS={
        "res.company":("fleetone_fuel_require_meter","fleetone_fluid_require_meter","fleetone_supplies_consumption_location_id"),
        "stock.warehouse":("company_id","view_location_id","lot_stock_id","in_type_id","int_type_id","out_type_id"),
        "stock.location":("active","usage","company_id"),
        "product.product":("name","default_code","is_storable","company_id","uom_id","product_tmpl_id"),
        "purchase.order.line":("order_id","product_id","product_qty","product_uom_id","price_unit","date_planned"),
        "fleetone.tire.definition":("company_id","code","name","size","application","tread_uom","distance_uom"),
        "fleetone.fuel.type":("company_id","uom_id","require_meter"),
        "fleetone.fuel.ticket":("company_id","vehicle_id","driver_id","fuel_type_id","uom_id","quantity","source_kind","external_unit_cost"),
        "fleetone.fluid.type":("company_id","category","uom_id","integration_mode","meter_required"),
        "fleetone.fluid.ticket":("company_id","vehicle_id","fluid_type_id","uom_id","quantity","inventory_mode","external_unit_cost"),
        "fleetone.pm.repair.code":("company_id","code","name","active"),
        "fleetone.recall.campaign":(
            "company_id","subject","manufacturer_id","model_id","repair_code_id",
            "action_type","state","launch_date","target_date",
        ),
        "fleetone.alert.rule":(
            "company_id","code","active","source_type","default_severity","lead_days",
        ),
        "fleetone.alert.event":(
            "company_id","rule_id","source_type","source_model","source_res_id",
            "dedupe_key","severity","state","due_date",
        ),
    }
    CRITICAL_REQUIRED_FIELDS={
        "fleetone.tire.definition":("company_id","code","name","size","application","tread_uom","distance_uom"),
    }
    CRITICAL_RELATIONS={
        ("fleetone.fuel.ticket","driver_id"):"hr.employee",
        ("fleetone.driver","employee_id"):"hr.employee",
        ("purchase.order.line","product_uom_id"):"uom.uom",
        ("fleetone.recall.campaign","manufacturer_id"):"fleet.vehicle.model.brand",
        ("fleetone.recall.campaign","model_id"):"fleet.vehicle.model",
        ("fleetone.recall.campaign","repair_code_id"):"fleetone.pm.repair.code",
        ("fleetone.alert.event","rule_id"):"fleetone.alert.rule",
    }
    CRITICAL_SELECTIONS={
        "fleetone.tire.definition":{
            "application":("all_position",),
            "tread_uom":("mm",),
            "distance_uom":("kilometers",),
        },
        "fleetone.fuel.ticket":{
            "source_kind":("external_vendor",),
        },
        "fleetone.fluid.type":{
            "integration_mode":("external",),
        },
        "fleetone.fluid.ticket":{
            "inventory_mode":("external",),
        },
        "fleetone.recall.campaign":{
            "action_type":("repair_order",),
        },
        "fleetone.alert.rule":{
            "source_type":("contract",),
            "default_severity":("warning",),
        },
        "fleetone.alert.event":{
            "severity":("warning","critical"),
            "state":("open","acknowledged"),
        },
    }
    CRITICAL_METHODS={"purchase.order":("button_cancel",),"fleetone.driver":("action_activate",),"fleet.vehicle":("action_fleetone_put_in_service",),"fleetone.fuel.ticket":("action_validate","action_reset_to_draft"),"fleetone.fluid.ticket":("action_validate","action_reset_to_draft"),"fleetone.vehicle.pm.schedule":("action_cancel",),"fleetone.alert.rule":("_evaluate_single_source","_evaluate_record"),"fleetone.reporting.report":("action_run_report",),"fleetone.reporting.run":("action_execute","_assert_domain_sql_safe","_assert_order_sql_safe","_sort_live_date_records"),"fleetone.reporting.kpi":("action_refresh_snapshot","refresh_snapshot","_assert_kpi_domain_sql_safe","_count_live"),"fleetone.dashboard.workspace":("action_refresh_now",),"fleetone.ai.service":("build_feature_snapshot","score_vehicle","_feature_assert_searchable_domain","_feature_count_searchable","_feature_count_live") }
    CRITICAL_XMLIDS=("fleetone_base.menu_fleetone_root","fleetone_base.fleetone_class_code_heavy_duty","fleetone_base.fleetone_unit_status_active","fleetone_base.fleetone_pm_group_a_service","fleetone_tool_inventory.group_tool_inventory_manager","fleetone_tickler.access_tickler_event_manager")
    INTERNAL_RUNTIME_CONTRACTS={"fleetone.demo.clock":("for_dataset",),"fleetone.demo.company.scope":("activate_for_generation","activate_for_dataset"),"fleetone.demo.deterministic.identity":("identity_fields","contract_snapshot","source_contract_issues","assert_prerequisites"),"fleetone.demo.quick.acceptance.contract":("registry_shape_issues","clean_reset_shape_issues","semantic_reset_issues","protected_child_source_issues","reset_root_source_capability_issues","reset_unlink_access_issues","runtime_reset_authority_issues","assert_rebuild_preview_shape","assert_rebuild_source_ready","capture_binding_revisions","assert_rebuild_rebound"),"fleetone.demo.journey.engine":("ensure_catalog","reconcile","execute_current","execute_next","execute_next_batch","generate_full","execute_key","_refresh_progress_chain")}
    MINIMUM_MODULE_VERSIONS={"fleetone_tickler":"19.0.2.0.3","fleetone_reporting":"19.0.2.0.3","fleetone_ai_predictive":"19.0.2.0.3"}

    # Full/Sales/Training bounded master-spine contract.  Quick has its own
    # frozen source contract above; Enterprise stages 20-80 use these exact
    # fields/selections/XML IDs before any owner record is created.  Keeping
    # this preflight explicit prevents a later stage from becoming the next
    # reactive runtime failure.
    ENTERPRISE_BASELINE_MODELS=(
        "res.company","res.partner","hr.employee","fleetone.location",
        "fleetone.driver","fleetone.driver.status.history","fleet.vehicle",
        "fleet.vehicle.model","fleet.vehicle.model.brand",
    )
    ENTERPRISE_BASELINE_FIELDS={
        "res.company":(
            "fleetone_default_location_id","fleetone_default_class_id",
            "fleetone_default_unit_status_id","fleetone_default_department_id",
            "fleetone_default_pm_group_id","fleetone_default_cost_code_id",
        ),
        "res.partner":(
            "name","is_company","email","company_id","country_id",
            "supplier_rank","customer_rank","fleetone_is_fleet_partner",
            "fleetone_is_fleet_customer","fleetone_is_parts_vendor",
            "fleetone_is_fuel_vendor","fleetone_is_repair_vendor",
            "fleetone_is_service_vendor","fleetone_is_tire_vendor",
            "fleetone_is_insurer",
        ),
        "hr.employee":("name","company_id","work_email"),
        "fleetone.location":(
            "company_id","code","name","active","location_type","partner_id",
            "city","country_id","is_default","is_workshop","is_fuel_site",
            "is_inventory_location","is_trip_origin","is_trip_destination",
        ),
        "fleetone.driver":(
            "company_id","name","code","partner_id","employee_id","state",
            "driver_type","is_driver","is_mechanic","department_id",
            "home_location_id","date_hired","status_history_ids",
        ),
        "fleet.vehicle":(
            "company_id","fleetone_unit_id","license_plate","model_id",
            "fleetone_unit_type","fleetone_class_id","fleetone_status_id",
            "fleetone_department_id","fleetone_location_id",
            "fleetone_customer_id","fleetone_pm_group_id",
            "fleetone_vehicle_condition_id","fleetone_in_service_date",
            "fleetone_vehicle_lifecycle_state",
        ),
        "fleet.vehicle.model":("name","brand_id"),
        "fleet.vehicle.model.brand":("name",),
    }
    ENTERPRISE_BASELINE_RELATIONS={
        ("res.company","fleetone_default_location_id"):"fleetone.location",
        ("res.company","fleetone_default_class_id"):"fleetone.class.code",
        ("res.company","fleetone_default_unit_status_id"):"fleetone.unit.status",
        ("res.company","fleetone_default_department_id"):"fleetone.department",
        ("res.company","fleetone_default_pm_group_id"):"fleetone.pm.group",
        ("res.company","fleetone_default_cost_code_id"):"fleetone.cost.code",
        ("fleetone.location","partner_id"):"res.partner",
        ("fleetone.driver","partner_id"):"res.partner",
        ("fleetone.driver","employee_id"):"hr.employee",
        ("fleetone.driver","department_id"):"fleetone.department",
        ("fleetone.driver","home_location_id"):"fleetone.location",
        ("fleetone.driver","status_history_ids"):"fleetone.driver.status.history",
        ("fleet.vehicle","model_id"):"fleet.vehicle.model",
        ("fleet.vehicle","fleetone_class_id"):"fleetone.class.code",
        ("fleet.vehicle","fleetone_status_id"):"fleetone.unit.status",
        ("fleet.vehicle","fleetone_department_id"):"fleetone.department",
        ("fleet.vehicle","fleetone_location_id"):"fleetone.location",
        ("fleet.vehicle","fleetone_customer_id"):"res.partner",
        ("fleet.vehicle","fleetone_pm_group_id"):"fleetone.pm.group",
        ("fleet.vehicle","fleetone_vehicle_condition_id"):"fleetone.vehicle.condition",
        ("fleet.vehicle.model","brand_id"):"fleet.vehicle.model.brand",
    }
    ENTERPRISE_BASELINE_SELECTIONS={
        "fleetone.location":{
            "location_type":("office","yard","workshop","fuel_site","warehouse","customer_site"),
        },
        "fleetone.driver":{
            "state":("draft","active"),
            "driver_type":("employee",),
        },
        "fleet.vehicle":{
            "fleetone_unit_type":("vehicle",),
            "fleetone_vehicle_lifecycle_state":("draft","active"),
        },
    }
    ENTERPRISE_BASELINE_XMLIDS={
        "base.id":"res.country",
        "fleetone_base.fleetone_class_code_heavy_duty":"fleetone.class.code",
        "fleetone_base.fleetone_unit_status_active":"fleetone.unit.status",
        "fleetone_base.fleetone_department_operations":"fleetone.department",
        "fleetone_base.fleetone_pm_group_a_service":"fleetone.pm.group",
        "fleetone_base.fleetone_cost_code_repair":"fleetone.cost.code",
        "fleetone_vehicle.vehicle_condition_good":"fleetone.vehicle.condition",
    }

    @api.model
    def _version_tuple(self,value):
        parts=[]
        for token in str(value or "").split("."):
            try: parts.append(int(token))
            except ValueError: parts.append(0)
        return tuple(parts)


    @api.model
    def enterprise_baseline_source_issues(self):
        """Validate the exact source contract consumed by Enterprise stages 20-80."""
        issues=[]
        for model in self.ENTERPRISE_BASELINE_MODELS:
            if model not in self.env:
                issues.append("enterprise_model:" + model)
        for model, field_names in self.ENTERPRISE_BASELINE_FIELDS.items():
            if model not in self.env:
                continue
            issues += [
                f"enterprise_field:{model}.{field_name}"
                for field_name in field_names
                if field_name not in self.env[model]._fields
            ]
        for (model, field_name), expected_comodel in self.ENTERPRISE_BASELINE_RELATIONS.items():
            if model not in self.env or field_name not in self.env[model]._fields:
                continue
            actual_comodel=getattr(self.env[model]._fields[field_name],"comodel_name",None)
            if actual_comodel != expected_comodel:
                issues.append(f"enterprise_relation:{model}.{field_name}:{expected_comodel}")
        for model, field_values in self.ENTERPRISE_BASELINE_SELECTIONS.items():
            if model not in self.env:
                continue
            for field_name, expected_values in field_values.items():
                field=self.env[model]._fields.get(field_name)
                if not field:
                    continue
                selection=field.selection(self.env) if callable(field.selection) else field.selection
                actual_values={item[0] for item in (selection or ())}
                issues += [
                    f"enterprise_selection:{model}.{field_name}:{value}"
                    for value in expected_values if value not in actual_values
                ]
        for xmlid, expected_model in self.ENTERPRISE_BASELINE_XMLIDS.items():
            record=self.env.ref(xmlid,raise_if_not_found=False)
            if not record:
                issues.append("enterprise_xmlid:" + xmlid)
            elif record._name != expected_model:
                issues.append(f"enterprise_xmlid_model:{xmlid}:{expected_model}")
        return issues

    @api.model
    def source_contract_issues(self, dataset=False):
        issues=[]
        installed=dict(self.env["ir.module.module"].sudo().search([("name","in",self.OFFICIAL_40)]).mapped(lambda m:(m.name,m.state)))
        issues += [f"module:{x}" for x in self.OFFICIAL_40 if installed.get(x)!="installed"]
        module_rows={m.name:m for m in self.env["ir.module.module"].sudo().search([("name","in",tuple(self.MINIMUM_MODULE_VERSIONS))])}
        for module_name,minimum_version in self.MINIMUM_MODULE_VERSIONS.items():
            row=module_rows.get(module_name)
            actual=getattr(row,"latest_version",False) if row else False
            if not actual or self._version_tuple(actual) < self._version_tuple(minimum_version):
                issues.append(f"module_version:{module_name}>={minimum_version}")
        issues += [f"model:{x}" for x in self.CRITICAL_MODELS if x not in self.env]
        for model, field_names in self.CRITICAL_FIELDS.items():
            if model in self.env:
                issues += [f"field:{model}.{field_name}" for field_name in field_names if field_name not in self.env[model]._fields]
        for model, field_names in self.CRITICAL_REQUIRED_FIELDS.items():
            if model in self.env:
                issues += [
                    f"field_required:{model}.{field_name}"
                    for field_name in field_names
                    if field_name in self.env[model]._fields and not self.env[model]._fields[field_name].required
                ]
        for (model, field_name), expected_comodel in self.CRITICAL_RELATIONS.items():
            if model in self.env and field_name in self.env[model]._fields:
                field = self.env[model]._fields[field_name]
                actual_comodel = getattr(field, "comodel_name", None)
                if actual_comodel != expected_comodel:
                    issues.append(f"relation:{model}.{field_name}:{expected_comodel}")
        for model, field_values in self.CRITICAL_SELECTIONS.items():
            if model in self.env:
                for field_name, expected_values in field_values.items():
                    field = self.env[model]._fields.get(field_name)
                    if not field:
                        continue
                    selection = field.selection(self.env) if callable(field.selection) else field.selection
                    actual_values = {item[0] for item in (selection or ())}
                    issues += [
                        f"selection:{model}.{field_name}:{value}"
                        for value in expected_values
                        if value not in actual_values
                    ]
        for model,methods in self.CRITICAL_METHODS.items():
            if model in self.env:
                issues += [f"method:{model}.{m}" for m in methods if not callable(getattr(self.env[model],m,None))]
        for xmlid in self.CRITICAL_XMLIDS:
            if not self.env.ref(xmlid,raise_if_not_found=False):
                issues.append("xmlid:"+xmlid)

        # Supplies owner treats ``stock.stock_location_inventory`` as optional.
        # Source Compatibility validates the Stock/Company field contract but
        # must not fail merely because that convenience XML ID is absent.


        # Self-preflight: local Demo runtime services must be registered before any
        # business payload starts. This prevents a missing Python import from passing
        # Source Compatibility and failing only after Generate enters DOMAIN_PAYLOAD.
        for model, methods in self.INTERNAL_RUNTIME_CONTRACTS.items():
            if model not in self.env:
                issues.append("demo_model:" + model)
                continue
            issues += [
                f"demo_method:{model}.{method}"
                for method in methods
                if not callable(getattr(self.env[model], method, None))
            ]

        # Quick runtime dependency closure: ask the frozen E4 producer for the
        # complete model/field contract of all 15 prerequisite buckets.  This
        # prevents Source Compatibility from checking only the field that failed
        # most recently while leaving the next bucket unchecked.
        if dataset and dataset.profile == "quick":
            # Source Compatibility is intentionally source/registry-only.
            # It may select the Quick source contract by profile, but it must not
            # inspect current Dataset-owned business records, current unlink access,
            # or the caller's currently enabled companies. Those are runtime
            # acceptance concerns handled by Generate/Validate/Reset Preview.
            producer=self.env["fleetone.demo.quick.transaction.generator"]
            # Producer preflight includes the same deterministic-identity service used
            # immediately before owner creation, so Source Compatibility closes the
            # complete identity/field/hook family before DOMAIN_PAYLOAD.
            issues += producer.source_contract_issues()

            # 19.0.1.0.26 protected-child source closure remains part of
            # Source Compatibility because relation/ondelete/ACL XML contracts
            # are registry/source facts. Current-user unlink authority is
            # deliberately excluded and validated later under Dataset scope.
            quick_contract=self.env["fleetone.demo.quick.acceptance.contract"]
            issues += quick_contract.protected_child_source_issues()
            # Invariant destructive-source capability: every created Quick root must
            # have at least one installed unlink ACL grant. This would have rejected
            # the v29 FleetOne Location ownership classification before generation.
            issues += quick_contract.reset_root_source_capability_issues()

        # Enterprise baseline closure is deliberately profile-scoped.  It validates
        # the complete source contract for the already-implemented bounded stages
        # (source references, Company, Partners, Locations, Vehicle Models, People/
        # Drivers and Hero Units) before Execute Current can enter a payload.
        if dataset and dataset.profile in ("sales", "full", "training"):
            issues += self.enterprise_baseline_source_issues()

        return list(dict.fromkeys(issues))

    @api.model
    def _issues(self, dataset=False):
        """Backward-compatible alias for the pure source-contract preflight."""
        return self.source_contract_issues(dataset)

    @api.model
    def run_preflight(self,dataset):
        dataset.ensure_one()
        require_demo_viewer(self.env)

        # SOURCE COMPATIBILITY PURITY BOUNDARY (19.0.1.0.29):
        # this gate validates installed source/registry contracts only.  It does
        # not inspect Dataset-owned business records and therefore must not depend
        # on web-company selection, current unlink authority, or current owner-role
        # possession. Runtime actor/reset readiness is checked by the later gates.
        issues=self.source_contract_issues(dataset)
        status="incompatible" if issues else "compatible"
        generation_enabled = self.env["fleetone.demo.safety"].generation_enabled()
        if issues:
            msg="SOURCE_INCOMPATIBLE: "+", ".join(issues)
        else:
            latch_text = "ENABLED" if generation_enabled else "DISABLED"
            profile_contract = (
                "the complete deterministic Quick source contract"
                if dataset.profile == "quick"
                else "the bounded Enterprise stages 20-80 source contract"
            )
            msg=("FleetOne #1-#40, FleetOne Demo internal runtime services, critical owner contracts, "
                 "and %s are compatible. "
                 "Runtime actor/company/unlink readiness is validated separately by Generate, "
                 "Validate, and Reset Preview. Supplemental maintenance recall remains optional. "
                 "Demo Generation backend latch is %s." % (profile_contract, latch_text))

            if not generation_enabled:
                msg += " Enable Demo Generation in FleetOne Settings before clicking Generate."
        # SOURCE COMPATIBILITY PURITY (v34): this operation records only the
        # compatibility evidence it owns. Dataset lifecycle state/readiness is
        # intentionally untouched here; only Validate Dataset owns Ready.
        dataset.with_context(**internal_context(),_fleetone_demo_operation_internal=True).write({
            "compatibility_status":status,
            "compatibility_checked_at":fields.Datetime.now(),
            "compatibility_message":msg,
        })
        if issues:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("FleetOne Demo Source Compatibility"),
                    "message": msg,
                    "type": "danger",
                    "sticky": True,
                },
            }
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("FleetOne Demo Source Compatibility"),
                "message": msg,
                "type": "success",
                "sticky": False,
            },
        }

    @api.model
    def assert_compatible(self,dataset):
        dataset.ensure_one()
        if dataset.compatibility_status!="compatible":
            self.run_preflight(dataset)
        issues=self.source_contract_issues(dataset)
        if issues:
            raise ValidationError(_("SOURCE_INCOMPATIBLE: %s") % ", ".join(issues))
        return True


