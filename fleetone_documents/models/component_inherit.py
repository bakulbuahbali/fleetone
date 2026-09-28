# -*- coding: utf-8 -*-
"""Document bridge for the physical Component Registry."""

from odoo import _, fields, models


class FleetoneComponentRegistry(models.Model):
    _inherit = "fleetone.component.registry"

    document_ids = fields.One2many(
        "fleetone.document",
        "component_id",
        string="Documents",
    )
    document_count = fields.Integer(compute="_compute_document_summary")
    document_issue_count = fields.Integer(compute="_compute_document_summary")

    def _compute_document_summary(self):
        for component in self:
            documents = component.document_ids
            component.document_count = len(documents)
            component.document_issue_count = len(
                documents.filtered(lambda d: d.needs_attention or d.compliance_state == "non_compliant")
            )

    def action_view_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Component Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("component_id", "=", self.id)],
            "context": {
                "default_component_id": self.id,
                "default_vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
                "default_company_id": self.company_id.id,
                "default_document_scope": "component",
            },
        }

    def action_view_document_issues(self):
        self.ensure_one()
        action = self.action_view_documents()
        action["name"] = _("Component Document Issues")
        action["domain"] = [
            ("component_id", "=", self.id),
            "|",
            ("needs_attention", "=", True),
            ("compliance_state", "=", "non_compliant"),
        ]
        return action

    def action_create_document(self):
        action = self.action_view_documents()
        action["view_mode"] = "form"
        action["views"] = [(False, "form")]
        return action

