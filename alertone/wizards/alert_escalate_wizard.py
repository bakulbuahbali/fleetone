from odoo import fields, models, _
from odoo.exceptions import ValidationError


class AlertOneEscalateWizard(models.TransientModel):
    _name = 'alertone.escalate.wizard'
    _description = 'Escalate Alert'

    alert_id = fields.Many2one('alertone.alert', required=True, readonly=True)
    rule_id = fields.Many2one(related='alert_id.rule_id', readonly=True)
    current_level = fields.Integer(related='alert_id.escalation_level', readonly=True)
    escalation_rule_id = fields.Many2one(
        'alertone.escalation.rule',
        required=True,
        domain="[('rule_id', '=', rule_id), ('level', '>', current_level), ('active', '=', True)]",
    )
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if self.escalation_rule_id.rule_id != self.alert_id.rule_id:
            raise ValidationError(_('Escalation rule does not belong to the alert rule.'))
        self.alert_id._apply_escalation(self.escalation_rule_id, self.reason)
        return {'type': 'ir.actions.act_window_close'}
