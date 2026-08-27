# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.exceptions import AccessError, ValidationError
class FleetOneIntegrationWebhookController(http.Controller):
    @http.route("/fleetone/integration/webhook/<string:webhook_key>", type="http", auth="public", methods=["POST"], csrf=False, save_session=False)
    def webhook(self, webhook_key, **kwargs):
        Channel=request.env["fleetone.integration.channel"].sudo()
        channel=Channel.search([("webhook_key","=",webhook_key)],limit=1)
        if not channel:
            return request.make_response("Not found", status=404)
        body=request.httprequest.get_data(cache=False, as_text=False)
        headers={key:value for key,value in request.httprequest.headers.items()}
        try:
            event,created=channel._ingest_webhook(body,headers)
        except AccessError as exc:
            return request.make_json_response({"ok": False, "error": str(exc)}, status=401)
        except ValidationError as exc:
            return request.make_json_response({"ok": False, "error": str(exc)}, status=400)
        return request.make_json_response({"ok":True,"event":event.name,"created":created},status=202 if created else 200)
