# -*- coding: utf-8 -*-
"""Document navigation on the canonical FleetOne Driver profile."""

from odoo import _, fields, models


class FleetoneDriver(models.Model):
    _inherit = "fleetone.driver"

    document_ids = fields.One2many(
        "fleetone.document",
        "driver_profile_id",
        string="Documents",
    )
    document_count = fields.Integer(compute="_compute_document_summary")
    document_issue_count = fields.Integer(compute="_compute_document_summary")
    nearest_document_expiry = fields.Date(compute="_compute_document_summary")

    def _compute_document_summary(self):
        document_model = self.env["fleetone.document"]
        for driver in self:
            documents = document_model.search([("driver_profile_id", "=", driver.id)])
            issues = documents.filtered(lambda d: d.needs_attention or d.compliance_state == "non_compliant")
            expiry_dates = [value for value in documents.mapped("valid_to") if value]
            driver.document_count = len(documents)
            driver.document_issue_count = len(issues)
            driver.nearest_document_expiry = min(expiry_dates) if expiry_dates else False

    def action_view_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("driver_profile_id", "=", self.id)],
            "context": {
                "default_driver_profile_id": self.id,
                "default_driver_id": self.employee_id.id if self.employee_id else False,
                "default_partner_id": self.partner_id.id if self.partner_id else False,
                "default_company_id": self.company_id.id,
                "default_document_scope": "driver",
            },
        }

    def action_view_document_issues(self):
        action = self.action_view_documents()
        action["name"] = _("Driver Document Issues")
        action["domain"] = [
            ("driver_profile_id", "=", self.id),
            "|",
            ("needs_attention", "=", True),
            ("compliance_state", "=", "non_compliant"),
        ]
        return action

    def action_create_document(self):
        action = self.action_view_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        action["target"] = "current"
        return action

