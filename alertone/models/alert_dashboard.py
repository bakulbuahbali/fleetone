from datetime import datetime, time

import pytz

from odoo import api, fields, models, _


class AlertOneDashboard(models.TransientModel):
    _name = 'alertone.dashboard'
    _description = 'AlertOne Dashboard'

    active_count = fields.Integer(compute='_compute_kpis')
    critical_count = fields.Integer(compute='_compute_kpis')
    high_count = fields.Integer(compute='_compute_kpis')
    overdue_count = fields.Integer(compute='_compute_kpis')
    acknowledged_count = fields.Integer(compute='_compute_kpis')
    snoozed_count = fields.Integer(compute='_compute_kpis')
    escalated_count = fields.Integer(compute='_compute_kpis')
    resolved_today_count = fields.Integer(compute='_compute_kpis')

    @api.depends_context('uid', 'allowed_company_ids')
    def _compute_kpis(self):
        Alert = self.env['alertone.alert']
        today = fields.Date.context_today(self)
        timezone = pytz.timezone(self.env.user.tz or 'UTC')
        start = timezone.localize(datetime.combine(today, time.min)).astimezone(pytz.UTC).replace(tzinfo=None)
        end = timezone.localize(datetime.combine(today, time.max)).astimezone(pytz.UTC).replace(tzinfo=None)
        for rec in self:
            rec.active_count = Alert.search_count([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated'])])
            rec.critical_count = Alert.search_count([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']), ('severity_code', '=', 'critical')])
            rec.high_count = Alert.search_count([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']), ('severity_code', '=', 'high')])
            rec.overdue_count = Alert.search_count([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']), ('due_datetime', '<', fields.Datetime.now())])
            rec.acknowledged_count = Alert.search_count([('state', '=', 'acknowledged')])
            rec.snoozed_count = Alert.search_count([('state', '=', 'snoozed')])
            rec.escalated_count = Alert.search_count([('state', '=', 'escalated')])
            rec.resolved_today_count = Alert.search_count([('state', '=', 'resolved'), ('resolved_at', '>=', start), ('resolved_at', '<=', end)])

    @api.model
    def action_open_dashboard(self):
        dashboard = self.create({})
        return {
            'type': 'ir.actions.act_window',
            'name': _('AlertOne Dashboard'),
            'res_model': 'alertone.dashboard',
            'res_id': dashboard.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def _alert_action(self, domain, name):
        return {
            'type': 'ir.actions.act_window',
            'name': name,
            'res_model': 'alertone.alert',
            'view_mode': 'list,kanban,form,graph,pivot',
            'domain': domain,
        }

    def action_open_active(self):
        return self._alert_action([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated'])], _('Active Alerts'))

    def action_open_critical(self):
        return self._alert_action([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']), ('severity_code', '=', 'critical')], _('Critical Alerts'))

    def action_open_high(self):
        return self._alert_action([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']), ('severity_code', '=', 'high')], _('High Alerts'))

    def action_open_overdue(self):
        return self._alert_action([('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']), ('due_datetime', '<', fields.Datetime.now())], _('Overdue Alerts'))

    def action_open_acknowledged(self):
        return self._alert_action([('state', '=', 'acknowledged')], _('Acknowledged Alerts'))

    def action_open_snoozed(self):
        return self._alert_action([('state', '=', 'snoozed')], _('Snoozed Alerts'))

    def action_open_escalated(self):
        return self._alert_action([('state', '=', 'escalated')], _('Escalated Alerts'))

    def action_open_resolved_today(self):
        today = fields.Date.context_today(self)
        timezone = pytz.timezone(self.env.user.tz or 'UTC')
        start = timezone.localize(datetime.combine(today, time.min)).astimezone(pytz.UTC).replace(tzinfo=None)
        end = timezone.localize(datetime.combine(today, time.max)).astimezone(pytz.UTC).replace(tzinfo=None)
        return self._alert_action([
            ('state', '=', 'resolved'),
            ('resolved_at', '>=', start),
            ('resolved_at', '<=', end),
        ], _('Resolved Today'))
