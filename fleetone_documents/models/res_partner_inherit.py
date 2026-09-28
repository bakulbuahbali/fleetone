# -*- coding: utf-8 -*-
"""Partner/vendor document navigation.

The document model already had ``partner_id`` in the active source.  This file
makes that original relation usable from the Vendor/Contact side.
"""

from odoo import _, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    fleetone_document_ids = fields.One2many(
        "fleetone.document",
        "partner_id",
        string="FleetOne Documents",
    )
    fleetone_document_count = fields.Integer(compute="_compute_fleetone_document_summary")
    fleetone_document_issue_count = fields.Integer(compute="_compute_fleetone_document_summary")

    def _compute_fleetone_document_summary(self):
        for partner in self:
            documents = partner.fleetone_document_ids
            partner.fleetone_document_count = len(documents)
            partner.fleetone_document_issue_count = len(
                documents.filtered(lambda d: d.needs_attention or d.compliance_state == "non_compliant")
            )

    def action_view_fleetone_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Partner Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
            "context": {
                "default_partner_id": self.id,
                "default_company_id": self.company_id.id if self.company_id else self.env.company.id,
                "default_document_scope": "vendor" if self.fleetone_is_fleet_partner else "other",
            },
        }

    def action_view_fleetone_document_issues(self):
        self.ensure_one()
        action = self.action_view_fleetone_documents()
        action["name"] = _("Partner Document Issues")
        action["domain"] = [
            ("partner_id", "=", self.id),
            "|",
            ("needs_attention", "=", True),
            ("compliance_state", "=", "non_compliant"),
        ]
        return action

