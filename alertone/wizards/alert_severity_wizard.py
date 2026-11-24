from odoo import fields, models


class AlertOneSeverityWizard(models.TransientModel):
    _name = 'alertone.severity.wizard'
    _description = 'Change AlertOne Severity'

    alert_id = fields.Many2one('alertone.alert', required=True, readonly=True, ondelete='cascade')
    severity_id = fields.Many2one('alertone.severity', required=True, ondelete='restrict')
    reason = fields.Text(required=True)

    def action_apply(self):
        self.ensure_one()
        self.alert_id._change_severity(self.severity_id, self.reason)
        return {'type': 'ir.actions.act_window_close'}
