
# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneBase(http.Controller):
#     @http.route('/fleetone_base/fleetone_base', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_base/fleetone_base/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_base.listing', {
#             'root': '/fleetone_base/fleetone_base',
#             'objects': http.request.env['fleetone_base.fleetone_base'].search([]),
#         })

#     @http.route('/fleetone_base/fleetone_base/objects/<model("fleetone_base.fleetone_base"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_base.object', {
#             'object': obj
#         })

