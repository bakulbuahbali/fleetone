from datetime import timedelta

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class AlertOneSnoozeWizard(models.TransientModel):
    _name = 'alertone.snooze.wizard'
    _description = 'Snooze Alert'

    alert_id = fields.Many2one('alertone.alert', required=True, readonly=True)
    preset = fields.Selection(
        [
            ('default', 'Default Duration'),
            ('1h', '1 Hour'),
            ('4h', '4 Hours'),
            ('tomorrow', 'Tomorrow'),
            ('3d', '3 Days'),
            ('7d', '7 Days'),
            ('custom', 'Custom'),
        ],
        required=True,
        default='default',
    )
    custom_until = fields.Datetime(string='Snooze Until')
    reason = fields.Text()

    def action_confirm(self):
        self.ensure_one()
        now = fields.Datetime.now()
        default_hours = int(
            self.env['ir.config_parameter'].sudo().get_param('alertone.default_snooze_hours', '24') or 24
        )
        default_hours = max(default_hours, 1)
        mapping = {
            'default': timedelta(hours=default_hours),
            '1h': timedelta(hours=1),
            '4h': timedelta(hours=4),
            'tomorrow': timedelta(days=1),
            '3d': timedelta(days=3),
            '7d': timedelta(days=7),
        }
        if self.preset == 'custom':
            snooze_until = self.custom_until
        else:
            snooze_until = now + mapping[self.preset]
        if not snooze_until:
            raise ValidationError(_('Snooze Until is required.'))
        self.alert_id._snooze(snooze_until, self.reason)
        return {'type': 'ir.actions.act_window_close'}
