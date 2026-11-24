from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # Boolean notification settings are persisted explicitly as the strings
    # 'True'/'False'.  We intentionally do not use config_parameter= on these
    # booleans because an absent parameter must mean the product default (True),
    # while an administrator must still be able to persist an explicit False.
    alertone_enable_popup = fields.Boolean(
        string='Enable AlertOne Popup / Toast',
        default=True,
        help='Allow real-time AlertOne popup notifications in the Odoo web client for logged-in internal users.',
    )
    alertone_enable_email = fields.Boolean(
        string='Enable AlertOne Email',
        default=True,
    )
    alertone_enable_activity = fields.Boolean(
        string='Enable AlertOne Activities',
        default=True,
    )
    alertone_enable_chatter = fields.Boolean(
        string='Enable AlertOne Chatter Logging',
        default=True,
    )
    alertone_default_snooze_hours = fields.Integer(
        string='Default Snooze Hours',
        config_parameter='alertone.default_snooze_hours',
        default=24,
    )
    alertone_retention_months = fields.Integer(
        string='Archive Closed Alerts After',
        config_parameter='alertone.retention_months',
        default=0,
        help='Months before closed alerts are archived. 0 disables automatic archiving.',
    )
    alertone_batch_size = fields.Integer(
        string='Rule Evaluation Batch Size',
        config_parameter='alertone.batch_size',
        default=500,
    )


    @api.model
    def get_values(self):
        res = super().get_values()
        icp = self.env['ir.config_parameter'].sudo()

        def _get_bool(key, default=True):
            raw = icp.get_param(key, 'True' if default else 'False')
            if isinstance(raw, bool):
                return raw
            return str(raw).strip().lower() in ('1', 'true', 'yes', 'on')

        res.update({
            'alertone_enable_popup': _get_bool('alertone.enable_popup', True),
            'alertone_enable_email': _get_bool('alertone.enable_email', True),
            'alertone_enable_activity': _get_bool('alertone.enable_activity', True),
            'alertone_enable_chatter': _get_bool('alertone.enable_chatter', True),
        })
        return res

    def set_values(self):
        super().set_values()
        icp = self.env['ir.config_parameter'].sudo()
        icp.set_param('alertone.enable_popup', 'True' if self.alertone_enable_popup else 'False')
        icp.set_param('alertone.enable_email', 'True' if self.alertone_enable_email else 'False')
        icp.set_param('alertone.enable_activity', 'True' if self.alertone_enable_activity else 'False')
        icp.set_param('alertone.enable_chatter', 'True' if self.alertone_enable_chatter else 'False')

    @api.constrains('alertone_default_snooze_hours', 'alertone_retention_months', 'alertone_batch_size')
    def _check_alertone_settings(self):
        for rec in self:
            if rec.alertone_default_snooze_hours < 0:
                raise ValidationError(_('Default Snooze Hours cannot be negative.'))
            if rec.alertone_retention_months < 0:
                raise ValidationError(_('Closed Alert Retention cannot be negative.'))
            if rec.alertone_batch_size <= 0 or rec.alertone_batch_size > 10000:
                raise ValidationError(_('Rule Evaluation Batch Size must be between 1 and 10,000.'))
