# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneCost(http.Controller):
#     @http.route('/fleetone_cost/fleetone_cost', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_cost/fleetone_cost/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_cost.listing', {
#             'root': '/fleetone_cost/fleetone_cost',
#             'objects': http.request.env['fleetone_cost.fleetone_cost'].search([]),
#         })

#     @http.route('/fleetone_cost/fleetone_cost/objects/<model("fleetone_cost.fleetone_cost"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_cost.object', {
#             'object': obj
#         })


