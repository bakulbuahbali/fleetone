from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class AlertOneSeverity(models.Model):
    _name = 'alertone.severity'
    _description = 'AlertOne Severity'
    _order = 'sequence, id'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    color = fields.Integer(default=0)
    level = fields.Integer(default=10, help='Higher value means more severe.')
    requires_acknowledge = fields.Boolean(default=False)
    allow_snooze = fields.Boolean(default=True)
    default_reminder_minutes = fields.Integer(default=1440)
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        'UNIQUE(code)',
        'Severity code must be unique.',
    )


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

    @api.constrains('level', 'default_reminder_minutes')
    def _check_values(self):
        for rec in self:
            if rec.level < 0 or rec.default_reminder_minutes < 0:
                raise ValidationError(_('Severity level and reminder minutes cannot be negative.'))
