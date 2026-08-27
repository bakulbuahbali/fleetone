# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class fleetone_ai_predictive(models.Model):
#     _name = 'fleetone_ai_predictive.fleetone_ai_predictive'
#     _description = 'fleetone_ai_predictive.fleetone_ai_predictive'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

