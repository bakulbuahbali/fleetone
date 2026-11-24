# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneComponent(http.Controller):
#     @http.route('/fleetone_component/fleetone_component', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_component/fleetone_component/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_component.listing', {
#             'root': '/fleetone_component/fleetone_component',
#             'objects': http.request.env['fleetone_component.fleetone_component'].search([]),
#         })

#     @http.route('/fleetone_component/fleetone_component/objects/<model("fleetone_component.fleetone_component"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_component.object', {
#             'object': obj
#         })




