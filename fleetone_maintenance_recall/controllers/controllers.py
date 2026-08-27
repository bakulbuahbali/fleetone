# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneMaintenanceRecall(http.Controller):
#     @http.route('/fleetone_maintenance_recall/fleetone_maintenance_recall', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_maintenance_recall/fleetone_maintenance_recall/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_maintenance_recall.listing', {
#             'root': '/fleetone_maintenance_recall/fleetone_maintenance_recall',
#             'objects': http.request.env['fleetone_maintenance_recall.fleetone_maintenance_recall'].search([]),
#         })

#     @http.route('/fleetone_maintenance_recall/fleetone_maintenance_recall/objects/<model("fleetone_maintenance_recall.fleetone_maintenance_recall"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_maintenance_recall.object', {
#             'object': obj
#         })

