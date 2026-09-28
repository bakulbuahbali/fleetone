
# -*- coding: utf-8 -*-
from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestFleetOneAccessReview(TransactionCase):

    def setUp(self):
        super().setUp()
        self.user = self.env["res.users"].sudo().create({
            "name": "FleetOne Review User",
            "login": "fleetone-review-user",
            "email": "fleetone-review-user@example.test",
            "company_id": self.env.company.id,
            "company_ids": [Command.set([self.env.company.id])],
            "group_ids": [Command.set([self.env.ref("base.group_user").id])],
        })

    def test_review_prepare_start_complete(self):
        review = self.env["fleetone.security.access.review"].create({
            "name": "Focused Access Review",
            "company_id": self.env.company.id,
            "scope_type": "specific_users",
            "user_ids": [Command.set([self.user.id])],
        })
        self.assertNotEqual(review.code, "New")
        review.action_prepare_lines()
        self.assertEqual(len(review.line_ids), 1)
        self.assertEqual(review.line_ids.user_id, self.user)

        review.action_start()
        self.assertEqual(review.state, "in_progress")
        review.line_ids.action_mark_no_change()
        review.action_done()
        self.assertEqual(review.state, "done")
        self.assertEqual(review.progress_percent, 100.0)

    def test_snapshot_uses_effective_odoo_groups(self):
        review = self.env["fleetone.security.access.review"].create({
            "name": "Snapshot Review",
            "company_id": self.env.company.id,
            "scope_type": "specific_users",
            "user_ids": [Command.set([self.user.id])],
        })
        review.action_prepare_lines()
        self.assertTrue(review.line_ids.snapshot_group_ids)
        self.assertIn(self.env.ref("base.group_user"), review.line_ids.snapshot_group_ids)

