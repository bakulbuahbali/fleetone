# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneAiPredictive(http.Controller):
#     @http.route('/fleetone_ai_predictive/fleetone_ai_predictive', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_ai_predictive/fleetone_ai_predictive/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_ai_predictive.listing', {
#             'root': '/fleetone_ai_predictive/fleetone_ai_predictive',
#             'objects': http.request.env['fleetone_ai_predictive.fleetone_ai_predictive'].search([]),
#         })

#     @http.route('/fleetone_ai_predictive/fleetone_ai_predictive/objects/<model("fleetone_ai_predictive.fleetone_ai_predictive"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_ai_predictive.object', {
#             'object': obj
#         })

