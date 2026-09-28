
# -*- coding: utf-8 -*-
"""Meaningful post-install contract tests for FleetOne Purchase.

These tests intentionally exercise FleetOne-owned semantics while leaving Odoo
Purchase/Stock as the authoritative transaction engines.
"""

from odoo import Command, fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOnePurchaseContract(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.manager_group = cls.env.ref(
            "fleetone_purchase.group_fleetone_purchase_manager"
        )
        cls.manager_group.write({"user_ids": [Command.link(cls.env.user.id)]})

        warehouse = cls.env["stock.warehouse"].search(
            [("company_id", "=", cls.company.id)], limit=1
        )
        cls.location = warehouse.lot_stock_id
        cls.location.write({"fleetone_inventory_enabled": True})

        cls.partner = cls.env["res.partner"].create(
            {"name": "FleetOne Purchase Test Vendor", "is_company": True}
        )
        cls.vendor = cls.env["fleetone.vendor"].create(
            {
                "company_id": cls.company.id,
                "code": "PUR-TEST-VENDOR",
                "partner_id": cls.partner.id,
                "is_parts_supplier": True,
            }
        )

        cls.product = cls.env["product.product"].create(
            {
                "name": "FleetOne Purchase Test Part",
                "default_code": "PUR-TEST-PART",
                "is_storable": True,
                "company_id": cls.company.id,
            }
        )
        cls.part = cls.env["fleetone.part"].create(
            {
                "company_id": cls.company.id,
                "product_id": cls.product.id,
            }
        )
        cls.part._set_state("active")

    def _po_vals(self, with_lines=True):
        values = {
            "fleetone_purchase_managed": True,
            "fleetone_vendor_id": self.vendor.id,
            "partner_id": self.partner.id,
            "fleetone_receipt_location_id": self.location.id,
        }
        if with_lines:
            values["order_line"] = [
                Command.create(
                    {
                        "fleetone_part_id": self.part.id,
                        "product_id": self.product.id,
                        "name": self.product.display_name,
                        "product_qty": 2.0,
                        "product_uom_id": self.part.uom_id.id,
                        "price_unit": 25.0,
                        "date_planned": fields.Datetime.now(),
                    }
                )
            ]
        return values

    def _create_po(self, with_lines=True):
        return self.env["purchase.order"].with_context(
            fleetone_purchase_entry=True
        ).create(self._po_vals(with_lines=with_lines))

    def test_01_draft_can_be_saved_before_lines_are_complete(self):
        po = self._create_po(with_lines=False)
        self.assertTrue(po.fleetone_purchase_managed)
        self.assertEqual(po.state, "draft")

    def test_02_full_readiness_requires_part_lines(self):
        po = self._create_po(with_lines=False)
        with self.assertRaises(ValidationError):
            po.action_fleetone_check()

    def test_03_fleetone_part_and_odoo_product_are_kept_in_sync(self):
        po = self._create_po()
        line = po.order_line.filtered(lambda row: not row.display_type)
        self.assertEqual(line.fleetone_part_id, self.part)
        self.assertEqual(line.product_id, self.part.product_id)
        self.assertEqual(line.product_uom_id, self.part.uom_id)

    def test_04_duplicate_part_is_rejected_at_issue_readiness(self):
        po = self._create_po()
        po.order_line = [
            Command.create(
                {
                    "fleetone_part_id": self.part.id,
                    "product_id": self.product.id,
                    "name": self.product.display_name,
                    "product_qty": 1.0,
                    "product_uom_id": self.part.uom_id.id,
                    "price_unit": 20.0,
                    "date_planned": fields.Datetime.now(),
                }
            )
        ]
        with self.assertRaises(ValidationError):
            po.action_fleetone_check()

    def test_05_wrong_company_or_noninventory_receipt_location_is_rejected(self):
        bad = self.env["stock.location"].create(
            {
                "name": "FleetOne Purchase Non Inventory",
                "usage": "internal",
                "company_id": self.company.id,
            }
        )
        vals = self._po_vals()
        vals["fleetone_receipt_location_id"] = bad.id
        with self.assertRaises(ValidationError):
            self.env["purchase.order"].with_context(
                fleetone_purchase_entry=True
            ).create(vals)

    def test_06_issue_po_does_not_receive_inventory(self):
        po = self._create_po()
        before = self.part.quantity_on_hand
        po.action_fleetone_issue_po()
        self.assertIn(po.state, ("purchase", "to approve"))
        self.assertEqual(self.part.quantity_on_hand, before)
        if po.state == "purchase":
            self.assertTrue(po.fleetone_issued_at)
            self.assertTrue(po.picking_ids)

    def test_07_issued_po_identity_is_immutable(self):
        po = self._create_po()
        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()
        with self.assertRaises(AccessError):
            po.write({"fleetone_freight_amount": 9.0})

    def test_08_issued_po_cannot_reset_to_draft(self):
        po = self._create_po()
        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()
        with self.assertRaises(UserError):
            po.button_draft()

    def test_09_issue_creates_receipt_defaults_without_stock_posting(self):
        po = self._create_po()
        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()
        picking = po.picking_ids[:1]
        self.assertTrue(picking)
        self.assertEqual(picking.location_dest_id, self.location)
        move = picking.move_ids.filtered("purchase_line_id")[:1]
        self.assertEqual(move.fleetone_part_id, self.part)
        self.assertTrue(move.fleetone_received_cost_initialized)

    def test_10_close_remaining_preserves_ordered_quantity(self):
        po = self._create_po()
        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()
        line = po.order_line.filtered(lambda row: not row.display_type)
        ordered = line.product_qty
        po._fleetone_close_remaining("Supplier discontinued remaining balance")
        self.assertEqual(line.product_qty, ordered)
        self.assertEqual(line.fleetone_short_closed_qty, ordered - line.qty_received)
        self.assertTrue(po.fleetone_remaining_closed)

    def test_11_managed_issued_po_cannot_be_deleted(self):
        po = self._create_po()
        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()
        with self.assertRaises(AccessError):
            po.unlink()

    def test_12_standard_purchase_order_is_not_forced_into_fleetone(self):
        standard = self.env["purchase.order"].create({"partner_id": self.partner.id})
        self.assertFalse(standard.fleetone_purchase_managed)

    def test_13_supplierinfo_remains_odoo_authority_with_fleetone_metadata(self):
        seller = self.env["product.supplierinfo"].create(
            {
                "partner_id": self.partner.id,
                "product_id": self.product.id,
                "product_tmpl_id": self.product.product_tmpl_id.id,
                "price": 17.5,
                "fleetone_vendor_id": self.vendor.id,
                "fleetone_part_id": self.part.id,
                "fleetone_warranty_days": 30,
            }
        )
        self.assertEqual(seller.partner_id, self.vendor.partner_id)
        self.assertEqual(seller.product_id, self.part.product_id)
        self.assertEqual(seller.price, 17.5)

    def test_14_purchase_transaction_type_is_reserved_by_inventory(self):
        selection = dict(
            self.env["fleetone.inventory.transaction"]._fields[
                "transaction_type"
            ].selection
        )
        self.assertIn("purchase", selection)

    def test_15_receipt_cost_defaults_to_discounted_po_unit_cost(self):
        po = self._create_po()
        line = po.order_line.filtered(lambda row: not row.display_type)
        line.write({"discount": 10.0})

        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()

        move = po.picking_ids[:1].move_ids.filtered("purchase_line_id")[:1]
        self.assertAlmostEqual(move.fleetone_received_unit_cost, 22.5, places=2)

    def test_16_issue_evidence_is_idempotent(self):
        po = self._create_po()
        po.action_fleetone_issue_po()
        if po.state == "to approve":
            po.action_fleetone_approve_issue()

        issued_at = po.fleetone_issued_at
        History = self.env["fleetone.vendor.history"]
        domain = [
            ("vendor_id", "=", self.vendor.id),
            ("event_type", "=", "purchase"),
            ("source_model", "=", po._name),
            ("source_res_id", "=", po.id),
        ]
        before = History.search_count(domain)
        po._fleetone_mark_issued()
        self.assertEqual(po.fleetone_issued_at, issued_at)
        self.assertEqual(History.search_count(domain), before)

    def test_17_purchase_user_can_use_odoo_one_step_issue_policy(self):
        self.company.po_double_validation = "one_step"
        user = self.env["res.users"].with_context(no_reset_password=True).create(
            {
                "name": "FleetOne Purchase One Step User",
                "login": "fleetone_purchase_one_step_user",
                "company_id": self.company.id,
                "company_ids": [Command.set([self.company.id])],
                "group_ids": [
                    Command.set(
                        [self.env.ref("fleetone_purchase.group_fleetone_purchase_user").id]
                    )
                ],
            }
        )
        po = self._create_po()
        po.with_user(user).action_fleetone_issue_po()
        self.assertEqual(po.state, "purchase")
        self.assertTrue(po.fleetone_issued_at)

    def test_18_generic_odoo_purchase_user_cannot_enter_fleetone_governance(self):
        generic_user = self.env["res.users"].with_context(no_reset_password=True).create(
            {
                "name": "Generic Odoo Purchase User",
                "login": "generic_odoo_purchase_user_for_fleetone_test",
                "company_id": self.company.id,
                "company_ids": [Command.set([self.company.id])],
                "group_ids": [
                    Command.set(
                        [
                            self.env.ref("base.group_user").id,
                            self.env.ref("purchase.group_purchase_user").id,
                        ]
                    )
                ],
            }
        )
        standard = self.env["purchase.order"].create({"partner_id": self.partner.id})
        with self.assertRaises(AccessError):
            standard.with_user(generic_user).write({"fleetone_purchase_managed": True})

