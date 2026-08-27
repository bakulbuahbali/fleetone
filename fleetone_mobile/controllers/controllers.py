# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneMobile(http.Controller):
#     @http.route('/fleetone_mobile/fleetone_mobile', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_mobile/fleetone_mobile/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_mobile.listing', {
#             'root': '/fleetone_mobile/fleetone_mobile',
#             'objects': http.request.env['fleetone_mobile.fleetone_mobile'].search([]),
#         })

#     @http.route('/fleetone_mobile/fleetone_mobile/objects/<model("fleetone_mobile.fleetone_mobile"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_mobile.object', {
#             'object': obj
#         })

