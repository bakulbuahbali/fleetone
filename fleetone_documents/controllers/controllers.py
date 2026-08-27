
# -*- coding: utf-8 -*-
# from odoo import http


# class FleetoneDocuments(http.Controller):
#     @http.route('/fleetone_documents/fleetone_documents', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fleetone_documents/fleetone_documents/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fleetone_documents.listing', {
#             'root': '/fleetone_documents/fleetone_documents',
#             'objects': http.request.env['fleetone_documents.fleetone_documents'].search([]),
#         })

#     @http.route('/fleetone_documents/fleetone_documents/objects/<model("fleetone_documents.fleetone_documents"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fleetone_documents.object', {
#             'object': obj
#         })

