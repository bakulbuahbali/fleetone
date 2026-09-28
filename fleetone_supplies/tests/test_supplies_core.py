
# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneSuppliesCore(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.company.id)], limit=1
        )
        if not cls.warehouse:
            cls.warehouse = cls.env["stock.warehouse"].create({
                "name": "Supplies Test Warehouse",
                "code": "F17S",
                "company_id": cls.company.id,
            })
        cls.source = cls.warehouse.lot_stock_id
        cls.source.write({"fleetone_inventory_enabled": True})
        cls.consumption = cls.env["stock.location"].create({
            "name": "FleetOne Supplies Test Consumption",
            "usage": "inventory",
            "company_id": cls.company.id,
        })
        cls.recipient = cls.env["fleetone.driver"].create({
            "name": "Supplies Test Employee",
            "company_id": cls.company.id,
            "is_driver": False,
        })
        cls.recipient.action_activate()
        cls.product = cls.env["product.product"].create({
            "name": "FleetOne Supplies Test Part",
            "default_code": "F17-PART-001",
            "is_storable": True,
            "company_id": cls.company.id,
        })
        cls.part = cls.env["fleetone.part"].create({
            "company_id": cls.company.id,
            "product_id": cls.product.id,
        })
        cls.part.action_activate()
        cls.env["stock.quant"]._update_available_quantity(
            cls.product, cls.source, 20.0
        )

    def _issue(self, quantity=3.0):
        issue = self.env["fleetone.supplies.tx"].create({
            "company_id": self.company.id,
            "source_location_id": self.source.id,
            "consumption_location_id": self.consumption.id,
            "recipient_id": self.recipient.id,
        })
        self.env["fleetone.supplies.tx.line"].create({
            "transaction_id": issue.id,
            "part_id": self.part.id,
            "quantity": quantity,
        })
        return issue

    def test_01_required_models_registered(self):
        self.assertTrue(self.env.registry.get("fleetone.supplies.tx"))
        self.assertTrue(self.env.registry.get("fleetone.supplies.tx.line"))
        self.assertTrue(self.env.registry.get("fleetone.supplies.access.mixin"))

    def test_02_document_starts_draft(self):
        self.assertEqual(self._issue().state, "draft")

    def test_03_non_draft_create_is_blocked(self):
        with self.assertRaises(AccessError):
            self.env["fleetone.supplies.tx"].create({
                "company_id": self.company.id,
                "source_location_id": self.source.id,
                "consumption_location_id": self.consumption.id,
                "recipient_id": self.recipient.id,
                "state": "posted",
            })

    def test_04_recipient_is_required_with_business_error(self):
        with self.assertRaises(ValidationError):
            self.env["fleetone.supplies.tx"].create({
                "company_id": self.company.id,
                "source_location_id": self.source.id,
                "consumption_location_id": self.consumption.id,
            })

    def test_05_zero_quantity_rejected(self):
        issue = self.env["fleetone.supplies.tx"].create({
            "source_location_id": self.source.id,
            "consumption_location_id": self.consumption.id,
            "recipient_id": self.recipient.id,
        })
        with self.assertRaises(ValidationError):
            self.env["fleetone.supplies.tx.line"].create({
                "transaction_id": issue.id,
                "part_id": self.part.id,
                "quantity": 0.0,
            })

    def test_06_duplicate_part_rejected_with_business_error(self):
        issue = self._issue()
        with self.assertRaises(ValidationError):
            self.env["fleetone.supplies.tx.line"].create({
                "transaction_id": issue.id,
                "part_id": self.part.id,
                "quantity": 1.0,
            })

    def test_07_ready_requires_stock(self):
        issue = self._issue(quantity=999.0)
        with self.assertRaises(ValidationError):
            issue.action_mark_ready()

    def test_08_ready_locks_header(self):
        issue = self._issue()
        issue.action_mark_ready()
        with self.assertRaises(AccessError):
            issue.write({"purpose": "BYPASS"})

    def test_09_ready_locks_lines(self):
        issue = self._issue()
        issue.action_mark_ready()
        with self.assertRaises(AccessError):
            issue.line_ids.write({"quantity": 4.0})

    def test_10_source_profile_is_prepared(self):
        issue = self._issue()
        issue.action_mark_ready()
        self.assertTrue(issue.line_ids.source_inventory_master_id)

    def test_11_availability_action_is_human_friendly(self):
        action = self._issue().action_check_availability()
        self.assertEqual(action.get("tag"), "display_notification")

    def test_12_stock_bridge_fields_exist(self):
        self.assertIn("fleetone_supplies_tx_id", self.env["stock.picking"]._fields)
        self.assertIn("fleetone_supplies_tx_line_id", self.env["stock.move"]._fields)
        self.assertTrue(self.env["stock.picking"]._fields["fleetone_supplies_tx_id"].readonly)
        self.assertTrue(self.env["stock.move"]._fields["fleetone_supplies_tx_line_id"].readonly)

    def test_13_inventory_transaction_type_is_reserved(self):
        selection = dict(self.env["fleetone.inventory.transaction"]._fields["transaction_type"].selection)
        self.assertIn("supplies", selection)

    def test_14_recipient_navigation_bridge_exists(self):
        self.assertIn("supplies_issue_count", self.env["fleetone.driver"]._fields)
        self.assertTrue(callable(getattr(self.recipient, "action_view_supplies_issues")))

    def test_15_cost_analytics_contract_exists(self):
        line = self.env["fleetone.supplies.tx.line"]
        self.assertIn("analytic_tag_ids", line._fields)
        self.assertEqual(line._fields["analytic_tag_ids"].comodel_name, "fleetone.cost.tag")
        self.assertIn("posted_issue_value", line._fields)
        self.assertTrue(line._fields["posted_issue_value"].store)

    def test_16_canonical_authorities_are_reused(self):
        self.assertTrue(self.env.registry.get("fleet.vehicle"))
        self.assertFalse(self.env.registry.get("fleetone.vehicle.master"))
        self.assertEqual(
            self.env["fleetone.supplies.tx"]._fields["recipient_id"].comodel_name,
            "fleetone.driver",
        )

    def test_17_draft_part_or_quantity_change_clears_readiness_evidence(self):
        issue = self._issue()
        issue.action_check_availability()
        line = issue.line_ids
        self.assertTrue(line.source_inventory_master_id)
        line.write({"quantity": 4.0})
        self.assertFalse(line.source_inventory_master_id)
        self.assertEqual(line.source_quantity_before, 0.0)
        self.assertEqual(line.source_available_before, 0.0)

    def test_18_reset_to_draft_clears_readiness_evidence(self):
        issue = self._issue()
        issue.action_mark_ready()
        self.assertTrue(issue.line_ids.source_inventory_master_id)
        issue.action_reset_to_draft()
        self.assertEqual(issue.state, "draft")
        self.assertFalse(issue.line_ids.source_inventory_master_id)
        self.assertFalse(issue.line_ids.stock_move_id)
        self.assertEqual(issue.line_ids.actual_quantity, 0.0)


