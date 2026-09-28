

from pathlib import Path

from odoo.tests.common import TransactionCase


class TestFleetOneDemoQuickContract(TransactionCase):
    def test_e4_contract_and_cardinality(self):
        service = self.env["fleetone.demo.quick.transaction.generator"]
        self.assertEqual(service.PHASE25E4_CONTRACT_VERSION, "2026.09.09.27E4")
        self.assertEqual(len(service.CARDINALITY), 15)
        self.assertEqual(service.CARDINALITY["inventory_master_vals"], 6)
        self.assertEqual(service.CARDINALITY["fuel_ticket_vals"], 2)
        self.assertEqual(service.CARDINALITY["tire_vals"], 4)
        self.assertTrue(callable(service._register_demo_record))

    def test_e5_contract(self):
        service = self.env["fleetone.demo.quick.composite"]
        self.assertEqual(service.PHASE25E5_CONTRACT_VERSION, "2026.09.09.30E5")
        self.assertTrue(callable(service.assemble_quick_payload))

    def test_phase25_rebuild_contract(self):
        self.assertIn("fleetone.demo.rebuild.service", self.env)
        self.assertIn("fleetone.demo.reset.preview.wizard", self.env)
        self.assertIn("fleetone.demo.reset.preview.line", self.env)
    def test_reusable_foundation_standard_stock_contract(self):
        service = self.env["fleetone.demo.foundation.service"]
        self.assertTrue(callable(service._ensure_standard_stock_warehouse))
        self.assertTrue(callable(service._validate_standard_stock_warehouse))
        warehouse = self.env["stock.warehouse"]
        for field_name in (
            "company_id", "view_location_id", "lot_stock_id",
            "in_type_id", "int_type_id", "out_type_id",
        ):
            self.assertIn(field_name, warehouse._fields)



    def test_tire_definition_required_field_contract(self):
        model = self.env["fleetone.tire.definition"]
        for field_name in ("company_id", "code", "name", "size", "application", "tread_uom", "distance_uom"):
            self.assertIn(field_name, model._fields)
            self.assertTrue(model._fields[field_name].required, field_name)

    def test_tire_definition_quick_selection_contract(self):
        model = self.env["fleetone.tire.definition"]
        expected = {
            "application": "all_position",
            "tread_uom": "mm",
            "distance_uom": "kilometers",
        }
        for field_name, value in expected.items():
            field = model._fields[field_name]
            selection = field.selection(self.env) if callable(field.selection) else field.selection
            self.assertIn(value, dict(selection or ()))

    def test_fuel_driver_uses_hr_employee_bridge(self):
        fuel_driver = self.env["fleetone.fuel.ticket"]._fields["driver_id"]
        driver_employee = self.env["fleetone.driver"]._fields["employee_id"]
        self.assertEqual(fuel_driver.comodel_name, "hr.employee")
        self.assertEqual(driver_employee.comodel_name, "hr.employee")


    def test_quick_fuel_external_vendor_contract(self):
        fuel_ticket = self.env["fleetone.fuel.ticket"]
        fuel_type = self.env["fleetone.fuel.type"]
        self.assertIn("external_unit_cost", fuel_ticket._fields)
        self.assertIn("require_meter", fuel_type._fields)
        self.assertIn("fleetone_fuel_require_meter", self.env["res.company"]._fields)
        source_field = fuel_ticket._fields["source_kind"]
        selection = source_field.selection(self.env) if callable(source_field.selection) else source_field.selection
        self.assertIn("external_vendor", dict(selection or ()))


    def test_quick_supplies_consumption_location_source_contract(self):
        # The convenience XMLID is optional; the owner-equivalent resolver may
        # use company configuration or an active Inventory/Loss fallback.
        service = self.env["fleetone.demo.quick.composite"]
        self.assertTrue(callable(service._resolve_quick_supplies_consumption_location))
        location = self.env.ref("stock.stock_location_inventory", raise_if_not_found=False)
        if location:
            self.assertEqual(location._name, "stock.location")
            self.assertTrue(location.active)
            self.assertEqual(location.usage, "inventory")

    def test_supplies_consumption_field_contract(self):
        field = self.env["fleetone.supplies.tx"]._fields["consumption_location_id"]
        self.assertEqual(field.comodel_name, "stock.location")
        self.assertTrue(field.required)




    def test_quick_payload_field_contract_closure(self):
        service = self.env["fleetone.demo.quick.transaction.generator"]
        self.assertEqual(len(service.BUCKET_MODELS), 15)
        self.assertEqual(set(service.BUCKET_MODELS), set(service.CARDINALITY))
        self.assertFalse(service.source_contract_issues())
        identity = self.env["fleetone.demo.deterministic.identity"]
        snapshot = identity.contract_snapshot()
        self.assertEqual(len(snapshot), 11)
        self.assertEqual(sum(len(spec["values"]) for spec in snapshot.values()), 16)
        self.assertFalse(identity.source_contract_issues())
        self.assertEqual(service.DETERMINISTIC_IDENTITY_FIELDS, identity.identity_fields())
        for bucket, identity_field in service.DETERMINISTIC_IDENTITY_FIELDS.items():
            model_name = service.BUCKET_MODELS[bucket]
            self.assertIn(identity_field, self.env[model_name]._fields)
        self.assertEqual(
            self.env["fleetone.inventory.transfer"]._inventory_sequence_code,
            "fleetone.inventory.transfer",
        )
        self.assertEqual(
            self.env["fleetone.supplies.tx"]._inventory_sequence_code,
            "fleetone.supplies.tx",
        )



class TestFleetOneDemoQuickAcceptanceClosure(TransactionCase):
    def test_quick_acceptance_registry_contract(self):
        contract = self.env["fleetone.demo.quick.acceptance.contract"]
        self.assertEqual(contract.EXPECTED_ACTIVE_OWNED_TOTAL, 54)
        self.assertEqual(contract.EXPECTED_ACTIVE_CREATED_TOTAL, 47)
        self.assertEqual(contract.EXPECTED_ACTIVE_SIDE_EFFECT_TOTAL, 7)
        self.assertEqual(contract.EXPECTED_FOUNDATION_REFERENCE_TOTAL, 20)
        self.assertNotIn("quick.foundationless.workshop.location", contract.EXPECTED_ACTIVE_OWNED_CONTRACT)
        self.assertTrue(callable(contract.reset_root_source_capability_issues))
        self.assertTrue(callable(contract.foundation_reference_shape_issues))
        self.assertEqual(contract.EXPECTED_ACTIVE_OWNED_COUNTS["quick.inventory.master"], 6)
        self.assertEqual(contract.EXPECTED_ACTIVE_OWNED_COUNTS["quick.tire"], 4)
        self.assertEqual(contract.EXPECTED_ACTIVE_OWNED_COUNTS["quick.tool.event.created"], 2)
        purchase_line = contract.EXPECTED_ACTIVE_OWNED_CONTRACT["standard.purchase.order.line"]
        self.assertEqual(purchase_line["ownership_type"], "side_effect_owned")
        self.assertEqual(purchase_line["delete_strategy"], "CASCADE_RESETTABLE")
        self.assertTrue(callable(contract.generation_guard_issues))
        self.assertTrue(callable(contract.assert_generation_clean_slate))
        self.assertTrue(callable(contract.semantic_reset_issues))
        self.assertTrue(callable(contract.protected_child_source_issues))
        self.assertTrue(callable(contract.reset_unlink_access_issues))
        self.assertEqual(len(contract.PROTECTED_CHILD_RELATIONS), 6)
        self.assertFalse(contract.protected_child_source_issues())
        self.assertTrue(callable(contract.clean_reset_shape_issues))
        self.assertTrue(callable(contract.assert_rebuild_preview_shape))
        self.assertTrue(callable(contract.assert_rebuild_source_ready))
        self.assertTrue(callable(contract.capture_binding_revisions))
        self.assertTrue(callable(contract.assert_rebuild_rebound))

    def test_acceptance_company_scope_contract(self):
        scope = self.env["fleetone.demo.company.scope"]
        self.assertTrue(callable(scope.activate_for_generation))
        self.assertTrue(callable(scope.activate_for_dataset))

    def test_v25_destructive_dual_company_rpc_scope_contract(self):
        root = Path(__file__).resolve().parents[1]
        scope = self.env["fleetone.demo.company.scope"]
        self.assertTrue(callable(scope._dataset_allowed_company_ids))
        self.assertTrue(callable(scope.action_context_for_dataset))

        scope_text = (root / "models" / "demo_company_scope.py").read_text(encoding="utf-8")
        preview_text = (root / "models" / "demo_reset_preview_terminal_phase25.py").read_text(encoding="utf-8")
        reset_text = (root / "models" / "demo_reset_service_phase24b.py").read_text(encoding="utf-8")
        rebuild_text = (root / "models" / "demo_rebuild_service_phase25.py").read_text(encoding="utf-8")
        dataset_text = (root / "models" / "demo_dataset.py").read_text(encoding="utf-8")
        wizard_text = (root / "wizards" / "demo_reset_rebuild.py").read_text(encoding="utf-8")

        self.assertIn("demo_id = dataset.demo_company_id.id", scope_text)
        self.assertIn("control_id = dataset.control_company_id.id", scope_text)
        self.assertIn("allowed_company_ids=allowed_company_ids", scope_text)
        self.assertIn('context["allowed_company_ids"]', scope_text)

        for source in (preview_text, reset_text, rebuild_text):
            self.assertLess(
                source.find("activate_for_dataset(dataset)"),
                source.find("assert_demo_company_owned(dataset)"),
            )

        self.assertIn('"res_id": preview.id', dataset_text)
        self.assertIn('"res_id": confirmation.id', dataset_text)
        self.assertGreaterEqual(dataset_text.count("action_context_for_dataset("), 2)
        self.assertGreaterEqual(preview_text.count("action_context_for_dataset("), 2)
        self.assertGreaterEqual(wizard_text.count("action_context_for_dataset("), 2)
        self.assertIn('scope.env[\"fleetone.demo.reset.preview.wizard\"].build_preview(', wizard_text)

    def test_v29_source_compatibility_purity_contract(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / "models" / "demo_compatibility_service.py").read_text(
            encoding="utf-8"
        )
        service = self.env["fleetone.demo.compatibility.service"]
        self.assertTrue(callable(service.source_contract_issues))
        self.assertNotIn("def _dataset_runtime_scope", source)
        self.assertNotIn("reset_unlink_access_issues(dataset)", source)
        self.assertNotIn("owner_role:", source)
        self.assertNotIn('check_access("unlink")', source)
        self.assertNotIn("activate_for_dataset(dataset)", source)
        self.assertIn("producer.source_contract_issues()", source)
        self.assertIn("quick_contract.protected_child_source_issues()", source)
        self.assertIn(
            "Runtime actor/company/unlink readiness is validated separately",
            source,
        )

    def test_v29_runtime_reset_authority_is_separate(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / "models" / "demo_quick_acceptance_contract.py").read_text(
            encoding="utf-8"
        )
        contract = self.env["fleetone.demo.quick.acceptance.contract"]
        self.assertTrue(callable(contract.runtime_reset_authority_issues))
        self.assertIn("issues.extend(self.owner_role_issues())", source)
        self.assertIn("issues.extend(self.reset_unlink_access_issues(dataset))", source)
        self.assertIn(
            "issues.extend(self.runtime_reset_authority_issues(dataset))",
            source,
        )

    def test_v30_workshop_foundation_reset_truth_contract(self):
        root = Path(__file__).resolve().parents[1]
        foundation = (root / "models" / "demo_foundation_service.py").read_text(encoding="utf-8")
        composite = (root / "models" / "demo_quick_composite_phase25e5.py").read_text(encoding="utf-8")
        adapters = (root / "models" / "demo_reset_adapter_phase24b.py").read_text(encoding="utf-8")
        compatibility = (root / "models" / "demo_compatibility_service.py").read_text(encoding="utf-8")
        self.assertIn('WORKSHOP_ANCHOR_CODE = "FND-LOC-WORKSHOP"', foundation)
        self.assertIn("def migrate_v30_workshop_anchor(self):", foundation)
        self.assertIn('workshop_loc=a["FND-LOC-WORKSHOP"]', composite)
        self.assertNotIn("quick.foundationless.workshop.location", composite)
        self.assertNotIn("quick.foundationless.workshop.location", adapters)
        self.assertIn("quick_contract.reset_root_source_capability_issues()", compatibility)

    def test_safe_demo_company_factory_contract(self):
        safety = self.env["fleetone.demo.safety"]
        self.assertTrue(callable(safety.create_demo_company))

    def test_quick_reset_semantic_preflight_contract(self):
        reset = self.env["fleetone.demo.quick.transaction.reset"]
        self.assertTrue(callable(reset._assert_resettable_contract))
        self.assertTrue(callable(reset.check_unlink_access))
        adapters = self.env["fleetone.demo.reset.adapter.registry"]
        self.assertTrue(callable(adapters.check_exact_unlink_access))
        preview = self.env["fleetone.demo.reset.preview.wizard"]
        self.assertTrue(callable(preview.build_preview))

    def test_v20_validation_action_uses_current_token(self):
        source = Path(__file__).resolve().parents[1] / "models" / "demo_dataset.py"
        text = source.read_text(encoding="utf-8")
        self.assertIn('(\"validation_token\", \"=\", summary.get(\"validation_token\"))', text)
        self.assertIn('search_default_fail', text)
    def test_v21_post_reset_rebuild_handoff_contract(self):
        root = Path(__file__).resolve().parents[1]
        acceptance = (root / "models" / "demo_quick_acceptance_contract.py").read_text(encoding="utf-8")
        preview = (root / "models" / "demo_reset_preview_terminal_phase25.py").read_text(encoding="utf-8")
        rebuild = (root / "models" / "demo_rebuild_service_phase25.py").read_text(encoding="utf-8")
        self.assertIn('mode = "clean_reset"', acceptance)
        self.assertIn('expected_state = (', acceptance)
        self.assertIn('quick_contract.assert_rebuild_preview_shape(dataset)', preview)
        self.assertIn('"binding_revision": registry_by_id[s["registry_row_id"]].binding_revision', preview)
        self.assertIn('rebuild_mode == "clean_reset"', rebuild)
        self.assertIn('reset_result = reset_service.verify_reset(dataset)', rebuild)


