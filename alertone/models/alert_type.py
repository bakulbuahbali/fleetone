from odoo import api, fields, models


class AlertOneAlertType(models.Model):
    _name = 'alertone.alert.type'
    _description = 'AlertOne Alert Type'
    _order = 'sequence, id'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    description = fields.Text(translate=True)
    active = fields.Boolean(default=True)


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code'):
                vals['code'] = vals['code'].strip().lower()
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if vals.get('code'):
            vals['code'] = vals['code'].strip().lower()
        return super().write(vals)

    _code_unique = models.Constraint(
        'UNIQUE(code)',
        'Alert type code must be unique.',
    )
