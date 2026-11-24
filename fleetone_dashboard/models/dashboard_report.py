# -*- coding: utf-8 -*-
from odoo import api, models


class FleetoneDashboardWorkspaceReport(models.AbstractModel):
    _name = "report.fleetone_dashboard.report_dashboard_workspace_document"
    _description = "FleetOne Dashboard Workspace Report"

    @api.model
    def _get_report_values(self, docids, data=None):
        docs=self.env["fleetone.dashboard.workspace"].browse(docids)
        data=data or {}
        payloads={doc.id: doc.get_dashboard_payload(doc.id, period=data.get("period") or doc.default_period, date_from=data.get("date_from"), date_to=data.get("date_to")) for doc in docs}
        return {"doc_ids":docs.ids,"doc_model":"fleetone.dashboard.workspace","docs":docs,"data":data,"payloads":payloads}

