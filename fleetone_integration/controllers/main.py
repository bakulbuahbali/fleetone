# -*- coding: utf-8 -*-
from odoo import http
class FleetOneIntegrationController(http.Controller):
    @http.route("/fleetone/integration/health", type="http", auth="user", methods=["GET"], csrf=False)
    def health(self, **kwargs):
        return http.Response("FleetOne Integration: authenticated service available", status=200, content_type="text/plain; charset=utf-8")
