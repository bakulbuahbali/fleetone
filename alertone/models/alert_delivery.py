from odoo import fields, models


class AlertOneDelivery(models.Model):
    _name = 'alertone.delivery'
    _description = 'AlertOne Notification Delivery'
    _order = 'attempted_at desc, id desc'

    alert_id = fields.Many2one('alertone.alert', required=True, index=True, ondelete='cascade')
    partner_id = fields.Many2one('res.partner', index=True, ondelete='set null')
    user_id = fields.Many2one('res.users', index=True, ondelete='set null')
    channel_id = fields.Many2one('alertone.channel', required=True, index=True, ondelete='restrict')
    event = fields.Selection(
        [
            ('create', 'Created'),
            ('reminder', 'Reminder'),
            ('escalate', 'Escalated'),
            ('resolve', 'Resolved'),
            ('reopen', 'Reopened'),
        ],
        required=True,
        default='create',
        index=True,
    )
    state = fields.Selection(
        [
            ('pending', 'Pending'),
            ('delivered', 'Delivered'),
            ('queued', 'Queued'),
            ('skipped', 'Skipped'),
            ('failed', 'Failed'),
        ],
        required=True,
        default='pending',
        index=True,
    )
    attempted_at = fields.Datetime(default=fields.Datetime.now, index=True)
    attempt_count = fields.Integer(default=0)
    digest = fields.Char(required=True, index=True)
    external_ref = fields.Char()
    error = fields.Text()

    _digest_unique = models.Constraint(
        'UNIQUE(digest)',
        'This notification delivery already exists.',
    )
