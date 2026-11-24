
# -*- coding: utf-8 -*-
"""PWA shell routes. Business operations remain in the secured Mobile API."""

from odoo import http, _
from odoo.exceptions import AccessError
from odoo.http import request
from odoo.tools import file_open

from ..models.common import require_mobile_user


def _static_text(*parts):
    """Read a text asset through Odoo 19's addons-path aware file API.

    ``get_module_resource`` was removed from ``odoo.modules.module`` in
    Odoo 19. Using ``file_open`` keeps resource lookup inside configured
    addon paths and works on both Windows and POSIX deployments.
    """
    resource = "/".join(("fleetone_mobile", *parts))
    try:
        with file_open(resource, mode="r", filter_ext=(".js", ".json")) as stream:
            return stream.read()
    except (FileNotFoundError, ValueError) as exc:
        raise AccessError(_("FleetOne Mobile static asset was not found.")) from exc


class FleetOneMobilePWA(http.Controller):

    @http.route("/fleetone/mobile/app", type="http", auth="user", methods=["GET"], csrf=False)
    def mobile_app(self, **kwargs):
        require_mobile_user(request.env)
        return request.render("fleetone_mobile.mobile_app_shell", {
            "mobile_user_name": request.env.user.display_name,
            "mobile_company_name": request.env.company.display_name,
        })

    @http.route("/fleetone/mobile/sw.js", type="http", auth="public", methods=["GET"], csrf=False)
    def service_worker(self, **kwargs):
        content = _static_text("static", "src", "js", "sw.js")
        return request.make_response(content, headers=[
            ("Content-Type", "application/javascript; charset=utf-8"),
            ("Cache-Control", "no-cache, no-store, must-revalidate"),
            ("Service-Worker-Allowed", "/fleetone/mobile/"),
        ])

    @http.route("/fleetone/mobile/manifest.webmanifest", type="http", auth="public", methods=["GET"], csrf=False)
    def web_manifest(self, **kwargs):
        content = _static_text("static", "manifest", "webmanifest.json")
        return request.make_response(content, headers=[
            ("Content-Type", "application/manifest+json; charset=utf-8"),
            ("Cache-Control", "public, max-age=3600"),
        ])

