from odoo import fields, models


class AlertOneResolveWizard(models.TransientModel):
    _name = 'alertone.resolve.wizard'
    _description = 'Resolve Alert'

    alert_id = fields.Many2one('alertone.alert', required=True, readonly=True)
    resolution_code = fields.Char()
    resolution_note = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        self.alert_id._resolve(self.resolution_note, self.resolution_code)
        return {'type': 'ir.actions.act_window_close'}
