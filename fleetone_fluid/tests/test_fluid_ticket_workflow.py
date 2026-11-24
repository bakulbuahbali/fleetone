# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import tagged

from .common import FluidCommonCase


@tagged("post_install", "-at_install")
class TestFluidTicketWorkflow(FluidCommonCase):
    def test_01_ticket_gets_sequence(self):
        ticket = self.new_external_ticket()
        self.assertNotEqual(ticket.name, "New")

    def test_02_ticket_starts_draft(self):
        self.assertEqual(self.new_external_ticket().state, "draft")

    def test_03_total_cost_computes_for_external_ticket(self):
        ticket = self.new_external_ticket(quantity=3, external_unit_cost=12)
        self.assertEqual(ticket.total_cost, 36)

    def test_04_negative_quantity_is_rejected(self):
        with self.assertRaises(Exception):
            self.new_external_ticket(quantity=-1)

    def test_05_negative_external_cost_is_rejected(self):
        with self.assertRaises(Exception):
            self.new_external_ticket(external_unit_cost=-1)

    def test_06_direct_state_create_is_stripped(self):
        ticket = self.new_external_ticket(state="posted")
        self.assertEqual(ticket.state, "draft")

    def test_07_direct_state_write_is_blocked(self):
        ticket = self.new_external_ticket()
        with self.assertRaises(AccessError):
            ticket.write({"state": "posted"})

    def test_08_direct_system_evidence_write_is_blocked(self):
        ticket = self.new_external_ticket()
        with self.assertRaises(AccessError):
            ticket.write({"unit_cost": 99})

    def test_09_validate_external_ticket(self):
        ticket = self.new_external_ticket()
        ticket.action_validate()
        self.assertEqual(ticket.state, "validated")
        self.assertIn(ticket.validation_state, ("valid", "warning"))

    def test_10_business_fields_lock_after_validation(self):
        ticket = self.new_external_ticket()
        ticket.action_validate()
        with self.assertRaises(AccessError):
            ticket.write({"quantity": 5})

    def test_11_validated_ticket_can_reset_without_evidence(self):
        ticket = self.new_external_ticket()
        ticket.action_validate()
        ticket.action_reset_to_draft()
        self.assertEqual(ticket.state, "draft")

    def test_12_tag_and_untag(self):
        ticket = self.new_external_ticket()
        ticket.action_tag()
        self.assertTrue(ticket.tagged)
        ticket.action_untag()
        self.assertFalse(ticket.tagged)

    def test_13_cancel_draft_ticket(self):
        ticket = self.new_external_ticket()
        ticket.action_cancel()
        self.assertEqual(ticket.state, "cancelled")

    def test_14_post_external_ticket(self):
        ticket = self.new_external_ticket()
        ticket.action_post()
        self.assertEqual(ticket.state, "posted")
        self.assertTrue(ticket.posted_at)
        self.assertEqual(ticket.unit_cost, ticket.external_unit_cost)

    def test_15_post_is_idempotent(self):
        ticket = self.new_external_ticket()
        ticket.action_post()
        posted_at = ticket.posted_at
        ticket.action_post()
        self.assertEqual(ticket.posted_at, posted_at)

    def test_16_posted_ticket_business_edit_is_blocked(self):
        ticket = self.new_external_ticket()
        ticket.action_post()
        with self.assertRaises(AccessError):
            ticket.write({"external_reference": "CHANGED"})

    def test_17_posted_ticket_cannot_be_cancelled(self):
        ticket = self.new_external_ticket()
        ticket.action_post()
        with self.assertRaises(UserError):
            ticket.action_cancel()

    def test_18_posted_ticket_cannot_be_deleted(self):
        ticket = self.new_external_ticket()
        ticket.action_post()
        with self.assertRaises(AccessError):
            ticket.unlink()

    def test_19_copy_returns_new_draft(self):
        ticket = self.new_external_ticket(external_reference="SRC")
        clone = ticket.copy()
        self.assertEqual(clone.state, "draft")
        self.assertFalse(clone.external_reference)
        self.assertNotEqual(clone.name, ticket.name)

    def test_20_meter_required_policy_blocks_missing_meter(self):
        ticket = self.new_external_ticket()
        self.company.fleetone_fluid_require_meter = True
        with self.assertRaises(ValidationError):
            ticket.action_validate()


