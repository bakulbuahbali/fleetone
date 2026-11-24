from odoo import fields, models


class AlertOneDismissWizard(models.TransientModel):
    _name = 'alertone.dismiss.wizard'
    _description = 'Dismiss Alert'

    alert_id = fields.Many2one('alertone.alert', required=True, readonly=True)
    dismiss_reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        self.alert_id._dismiss(self.dismiss_reason)
        return {'type': 'ir.actions.act_window_close'}
