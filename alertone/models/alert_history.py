from odoo import fields, models


class AlertOneHistory(models.Model):
    _name = 'alertone.alert.history'
    _description = 'AlertOne Alert History'
    _order = 'event_datetime desc, id desc'

    alert_id = fields.Many2one(
        'alertone.alert',
        required=True,
        index=True,
        ondelete='cascade',
    )
    event_type = fields.Selection(
        [
            ('created', 'Created'),
            ('activated', 'Activated'),
            ('acknowledged', 'Acknowledged'),
            ('snoozed', 'Snoozed'),
            ('snooze_expired', 'Snooze Expired'),
            ('reminder_sent', 'Reminder Sent'),
            ('escalated', 'Escalated'),
            ('assigned', 'Assigned'),
            ('reassigned', 'Reassigned'),
            ('severity_changed', 'Severity Changed'),
            ('recipients_refreshed', 'Recipients Refreshed'),
            ('delivery_sent', 'Delivery Sent'),
            ('delivery_failed', 'Delivery Failed'),
            ('resolved', 'Resolved'),
            ('dismissed', 'Dismissed'),
            ('expired', 'Expired'),
            ('cancelled', 'Cancelled'),
            ('reopened', 'Reopened'),
        ],
        required=True,
        index=True,
    )
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True)
    user_id = fields.Many2one('res.users', default=lambda self: self.env.user, index=True)
    old_state = fields.Char()
    new_state = fields.Char()
    old_severity_id = fields.Many2one('alertone.severity', ondelete='set null')
    new_severity_id = fields.Many2one('alertone.severity', ondelete='set null')
    note = fields.Text()
    metadata = fields.Text(help='Optional compact technical metadata for audit/debugging.')
