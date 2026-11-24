from odoo import fields, models, _
from odoo.exceptions import ValidationError


class AlertOneAssignWizard(models.TransientModel):
    _name = 'alertone.assign.wizard'
    _description = 'Assign Alert'

    alert_id = fields.Many2one('alertone.alert', required=True, readonly=True)
    assigned_user_id = fields.Many2one(
        'res.users', domain="[('share', '=', False)]", check_company=True
    )
    assigned_team_id = fields.Many2one('alertone.team', check_company=True)
    reason = fields.Text()

    def action_confirm(self):
        self.ensure_one()
        if not self.assigned_user_id and not self.assigned_team_id:
            raise ValidationError(_('Select an assigned user or team.'))
        self.alert_id._assign(self.assigned_user_id, self.assigned_team_id, self.reason)
        return {'type': 'ir.actions.act_window_close'}
