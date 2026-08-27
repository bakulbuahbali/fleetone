# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class fleetone_maintenance_recall(models.Model):
#     _name = 'fleetone_maintenance_recall.fleetone_maintenance_recall'
#     _description = 'fleetone_maintenance_recall.fleetone_maintenance_recall'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

