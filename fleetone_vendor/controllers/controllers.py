
# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneVendor(http.Controller):
#     @http.route('/fleetone_vendor/fleetone_vendor', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_vendor/fleetone_vendor/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_vendor.listing', {
#             'root': '/fleetone_vendor/fleetone_vendor',
#             'objects': http.request.env['fleetone_vendor.fleetone_vendor'].search([]),
#         })

#     @http.route('/fleetone_vendor/fleetone_vendor/objects/<model("fleetone_vendor.fleetone_vendor"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_vendor.object', {
#             'object': obj
#         })


