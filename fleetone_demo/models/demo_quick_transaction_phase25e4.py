

# -*- coding: utf-8 -*-
"""Phase25E4 exact Quick transactional producer — no private predecessor tokens."""
from odoo import api, models, _
from odoo.exceptions import AccessError, ValidationError
from .demo_deterministic_identity import QUICK_IDENTITY_CONTRACT

class FleetOneDemoQuickTransactionGenerator(models.AbstractModel):
    _name="fleetone.demo.quick.transaction.generator"
    _description="FleetOne Demo Quick Transaction Generator"
    PHASE25E4_CONTRACT_VERSION="2026.09.09.27E4"
    REQUIRED_ROLES=(
      "fleetone_inventory.group_fleetone_inventory_manager","fleetone_fuel.group_fleetone_fuel_manager","fleetone_fluid.group_fleetone_fluid_manager","fleetone_supplies.group_fleetone_supplies_manager","fleetone_purchase.group_fleetone_purchase_manager","fleetone_tire.group_fleetone_tire_manager","fleetone_pm.group_fleetone_pm_manager","fleetone_tickler.group_fleetone_tickler_manager","fleetone_workshop.group_fleetone_workshop_manager","fleetone_assignment.group_fleetone_assignment_manager","fleetone_trip.group_fleetone_trip_manager","fleetone_tool_inventory.group_tool_inventory_manager","fleetone_tool.group_fleetone_tool_manager")
    CARDINALITY={"inventory_master_vals":6,"fuel_ticket_vals":2,"fluid_ticket_vals":1,"transfer_vals":1,"supplies_vals":1,"purchase_order_vals":1,"purchase_line_vals":1,"tire_vals":4,"pm_schedule_vals":1,"workshop_site_vals":1,"tickler_vals":1,"tool_inventory_vals":2,"tool_assignment_vals":1,"assignment_vals":1,"trip_vals":1}
    FORBIDDEN_FIELDS={"state","event_ids","history_ids","completion_ids","assignment_history_ids","trip_event_ids","tool_event_ids","tickler_event_ids","move_ids","inspection_ids","retread_ids"}
    BUCKET_MODELS={
      "inventory_master_vals":"fleetone.inventory.master",
      "fuel_ticket_vals":"fleetone.fuel.ticket",
      "fluid_ticket_vals":"fleetone.fluid.ticket",
      "transfer_vals":"fleetone.inventory.transfer",
      "supplies_vals":"fleetone.supplies.tx",
      "purchase_order_vals":"purchase.order",
      "purchase_line_vals":"purchase.order.line",
      "tire_vals":"fleetone.tire",
      "pm_schedule_vals":"fleetone.vehicle.pm.schedule",
      "workshop_site_vals":"fleetone.workshop.site",
      "tickler_vals":"fleetone.vehicle.tickler",
      "tool_inventory_vals":"fleetone.tool.inventory",
      "tool_assignment_vals":"fleetone.tool.assignment",
      "assignment_vals":"fleetone.assignment",
      "trip_vals":"fleetone.trip",
    }
    BUCKET_FIELD_CONTRACTS={
      "inventory_master_vals":("company_id","part_id","location_id"),
      "fuel_ticket_vals":("name","company_id","vehicle_id","driver_id","fuel_type_id","transaction_date","quantity","uom_id","source_kind","external_unit_cost"),
      "fluid_ticket_vals":("name","company_id","vehicle_id","fluid_type_id","transaction_date","quantity","uom_id","inventory_mode","external_unit_cost"),
      "transfer_vals":("name","company_id","transaction_date","source_location_id","destination_location_id"),
      "supplies_vals":("name","company_id","transaction_date","employee_id","recipient_id","source_location_id","consumption_location_id"),
      "purchase_order_vals":("name","company_id","partner_id","date_order"),
      "purchase_line_vals":("order_id","product_id","name","product_qty","product_uom_id","price_unit","date_planned"),
      "tire_vals":("company_id","tire_id","definition_id","manufacturer_id","location_id"),
      "pm_schedule_vals":("company_id","vehicle_id","pm_group_id","repair_code_id","repair_code","service_level","frequency","schedule_type","interval_days","responsible_user_id"),
      "workshop_site_vals":("company_id","code","name","location_id","manager_user_id","daily_capacity_hours"),
      "tickler_vals":("code","name","company_id","vehicle_id","repair_code_id","category_id","responsible_id","due_date","lead_days","escalation_days"),
      "tool_inventory_vals":("code","name","company_id","category_id","category","tool_type","serial_number","asset_tag","criticality","stock_location_id","purchase_price","replacement_cost"),
      "tool_assignment_vals":("name","company_id","responsible_user_id","employee_id","vehicle_id","driver_id"),
      "assignment_vals":("name","title","company_id","assignment_type_id","policy_id","responsible_user_id","location_id"),
      "trip_vals":("name","title","company_id","responsible_user_id","vehicle_id","driver_id","origin_location_id","destination_location_id","planned_start","planned_end"),
    }
    # Backward-compatible public map, derived from the one authoritative service contract.
    DETERMINISTIC_IDENTITY_FIELDS={
      bucket:spec["field"] for bucket,spec in QUICK_IDENTITY_CONTRACT.items()
    }
    USER_FIELD_CONTRACTS={
      "workshop_site_vals":(("manager_user_id",None),),
      "tickler_vals":(("responsible_id","fleetone_tickler.group_fleetone_tickler_viewer"),),
      "tool_assignment_vals":(("responsible_user_id",None),),
      "assignment_vals":(("responsible_user_id",None),),
      "trip_vals":(("responsible_user_id",None),),
    }

    @api.model
    def _validate_user_relation_contracts(self, bucket, vals):
        """Validate all Quick user references before any owner create runs."""
        company_id=vals.get("company_id")
        for field_name,required_group in self.USER_FIELD_CONTRACTS.get(bucket,()):
            user_id=vals.get(field_name)
            if not user_id:
                continue
            user=self.env["res.users"].browse(user_id).exists()
            if not user:
                raise ValidationError(_("Quick %(bucket)s references a missing user in %(field)s.",bucket=bucket,field=field_name))
            if user.share:
                raise ValidationError(_("Quick %(bucket)s %(field)s must be an internal user.",bucket=bucket,field=field_name))
            if company_id and self.env["res.company"].browse(company_id) not in user.company_ids:
                raise ValidationError(_("Quick %(bucket)s %(field)s must be allowed in the Demo Company.",bucket=bucket,field=field_name))
            if required_group and not user.has_group(required_group):
                raise ValidationError(_("Quick %(bucket)s %(field)s must satisfy source-owner role %(group)s.",bucket=bucket,field=field_name,group=required_group))
        return True

    @api.model
    def source_contract_issues(self):
        """Return all static runtime-contract gaps used by the complete Quick payload.

        This is intentionally exhaustive for every E4 bucket so Source
        Compatibility can reject the whole defect set before Generate enters
        transactional creation.
        """
        issues=[]
        for bucket,model_name in self.BUCKET_MODELS.items():
            if model_name not in self.env:
                issues.append(f"quick_model:{model_name}")
                continue
            fields=self.env[model_name]._fields
            for field_name in self.BUCKET_FIELD_CONTRACTS[bucket]:
                if field_name not in fields:
                    issues.append(f"quick_field:{model_name}.{field_name}")
            for field_name,required_group in self.USER_FIELD_CONTRACTS.get(bucket,()):
                field=fields.get(field_name)
                if field and getattr(field,"comodel_name",None)!="res.users":
                    issues.append(f"quick_relation:{model_name}.{field_name}:res.users")
                if required_group and not self.env.ref(required_group,raise_if_not_found=False):
                    issues.append("quick_role_xmlid:"+required_group)
        issues += self.env["fleetone.demo.deterministic.identity"].source_contract_issues()
        return list(dict.fromkeys(issues))

    @api.model
    def _check_roles(self):
        if self.env.is_superuser(): return True
        missing=[x for x in self.REQUIRED_ROLES if not self.env.user.has_group(x)]
        if missing: raise AccessError(_("Quick producer requires exact source-owner roles: %s") % ", ".join(missing))
        return True

    @api.model
    def _validate_prerequisites(self,dataset,prerequisites):
        dataset.ensure_one(); self._check_roles()
        contract_issues=self.source_contract_issues()
        if contract_issues:
            raise ValidationError(_("Quick source contract is incomplete: %s") % ", ".join(contract_issues))
        if set(prerequisites)!=set(self.CARDINALITY): raise ValidationError(_("Quick prerequisite bucket set must be exactly 15/15."))
        for key,count in self.CARDINALITY.items():
            rows=prerequisites[key]
            if not isinstance(rows,(list,tuple)) or len(rows)!=count: raise ValidationError(_("Quick prerequisite cardinality mismatch: %s") % key)
            model_name=self.BUCKET_MODELS[key]
            model_fields=self.env[model_name]._fields
            for vals in rows:
                bad=self.FORBIDDEN_FIELDS.intersection(vals)
                if bad: raise ValidationError(_("Quick payload contains forbidden lifecycle/evidence fields: %s") % ", ".join(sorted(bad)))
                unknown=set(vals)-set(model_fields)
                if unknown: raise ValidationError(_("Quick payload contains unknown %(model)s fields: %(fields)s",model=model_name,fields=", ".join(sorted(unknown))))
                self._validate_user_relation_contracts(key,vals)
                if key=="tire_vals" and len(vals.get("tire_id") or "")>15:
                    raise ValidationError(_("Quick Tire ID must fit the FleetWise 15-character limit."))
        # One fail-closed exact identity gate covers all 11 sequence-sensitive buckets / 16 direct records.
        self.env["fleetone.demo.deterministic.identity"].assert_prerequisites(prerequisites)
        if "line_ids" in prerequisites["assignment_vals"][0] or "line_ids" in prerequisites["tool_assignment_vals"][0]: raise ValidationError(_("Quick Assignment/Tool Assignment must remain header-only."))
        if "assignment_id" in prerequisites["trip_vals"][0]: raise ValidationError(_("Quick Trip must remain independent from Assignment."))
        if "order_line" in prerequisites["purchase_order_vals"][0] or "order_id" in prerequisites["purchase_line_vals"][0]: raise ValidationError(_("Quick Purchase uses separate order/line buckets; E4 binds the line."))
        return prerequisites

    @api.model
    def _register_demo_record(self,dataset,*,model_key,record,logical_key,step,ownership_type="created_owned",delete_strategy="DIRECT_RESETTABLE",delete_priority=0,parent_logical_key=False,provenance_record=False):
        return self.env["fleetone.demo.registry.service"].register_exact(dataset=dataset,model_key=model_key,record=record,logical_demo_key=logical_key,generation_step=step,ownership_type=ownership_type,delete_strategy=delete_strategy,delete_priority=delete_priority,parent_logical_key=parent_logical_key or None,provenance_record=provenance_record or None)

    @api.model
    def _exact_created(self,model,domain,message):
        rec=model.search(domain)
        if len(rec)!=1: raise ValidationError(_(message))
        return rec

    @api.model
    def _assert_group_slot_empty_or_complete(self, dataset, step, expected):
        """Return True when the exact journey is already complete, False when empty.

        Partial active ownership is never auto-completed because that could create
        duplicates or hide an interrupted owner workflow.
        """
        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("generation_step", "=", step),
            ("registry_state", "=", "active"),
        ])
        if not rows:
            return False
        if len(rows) != expected:
            raise ValidationError(
                _("Bounded Quick journey %(step)s is PARTIAL: expected %(expected)s active registry rows, found %(found)s.",
                  step=step, expected=expected, found=len(rows))
            )
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        for row in rows:
            adapter = adapters.get_fixed_adapter(row.model_key)
            if not adapter or adapter.get("model_name") != row.model_name:
                raise ValidationError(_("Bounded Quick journey has an invalid reset identity binding: %s") % row.logical_demo_key)
            if not adapters._fleetone_demo_phase25_rebind_probe(row):
                raise ValidationError(_("Bounded Quick journey target is missing: %s") % row.logical_demo_key)
        return True

    @api.model
    def _group_inventory(self, dataset, b):
        step = "quick.transaction.inventory"
        if self._assert_group_slot_empty_or_complete(dataset, step, 6):
            return 0
        for i, vals in enumerate(b["inventory_master_vals"], 1):
            record = self.env["fleetone.inventory.master"].create(vals)
            self._register_demo_record(
                dataset, model_key="quick.inventory.master", record=record,
                logical_key=f"QUICK/INVENTORY/MASTER/{i:02d}", step=step,
                delete_priority=9100+i,
            )
        return 6

    @api.model
    def _group_fuel_fluid(self, dataset, b):
        step = "quick.transaction.fuel_fluid"
        if self._assert_group_slot_empty_or_complete(dataset, step, 3):
            return 0
        for i, vals in enumerate(b["fuel_ticket_vals"], 1):
            record = self.env["fleetone.fuel.ticket"].create(vals)
            if i == 2:
                record.action_validate()
                if record.state != "validated":
                    raise ValidationError(_("Second Quick Fuel Ticket did not reach Validated via owner method."))
            elif record.state != "draft":
                raise ValidationError(_("First Quick Fuel Ticket must remain Draft."))
            self._register_demo_record(
                dataset, model_key="quick.fuel.ticket", record=record,
                logical_key=f"QUICK/FUEL/TICKET/{i:02d}", step=step,
                delete_strategy="OWNER_ACTION_THEN_RESETTABLE", delete_priority=9200+i,
            )
        fluid = self.env["fleetone.fluid.ticket"].create(b["fluid_ticket_vals"][0])
        fluid.action_validate()
        if fluid.state != "validated":
            raise ValidationError(_("Quick Fluid Ticket did not reach Validated via owner method."))
        self._register_demo_record(
            dataset, model_key="quick.fluid.ticket", record=fluid,
            logical_key="QUICK/FLUID/TICKET/01", step=step,
            delete_strategy="OWNER_ACTION_THEN_RESETTABLE", delete_priority=9210,
        )
        return 3

    @api.model
    def _group_inventory_movement(self, dataset, b):
        step = "quick.transaction.inventory_movement"
        if self._assert_group_slot_empty_or_complete(dataset, step, 2):
            return 0
        transfer = self.env["fleetone.inventory.transfer"].create(b["transfer_vals"][0])
        if transfer.state != "draft":
            raise ValidationError(_("Quick Inventory Transfer must remain Draft."))
        self._register_demo_record(
            dataset, model_key="quick.inventory.transfer", record=transfer,
            logical_key="QUICK/TRANSFER/01", step=step,
            delete_strategy="OWNER_ACTION_THEN_RESETTABLE", delete_priority=9300,
        )
        supplies = self.env["fleetone.supplies.tx"].create(b["supplies_vals"][0])
        if supplies.state != "draft":
            raise ValidationError(_("Quick Supplies Transaction must remain Draft."))
        self._register_demo_record(
            dataset, model_key="quick.supplies.tx", record=supplies,
            logical_key="QUICK/SUPPLIES/01", step=step,
            delete_strategy="OWNER_ACTION_THEN_RESETTABLE", delete_priority=9310,
        )
        return 2

    @api.model
    def _group_purchase(self, dataset, b):
        step = "quick.transaction.purchase"
        if self._assert_group_slot_empty_or_complete(dataset, step, 2):
            return 0
        po = self.env["purchase.order"].create(b["purchase_order_vals"][0])
        line_vals = dict(b["purchase_line_vals"][0], order_id=po.id)
        self.env["purchase.order.line"].create(line_vals)
        self.env["fleetone.demo.standard.owner.registry"].register_purchase_tree(
            dataset, po, "QUICK/PURCHASE/RFQ/01", step
        )
        return 2

    @api.model
    def _group_tire(self, dataset, b):
        step = "quick.transaction.tire"
        if self._assert_group_slot_empty_or_complete(dataset, step, 4):
            return 0
        for i, vals in enumerate(b["tire_vals"], 1):
            record = self.env["fleetone.tire"].create(vals)
            if record.vehicle_id:
                raise ValidationError(_("Quick Tires must remain unmounted inventory."))
            self._register_demo_record(
                dataset, model_key="quick.tire", record=record,
                logical_key=f"QUICK/TIRE/{i:02d}", step=step, delete_priority=9400+i,
            )
        return 4

    @api.model
    def _group_pm(self, dataset, b):
        step = "quick.transaction.pm"
        if self._assert_group_slot_empty_or_complete(dataset, step, 1):
            return 0
        record = self.env["fleetone.vehicle.pm.schedule"].create(b["pm_schedule_vals"][0])
        self._register_demo_record(
            dataset, model_key="quick.pm.schedule", record=record,
            logical_key="QUICK/PM/SCHEDULE/01", step=step,
            delete_strategy="OWNER_ACTION_THEN_RESETTABLE", delete_priority=9500,
        )
        return 1

    @api.model
    def _group_workshop(self, dataset, b):
        step = "quick.transaction.workshop"
        if self._assert_group_slot_empty_or_complete(dataset, step, 1):
            return 0
        record = self.env["fleetone.workshop.site"].create(b["workshop_site_vals"][0])
        self._register_demo_record(
            dataset, model_key="quick.workshop.site", record=record,
            logical_key="QUICK/WORKSHOP/SITE/01", step=step, delete_priority=9000,
        )
        return 1

    @api.model
    def _group_tickler(self, dataset, b):
        step = "quick.transaction.tickler"
        if self._assert_group_slot_empty_or_complete(dataset, step, 2):
            return 0
        tick = self.env["fleetone.vehicle.tickler"].create(b["tickler_vals"][0])
        tickrow = self._register_demo_record(
            dataset, model_key="quick.tickler", record=tick,
            logical_key="QUICK/TICKLER/01", step=step,
            delete_strategy="CASCADE_RESETTABLE", delete_priority=9600,
        )
        event = self._exact_created(
            self.env["fleetone.tickler.event"],
            [("tickler_id", "=", tick.id), ("event_type", "=", "created")],
            "Quick Tickler must produce exactly one created event.",
        )
        self._register_demo_record(
            dataset, model_key="quick.tickler.event.created", record=event,
            logical_key=tickrow.logical_demo_key + "/EVENT/CREATED", step=step,
            ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
            delete_priority=9605, parent_logical_key=tickrow.logical_demo_key,
            provenance_record=tick,
        )
        return 2

    @api.model
    def _group_tools(self, dataset, b):
        step = "quick.transaction.tools"
        if self._assert_group_slot_empty_or_complete(dataset, step, 6):
            return 0
        for i, vals in enumerate(b["tool_inventory_vals"], 1):
            tool = self.env["fleetone.tool.inventory"].create(vals)
            row = self._register_demo_record(
                dataset, model_key="quick.tool.inventory", record=tool,
                logical_key=f"QUICK/TOOL/INVENTORY/{i:02d}", step=step,
                delete_strategy="CASCADE_RESETTABLE", delete_priority=9700+i,
            )
            event = self._exact_created(
                self.env["fleetone.tool.event"],
                [("tool_id", "=", tool.id), ("event_type", "=", "created")],
                "Quick Tool Inventory must produce exactly one created event.",
            )
            self._register_demo_record(
                dataset, model_key="quick.tool.event.created", record=event,
                logical_key=row.logical_demo_key + "/EVENT/CREATED", step=step,
                ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
                delete_priority=9705+i, parent_logical_key=row.logical_demo_key,
                provenance_record=tool,
            )
        assignment = self.env["fleetone.tool.assignment"].create(b["tool_assignment_vals"][0])
        row = self._register_demo_record(
            dataset, model_key="quick.tool.assignment", record=assignment,
            logical_key="QUICK/TOOL/ASSIGNMENT/01", step=step,
            delete_strategy="CASCADE_RESETTABLE", delete_priority=9800,
        )
        event = self._exact_created(
            self.env["fleetone.tool.assignment.event"],
            [("assignment_id", "=", assignment.id), ("event_type", "=", "created")],
            "Quick Tool Assignment must produce exactly one created event.",
        )
        self._register_demo_record(
            dataset, model_key="quick.tool.assignment.event.created", record=event,
            logical_key=row.logical_demo_key + "/EVENT/CREATED", step=step,
            ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
            delete_priority=9805, parent_logical_key=row.logical_demo_key,
            provenance_record=assignment,
        )
        return 6

    @api.model
    def _group_assignment(self, dataset, b):
        step = "quick.transaction.assignment"
        if self._assert_group_slot_empty_or_complete(dataset, step, 2):
            return 0
        assignment = self.env["fleetone.assignment"].create(b["assignment_vals"][0])
        row = self._register_demo_record(
            dataset, model_key="quick.assignment", record=assignment,
            logical_key="QUICK/ASSIGNMENT/01", step=step,
            delete_strategy="CASCADE_RESETTABLE", delete_priority=9900,
        )
        history = self._exact_created(
            self.env["fleetone.assignment.history"],
            [("assignment_id", "=", assignment.id), ("event_type", "=", "created")],
            "Quick Assignment must produce exactly one created history row.",
        )
        self._register_demo_record(
            dataset, model_key="quick.assignment.history.created", record=history,
            logical_key=row.logical_demo_key + "/HISTORY/CREATED", step=step,
            ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
            delete_priority=9905, parent_logical_key=row.logical_demo_key,
            provenance_record=assignment,
        )
        return 2

    @api.model
    def _group_trip(self, dataset, b):
        step = "quick.transaction.trip"
        if self._assert_group_slot_empty_or_complete(dataset, step, 2):
            return 0
        trip = self.env["fleetone.trip"].create(b["trip_vals"][0])
        row = self._register_demo_record(
            dataset, model_key="quick.trip", record=trip,
            logical_key="QUICK/TRIP/01", step=step,
            delete_strategy="CASCADE_RESETTABLE", delete_priority=9910,
        )
        event = self._exact_created(
            self.env["fleetone.trip.event"],
            [("trip_id", "=", trip.id), ("event_type", "=", "created")],
            "Quick Trip must produce exactly one created event.",
        )
        self._register_demo_record(
            dataset, model_key="quick.trip.event.created", record=event,
            logical_key=row.logical_demo_key + "/EVENT/CREATED", step=step,
            ownership_type="side_effect_owned", delete_strategy="CASCADE_RESETTABLE",
            delete_priority=9915, parent_logical_key=row.logical_demo_key,
            provenance_record=trip,
        )
        return 2

    QUICK_GROUP_ORDER = (
        "inventory", "fuel_fluid", "inventory_movement", "purchase", "tire",
        "pm", "workshop", "tickler", "tools", "assignment", "trip",
    )

    @api.model
    def generate_quick_group(self, dataset, clock, group_key, prerequisites):
        """Execute exactly one bounded Quick business journey."""
        b = self._validate_prerequisites(dataset, prerequisites)
        dispatch = {
            "inventory": self._group_inventory,
            "fuel_fluid": self._group_fuel_fluid,
            "inventory_movement": self._group_inventory_movement,
            "purchase": self._group_purchase,
            "tire": self._group_tire,
            "pm": self._group_pm,
            "workshop": self._group_workshop,
            "tickler": self._group_tickler,
            "tools": self._group_tools,
            "assignment": self._group_assignment,
            "trip": self._group_trip,
        }
        handler = dispatch.get(group_key)
        if not handler:
            raise ValidationError(_("Unknown Quick bounded journey: %s") % group_key)
        return handler(dataset, b)

    @api.model
    def generate_quick_transactions(self, dataset, clock, prerequisites):
        """Backward-compatible orchestration over the same bounded group engine."""
        created = {}
        for group_key in self.QUICK_GROUP_ORDER:
            created[group_key] = self.generate_quick_group(
                dataset, clock, group_key, prerequisites
            )
        return created


