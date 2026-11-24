from odoo import fields, models


class AlertOneChannel(models.Model):
    _name = 'alertone.channel'
    _description = 'AlertOne Notification Channel'
    _order = 'sequence, id'

    name = fields.Char(required=True, translate=True)
    code = fields.Selection(
        [
            ('in_app', 'In-App / Alert Center'),
            ('popup', 'Popup / Toast (Real-Time)'),
            ('mail_activity', 'Odoo Activity'),
            ('chatter', 'Chatter'),
            ('email', 'Email'),
            ('webhook', 'Webhook (Future)'),
        ],
        required=True,
        index=True,
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    description = fields.Text(translate=True)

    _code_unique = models.Constraint(
        'UNIQUE(code)',
        'Notification channel code must be unique.',
    )
