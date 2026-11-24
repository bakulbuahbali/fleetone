from ast import literal_eval
from datetime import datetime, time, timedelta
import logging

import pytz

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)


class AlertOneRule(models.Model):
    _name = 'alertone.alert.rule'
    _description = 'AlertOne Alert Rule'
    _order = 'name, id'
    _inherit = ['mail.thread']
    _check_company_auto = True

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
        help='Leave empty for a global rule.',
    )
    source_application = fields.Char(
        help='Optional application label supplied by a bridge, e.g. FleetOne.'
    )
    alert_type_id = fields.Many2one(
        'alertone.alert.type',
        required=True,
        ondelete='restrict',
        tracking=True,
    )
    default_severity_id = fields.Many2one(
        'alertone.severity',
        required=True,
        ondelete='restrict',
        tracking=True,
    )
    trigger_type = fields.Selection(
        [
            ('date', 'Date / Datetime'),
            ('condition', 'Condition (Bridge)'),
            ('event', 'Event (Bridge)'),
            ('manual', 'Manual / API'),
        ],
        required=True,
        default='manual',
        tracking=True,
    )
    model_id = fields.Many2one(
        'ir.model',
        string='Source Model',
        ondelete='cascade',
        tracking=True,
        domain="[('transient', '=', False)]",
    )
    model_name = fields.Char(related='model_id.model', store=True, readonly=True)
    date_field_id = fields.Many2one(
        'ir.model.fields',
        string='Date Field',
        ondelete='set null',
        domain="[('model_id', '=', model_id), ('ttype', 'in', ['date', 'datetime'])]",
    )
    date_field_name = fields.Char(related='date_field_id.name', store=True, readonly=True)
    domain_expression = fields.Text(
        default='[]',
        help='Safe literal Odoo domain. Arbitrary Python code is not supported.',
    )
    title_template = fields.Char(
        default='{rule_name}: {record_name}',
        help='Available placeholders: rule_name, record_name, model_name, due_date.',
    )
    message_template = fields.Text(
        default='{record_name} requires attention. Due: {due_date}.',
        help='Available placeholders: rule_name, record_name, model_name, due_date.',
    )
    recommended_action_template = fields.Text()

    assignment_strategy = fields.Selection(
        [
            ('fixed_user', 'Fixed User'),
            ('fixed_team', 'Fixed Team'),
            ('record_user', 'Source Record User'),
            ('record_manager', 'Source Record Manager'),
            ('custom_bridge', 'Custom Bridge Hook'),
        ],
        required=True,
        default='fixed_user',
    )
    assigned_user_id = fields.Many2one(
        'res.users',
        string='Default Assigned User',
        domain="[('share', '=', False)]",
        check_company=True,
    )
    assigned_team_id = fields.Many2one(
        'alertone.team',
        string='Default Assigned Team',
        check_company=True,
    )

    recipient_group_ids = fields.Many2many(
        'alertone.recipient.group',
        'alertone_rule_recipient_group_rel',
        'rule_id',
        'group_id',
        string='Recipient Groups',
        check_company=True,
    )
    recipient_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_rule_recipient_partner_rel',
        'rule_id',
        'partner_id',
        string='Additional Recipients',
    )
    recipient_channel_ids = fields.Many2many(
        'alertone.channel',
        'alertone_rule_channel_rel',
        'rule_id',
        'channel_id',
        string='Notification Channels',
    )
    acknowledgement_policy = fields.Selection(
        [('responsible_only', 'Responsible Only')],
        required=True,
        default='responsible_only',
    )

    allow_snooze = fields.Boolean(default=True)
    allow_acknowledge = fields.Boolean(default=True)
    allow_dismiss = fields.Boolean(default=True)
    allow_reopen = fields.Boolean(default=True)
    auto_resolve = fields.Boolean(
        default=False,
        help='Bridge code may use this flag when implementing a resolution hook.',
    )
    max_snooze_count = fields.Integer(default=0, help='0 means unlimited.')
    max_snooze_hours = fields.Integer(default=0, help='0 means unlimited.')
    reminder_enabled = fields.Boolean(default=True)
    reminder_interval_minutes = fields.Integer(default=1440)
    stop_reminder_on_acknowledge = fields.Boolean(default=False)
    notify_on_create = fields.Boolean(default=True)
    notify_on_reminder = fields.Boolean(default=True)
    notify_on_escalate = fields.Boolean(default=True)
    notify_on_resolve = fields.Boolean(default=True)
    evaluation_interval_minutes = fields.Integer(default=15, help='Minimum interval between evaluations of this rule.')
    next_evaluation_at = fields.Datetime(index=True, copy=False)
    evaluation_cursor_id = fields.Integer(default=0, copy=False, help='Internal batch cursor; managed by AlertOne.')

    deduplication_policy = fields.Selection(
        [('stage', 'Rule + Source + Trigger Stage + Due Value')],
        required=True,
        default='stage',
    )

    stage_ids = fields.One2many('alertone.rule.stage', 'rule_id', string='Trigger Stages', copy=True)
    escalation_rule_ids = fields.One2many(
        'alertone.escalation.rule', 'rule_id', string='Escalation Rules', copy=True
    )

    _code_unique = models.Constraint(
        'UNIQUE(code)',
        'Alert rule code must be unique.',
    )

    @api.constrains('assignment_strategy', 'assigned_user_id', 'assigned_team_id')
    def _check_assignment_configuration(self):
        for rule in self:
            if rule.assignment_strategy == 'fixed_user' and not rule.assigned_user_id:
                raise ValidationError(_('Fixed User assignment requires Default Assigned User.'))
            if rule.assignment_strategy == 'fixed_team' and not rule.assigned_team_id:
                raise ValidationError(_('Fixed Team assignment requires Default Assigned Team.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code'):
                vals['code'] = vals['code'].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if vals.get('code'):
            vals['code'] = vals['code'].strip().upper()
        evaluation_fields = {
            'active', 'trigger_type', 'model_id', 'date_field_id',
            'domain_expression', 'evaluation_interval_minutes',
        }
        if evaluation_fields & set(vals):
            vals.setdefault('evaluation_cursor_id', 0)
            vals.setdefault('next_evaluation_at', False)
        return super().write(vals)

    @api.constrains('domain_expression')
    def _check_domain_expression(self):
        for rule in self:
            rule._get_safe_domain()

    @api.constrains('trigger_type', 'model_id', 'date_field_id')
    def _check_date_rule(self):
        for rule in self:
            if rule.trigger_type == 'date':
                if not rule.model_id or not rule.date_field_id:
                    raise ValidationError(_('Date rules require Source Model and Date Field.'))
                if rule.date_field_id.model_id != rule.model_id:
                    raise ValidationError(_('Date Field must belong to the selected Source Model.'))
                if rule.date_field_id.ttype not in ('date', 'datetime'):
                    raise ValidationError(_('Date Field must be a date or datetime field.'))

    @api.constrains('max_snooze_count', 'max_snooze_hours', 'reminder_interval_minutes', 'evaluation_interval_minutes')
    def _check_non_negative_values(self):
        for rule in self:
            if (rule.max_snooze_count < 0 or rule.max_snooze_hours < 0
                    or rule.reminder_interval_minutes < 0):
                raise ValidationError(_('Snooze and reminder values cannot be negative.'))
            if rule.evaluation_interval_minutes <= 0:
                raise ValidationError(_('Rule evaluation interval must be greater than zero.'))

    def _get_safe_domain(self):
        self.ensure_one()
        expression = (self.domain_expression or '[]').strip()
        try:
            domain = literal_eval(expression)
        except (ValueError, SyntaxError) as exc:
            raise ValidationError(_('Invalid domain literal: %s', exc)) from exc
        if not isinstance(domain, (list, tuple)):
            raise ValidationError(_('Domain must be a list or tuple.'))
        return list(domain)

    def _format_template(self, template, record, due_value=None):
        self.ensure_one()
        values = {
            'rule_name': self.name or '',
            'record_name': record.display_name or '',
            'model_name': self.model_name or record._name,
            'due_date': fields.Datetime.to_string(due_value) if isinstance(due_value, datetime)
                        else fields.Date.to_string(due_value) if due_value else '',
        }
        try:
            return (template or '').format_map(values)
        except (KeyError, ValueError) as exc:
            _logger.warning('AlertOne template formatting failed for rule %s: %s', self.code, exc)
            return template or ''

    def _get_alert_assignee(self, record, stage=False):
        """Bridge hook. Return (assigned_user, assigned_team)."""
        self.ensure_one()
        if stage and stage.assigned_user_id:
            return stage.assigned_user_id, stage.assigned_team_id
        if stage and stage.assigned_team_id:
            return self.env['res.users'], stage.assigned_team_id
        if self.assignment_strategy == 'fixed_team':
            return self.env['res.users'], self.assigned_team_id
        if self.assignment_strategy in ('record_user', 'record_manager'):
            record_user = self.env['res.users']
            for fname in ('user_id', 'responsible_user_id', 'assigned_user_id'):
                field = record._fields.get(fname)
                if field and field.type == 'many2one' and field.comodel_name == 'res.users' and record[fname]:
                    record_user = record[fname]
                    break
            if self.assignment_strategy == 'record_user' and record_user:
                return record_user, self.env['alertone.team']
            if self.assignment_strategy == 'record_manager' and record_user:
                employee_field = record_user._fields.get('employee_id')
                if employee_field and record_user.employee_id:
                    employee = record_user.employee_id
                    parent_field = employee._fields.get('parent_id')
                    if parent_field and employee.parent_id and 'user_id' in employee.parent_id._fields and employee.parent_id.user_id:
                        return employee.parent_id.user_id, self.env['alertone.team']
        return self.assigned_user_id, self.assigned_team_id

    def _get_recipient_configuration(self, stage=False):
        self.ensure_one()
        groups = self.recipient_group_ids
        partners = self.recipient_partner_ids
        channels = self.recipient_channel_ids
        if stage:
            groups |= stage.recipient_group_ids
            partners |= stage.recipient_partner_ids
            if stage.recipient_channel_ids:
                channels = stage.recipient_channel_ids
        if not channels:
            channels = groups.mapped('default_channel_ids')
        return groups, partners, channels

    def _build_alert_values(self, record, stage=False, due_value=None, trigger_datetime=None):
        self.ensure_one()
        assigned_user, assigned_team = self._get_alert_assignee(record, stage=stage)
        groups, partners, channels = self._get_recipient_configuration(stage=stage)
        severity = stage.severity_id if stage and stage.severity_id else self.default_severity_id
        company = self.company_id
        if 'company_id' in record._fields and record.company_id:
            company = record.company_id
        company = company or self.env.company

        due_dt = self._value_to_datetime(due_value) if due_value else False
        reminder_minutes = 0
        if self.reminder_enabled:
            reminder_minutes = (
                stage.reminder_interval_minutes
                if stage and stage.reminder_interval_minutes
                else self.reminder_interval_minutes or severity.default_reminder_minutes
            )
        next_reminder = False
        if reminder_minutes:
            next_reminder = fields.Datetime.now() + timedelta(minutes=reminder_minutes)

        stage_token = stage.code if stage else 'DEFAULT'
        due_token = fields.Datetime.to_string(due_dt) if due_dt else 'NO_DUE'
        dedup_key = f'{self.code}:{record._name}:{record.id}:{stage_token}:{due_token}'

        owner_user = assigned_user or assigned_team.manager_id or self.assigned_user_id

        return {
            'name': self._format_template(self.title_template, record, due_value),
            'rule_id': self.id,
            'rule_stage_id': stage.id if stage else False,
            'alert_type_id': self.alert_type_id.id,
            'severity_id': severity.id,
            'source_application': self.source_application,
            'res_model': record._name,
            'res_id': record.id,
            'res_name': record.display_name,
            'company_id': company.id,
            'owner_user_id': owner_user.id or False,
            'assigned_user_id': assigned_user.id or False,
            'assigned_team_id': assigned_team.id or False,
            'recipient_group_ids': [(6, 0, groups.ids)],
            'direct_recipient_partner_ids': [(6, 0, partners.ids)],
            'channel_ids': [(6, 0, channels.ids)],
            'trigger_datetime': trigger_datetime or fields.Datetime.now(),
            'due_datetime': due_dt,
            'next_reminder_datetime': next_reminder,
            'alert_message': self._format_template(self.message_template, record, due_value),
            'recommended_action': self._format_template(self.recommended_action_template, record, due_value),
            'dedup_key': dedup_key,
            'state': 'active',
        }

    @api.model
    def _value_to_datetime(self, value):
        if not value:
            return False
        if isinstance(value, datetime):
            return fields.Datetime.to_datetime(value)
        date_value = fields.Date.to_date(value)
        # Date-only fields are evaluated at 08:00 in the current Odoo user's
        # timezone, then normalized to naive UTC as Odoo stores datetimes.
        tz = pytz.timezone(self.env.user.tz or 'UTC')
        local_dt = tz.localize(datetime.combine(date_value, time(hour=8, minute=0)))
        return local_dt.astimezone(pytz.UTC).replace(tzinfo=None)

    def _get_stage_trigger_datetime(self, stage, due_value):
        self.ensure_one()
        due_dt = self._value_to_datetime(due_value)
        if stage.offset_unit == 'hours':
            return due_dt - timedelta(hours=stage.offset_value)
        return due_dt - timedelta(days=stage.offset_value)

    def _select_current_stage(self, due_value, now=None):
        self.ensure_one()
        now = now or fields.Datetime.now()
        triggered = []
        for stage in self.stage_ids.filtered('active'):
            trigger_dt = self._get_stage_trigger_datetime(stage, due_value)
            if trigger_dt <= now:
                triggered.append((trigger_dt, stage))
        if not triggered:
            return self.env['alertone.rule.stage'], False
        trigger_dt, stage = max(triggered, key=lambda item: (item[0], item[1].sequence, item[1].id))
        return stage, trigger_dt

    def _create_alert_for_record(self, record, stage=False, due_value=None, trigger_datetime=None):
        self.ensure_one()
        vals = self._build_alert_values(record, stage=stage, due_value=due_value, trigger_datetime=trigger_datetime)
        existing = self.env['alertone.alert'].sudo().search([('dedup_key', '=', vals['dedup_key'])], limit=1)
        if existing:
            return existing

        # Keep one current open alert per rule/source by cancelling previous trigger stages.
        previous = self.env['alertone.alert'].sudo().search([
            ('rule_id', '=', self.id),
            ('res_model', '=', record._name),
            ('res_id', '=', record.id),
            ('state', 'in', ['new', 'active', 'acknowledged', 'snoozed', 'escalated']),
        ])
        if previous:
            previous.with_context(alertone_skip_notifications=True)._system_cancel(
                _('Superseded by a newer AlertOne trigger stage.')
            )

        return self.env['alertone.alert'].sudo().create(vals)

    def _evaluate_rule(self):
        self.ensure_one()
        if not self.active or self.trigger_type != 'date':
            return self.env['alertone.alert']
        if not self.model_name or self.model_name not in self.env:
            _logger.warning('AlertOne rule %s references unavailable model %s', self.code, self.model_name)
            return self.env['alertone.alert']

        now = fields.Datetime.now()
        if self.next_evaluation_at and self.next_evaluation_at > now:
            return self.env['alertone.alert']

        source_model = self.env[self.model_name].sudo().with_context(active_test=True)
        domain = self._get_safe_domain()
        if self.date_field_name:
            domain = list(domain) + [(self.date_field_name, '!=', False)]
        if self.company_id and 'company_id' in source_model._fields:
            domain.append(('company_id', '=', self.company_id.id))
        if self.evaluation_cursor_id:
            domain.append(('id', '>', self.evaluation_cursor_id))

        batch_size = int(self.env['ir.config_parameter'].sudo().get_param('alertone.batch_size', '500') or 500)
        batch_size = max(1, min(batch_size, 10000))
        records = source_model.search(domain, order='id', limit=batch_size)
        alerts = self.env['alertone.alert']

        for record in records:
            try:
                due_value = record[self.date_field_name]
                if not due_value:
                    continue
                if self.stage_ids.filtered('active'):
                    stage, trigger_dt = self._select_current_stage(due_value, now=now)
                    if not stage:
                        continue
                else:
                    stage = self.env['alertone.rule.stage']
                    trigger_dt = self._value_to_datetime(due_value)
                    if trigger_dt > now:
                        continue
                alerts |= self._create_alert_for_record(
                    record,
                    stage=stage,
                    due_value=due_value,
                    trigger_datetime=trigger_dt,
                )
            except Exception:
                _logger.exception('AlertOne failed evaluating rule %s for %s,%s', self.code, record._name, record.id)

        vals = {'next_evaluation_at': now + timedelta(minutes=max(self.evaluation_interval_minutes, 1))}
        if records and len(records) >= batch_size:
            vals['evaluation_cursor_id'] = records[-1].id
        else:
            vals['evaluation_cursor_id'] = 0
        self.sudo().write(vals)
        return alerts

    @api.model
    def _cron_evaluate_rules(self):
        rules = self.sudo().search([('active', '=', True), ('trigger_type', '=', 'date')])
        for rule in rules:
            try:
                rule._evaluate_rule()
            except Exception:
                _logger.exception('AlertOne rule evaluation failed for %s', rule.code)
        return True


class AlertOneRuleStage(models.Model):
    _name = 'alertone.rule.stage'
    _description = 'AlertOne Rule Trigger Stage'
    _order = 'sequence, id'
    _check_company_auto = True

    rule_id = fields.Many2one('alertone.alert.rule', required=True, index=True, ondelete='cascade')
    company_id = fields.Many2one(related='rule_id.company_id', store=True, readonly=True)
    name = fields.Char(required=True)
    code = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    offset_value = fields.Integer(
        default=0,
        help='Positive = before due date/time, 0 = at due, negative = after due.',
    )
    offset_unit = fields.Selection(
        [('days', 'Days'), ('hours', 'Hours')],
        required=True,
        default='days',
    )
    severity_id = fields.Many2one('alertone.severity', ondelete='restrict')
    assigned_user_id = fields.Many2one(
        'res.users', domain="[('share', '=', False)]", check_company=True
    )
    assigned_team_id = fields.Many2one('alertone.team', check_company=True)
    recipient_group_ids = fields.Many2many(
        'alertone.recipient.group',
        'alertone_stage_recipient_group_rel',
        'stage_id',
        'group_id',
        check_company=True,
    )
    recipient_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_stage_recipient_partner_rel',
        'stage_id',
        'partner_id',
    )
    recipient_channel_ids = fields.Many2many(
        'alertone.channel',
        'alertone_stage_channel_rel',
        'stage_id',
        'channel_id',
    )
    reminder_interval_minutes = fields.Integer(default=0)

    _rule_code_unique = models.Constraint(
        'UNIQUE(rule_id, code)',
        'Trigger stage code must be unique inside an alert rule.',
    )

    @api.constrains('reminder_interval_minutes')
    def _check_reminder_interval(self):
        for rec in self:
            if rec.reminder_interval_minutes < 0:
                raise ValidationError(_('Stage reminder interval cannot be negative.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code'):
                vals['code'] = vals['code'].strip().upper()
        records = super().create(vals_list)
        records.mapped('rule_id').sudo().write({'evaluation_cursor_id': 0, 'next_evaluation_at': False})
        return records

    def write(self, vals):
        vals = dict(vals)
        if vals.get('code'):
            vals['code'] = vals['code'].strip().upper()
        rules = self.mapped('rule_id')
        result = super().write(vals)
        rules.sudo().write({'evaluation_cursor_id': 0, 'next_evaluation_at': False})
        return result

    def unlink(self):
        rules = self.mapped('rule_id')
        result = super().unlink()
        rules.sudo().write({'evaluation_cursor_id': 0, 'next_evaluation_at': False})
        return result


class AlertOneEscalationRule(models.Model):
    _name = 'alertone.escalation.rule'
    _description = 'AlertOne Escalation Rule'
    _order = 'level, sequence, id'
    _check_company_auto = True

    name = fields.Char(required=True)
    rule_id = fields.Many2one('alertone.alert.rule', required=True, index=True, ondelete='cascade')
    company_id = fields.Many2one(related='rule_id.company_id', store=True, readonly=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    level = fields.Integer(required=True, default=1)
    delay_value = fields.Integer(default=0, help='Signed offset relative to due time. Negative values escalate before due time.')
    delay_unit = fields.Selection([('minutes', 'Minutes'), ('hours', 'Hours'), ('days', 'Days')], required=True, default='minutes')
    notify_email = fields.Boolean(default=False)
    create_activity = fields.Boolean(default=False)
    severity_id = fields.Many2one('alertone.severity', ondelete='restrict')
    assign_user_id = fields.Many2one(
        'res.users', string='Assign User', domain="[('share', '=', False)]", check_company=True
    )
    assign_team_id = fields.Many2one('alertone.team', string='Assign Team', check_company=True)
    recipient_mode = fields.Selection(
        [('keep', 'Keep'), ('add', 'Add'), ('replace', 'Replace')],
        required=True,
        default='add',
    )
    recipient_group_ids = fields.Many2many(
        'alertone.recipient.group',
        'alertone_escalation_recipient_group_rel',
        'escalation_id',
        'group_id',
        check_company=True,
    )
    recipient_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_escalation_recipient_partner_rel',
        'escalation_id',
        'partner_id',
    )
    recipient_channel_ids = fields.Many2many(
        'alertone.channel',
        'alertone_escalation_channel_rel',
        'escalation_id',
        'channel_id',
    )

    _rule_level_unique = models.Constraint(
        'UNIQUE(rule_id, level)',
        'Escalation level must be unique inside an alert rule.',
    )

    @api.constrains('level')
    def _check_level(self):
        for rec in self:
            if rec.level <= 0:
                raise ValidationError(_('Escalation level must be greater than zero.'))
