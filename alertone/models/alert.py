from datetime import timedelta
from dateutil.relativedelta import relativedelta
import logging

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

_logger = logging.getLogger(__name__)


OPEN_STATES = ['new', 'active', 'acknowledged', 'snoozed', 'escalated']
CLOSED_STATES = ['resolved', 'dismissed', 'expired', 'cancelled']


class AlertOneAlert(models.Model):
    _name = 'alertone.alert'
    _description = 'AlertOne Alert'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'severity_level desc, due_datetime asc, id desc'
    _check_company_auto = True

    name = fields.Char(required=True, tracking=True)
    reference = fields.Char(default='New', readonly=True, copy=False, index=True, tracking=True)
    active = fields.Boolean(default=True)

    rule_id = fields.Many2one('alertone.alert.rule', index=True, ondelete='set null', tracking=True)
    rule_stage_id = fields.Many2one('alertone.rule.stage', index=True, ondelete='set null')
    alert_type_id = fields.Many2one('alertone.alert.type', required=True, ondelete='restrict', tracking=True)
    severity_id = fields.Many2one('alertone.severity', required=True, ondelete='restrict', tracking=True)
    severity_code = fields.Char(related='severity_id.code', store=True, index=True)
    severity_level = fields.Integer(related='severity_id.level', store=True, index=True)
    source_application = fields.Char(index=True)

    res_model = fields.Char(string='Source Model', index=True)
    res_id = fields.Integer(string='Source Record ID', index=True)
    res_name = fields.Char(string='Source Record', index=True)

    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, index=True)
    owner_user_id = fields.Many2one(
        'res.users', string='Owner', default=lambda self: self.env.user,
        domain="[('share', '=', False)]", check_company=True, tracking=True,
    )
    assigned_user_id = fields.Many2one(
        'res.users', string='Assigned To', domain="[('share', '=', False)]",
        check_company=True, tracking=True, default=lambda self: self.env.user,
    )
    assigned_team_id = fields.Many2one('alertone.team', check_company=True, tracking=True)

    recipient_group_ids = fields.Many2many(
        'alertone.recipient.group',
        'alertone_alert_recipient_group_rel',
        'alert_id', 'group_id',
        string='Recipient Groups', check_company=True,
    )
    direct_recipient_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_alert_direct_recipient_partner_rel',
        'alert_id', 'partner_id',
        string='Direct Recipients',
        help='Direct recipients configured on this alert before Recipient Group expansion.',
    )
    recipient_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_alert_recipient_partner_rel',
        'alert_id', 'partner_id',
        string='Recipient Snapshot', readonly=True,
        help='Immutable-by-default snapshot of actual Contacts receiving this alert.',
    )
    recipient_snapshot_at = fields.Datetime(
        string='Recipient Snapshot At', readonly=True, copy=False, index=True,
    )
    channel_ids = fields.Many2many(
        'alertone.channel',
        'alertone_alert_channel_rel',
        'alert_id', 'channel_id',
        string='Notification Channels',
    )

    state = fields.Selection(
        [
            ('new', 'New'),
            ('active', 'Active'),
            ('acknowledged', 'Acknowledged'),
            ('snoozed', 'Snoozed'),
            ('escalated', 'Escalated'),
            ('resolved', 'Resolved'),
            ('dismissed', 'Dismissed'),
            ('expired', 'Expired'),
            ('cancelled', 'Cancelled'),
        ],
        required=True,
        default='active',
        index=True,
        tracking=True,
    )
    is_closed = fields.Boolean(compute='_compute_flags', store=True, index=True)
    is_overdue = fields.Boolean(compute='_compute_runtime_flags', search='_search_is_overdue')
    age_days = fields.Integer(compute='_compute_runtime_flags')
    can_acknowledge = fields.Boolean(compute='_compute_user_actions')
    can_snooze = fields.Boolean(compute='_compute_user_actions')
    can_wake = fields.Boolean(compute='_compute_user_actions')
    can_supervise = fields.Boolean(compute='_compute_user_actions')

    trigger_datetime = fields.Datetime(default=fields.Datetime.now, index=True)
    due_datetime = fields.Datetime(index=True, tracking=True)
    next_reminder_datetime = fields.Datetime(index=True)
    snooze_until = fields.Datetime(index=True, tracking=True)
    expires_at = fields.Datetime(index=True)

    acknowledged_by = fields.Many2one('res.users', readonly=True)
    acknowledged_at = fields.Datetime(readonly=True)
    resolved_by = fields.Many2one('res.users', readonly=True)
    resolved_at = fields.Datetime(readonly=True)
    dismissed_by = fields.Many2one('res.users', readonly=True)
    dismissed_at = fields.Datetime(readonly=True)
    escalated_at = fields.Datetime(readonly=True)

    snooze_count = fields.Integer(default=0, readonly=True)
    snooze_reason = fields.Text(readonly=True)
    escalation_level = fields.Integer(default=0, readonly=True, index=True)

    alert_message = fields.Text(string='Description')
    recommended_action = fields.Text()
    resolution_code = fields.Char(readonly=True)
    resolution_note = fields.Text(readonly=True)
    dismiss_reason = fields.Text(readonly=True)

    dedup_key = fields.Char(index=True, copy=False)

    history_ids = fields.One2many('alertone.alert.history', 'alert_id', string='History', readonly=True)
    history_count = fields.Integer(compute='_compute_counts')
    delivery_ids = fields.One2many('alertone.delivery', 'alert_id', string='Deliveries', readonly=True)
    delivery_count = fields.Integer(compute='_compute_counts')

    _reference_unique = models.Constraint(
        'UNIQUE(reference)',
        'Alert reference must be unique.',
    )
    _dedup_unique = models.Constraint(
        'UNIQUE(dedup_key)',
        'An alert with the same deduplication key already exists.',
    )

    @api.depends('state')
    def _compute_flags(self):
        for rec in self:
            rec.is_closed = rec.state in CLOSED_STATES

    def _compute_runtime_flags(self):
        now = fields.Datetime.now()
        today = fields.Date.context_today(self)
        for rec in self:
            rec.is_overdue = bool(rec.due_datetime and rec.due_datetime < now and rec.state not in CLOSED_STATES)
            create_date = (
                fields.Datetime.context_timestamp(rec, rec.create_date).date()
                if rec.create_date else today
            )
            rec.age_days = max((today - create_date).days, 0)

    def _user_is_responsible(self):
        self.ensure_one()
        user = self.env.user
        if self.env.su or user.has_group('alertone.group_alertone_manager'):
            return True
        if self.assigned_user_id == user or self.owner_user_id == user:
            return True
        if self.assigned_team_id and (
            user in self.assigned_team_id.member_ids or user == self.assigned_team_id.manager_id
        ):
            return True
        return False

    @api.depends('state', 'assigned_user_id', 'owner_user_id', 'assigned_team_id',
                 'assigned_team_id.member_ids', 'assigned_team_id.manager_id',
                 'rule_id.allow_acknowledge', 'rule_id.allow_snooze', 'severity_id.allow_snooze')
    @api.depends_context('uid')
    def _compute_user_actions(self):
        for alert in self:
            responsible = alert._user_is_responsible()
            alert.can_acknowledge = bool(
                responsible
                and alert.state in ('new', 'active', 'escalated')
                and (not alert.rule_id or alert.rule_id.allow_acknowledge)
            )
            alert.can_snooze = bool(
                responsible
                and alert.state in ('new', 'active', 'acknowledged', 'escalated')
                and (not alert.rule_id or alert.rule_id.allow_snooze)
                and alert.severity_id.allow_snooze
            )
            alert.can_wake = bool(responsible and alert.state == 'snoozed')
            alert.can_supervise = bool(
                responsible
                and (
                    alert.env.user.has_group('alertone.group_alertone_supervisor')
                    or alert.env.user.has_group('alertone.group_alertone_manager')
                )
            )

    @api.model
    def _search_is_overdue(self, operator, value):
        overdue_domain = [
            ('due_datetime', '!=', False),
            ('due_datetime', '<', fields.Datetime.now()),
            ('state', 'not in', CLOSED_STATES),
        ]
        wants_overdue = (operator in ('=', '==') and bool(value)) or (operator in ('!=', '<>') and not bool(value))
        if wants_overdue:
            return overdue_domain
        return ['|', ('due_datetime', '=', False), '|', ('due_datetime', '>=', fields.Datetime.now()), ('state', 'in', CLOSED_STATES)]

    @api.depends('history_ids', 'delivery_ids')
    def _compute_counts(self):
        history_groups = self.env['alertone.alert.history'].sudo()._read_group(
            [('alert_id', 'in', self.ids)], ['alert_id'], ['__count'],
        ) if self.ids else []
        delivery_groups = self.env['alertone.delivery'].sudo()._read_group(
            [('alert_id', 'in', self.ids)], ['alert_id'], ['__count'],
        ) if self.ids else []
        history_counts = {alert.id: count for alert, count in history_groups}
        delivery_counts = {alert.id: count for alert, count in delivery_groups}
        for rec in self:
            rec.history_count = history_counts.get(rec.id, 0)
            rec.delivery_count = delivery_counts.get(rec.id, 0)

    @api.model_create_multi
    def create(self, vals_list):
        sequence = self.env['ir.sequence']
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if not vals.get('reference') or vals.get('reference') == 'New':
                vals['reference'] = sequence.next_by_code('alertone.alert') or 'New'
            vals.setdefault('company_id', self.env.company.id)
            vals.setdefault('owner_user_id', self.env.user.id)
            vals.setdefault('assigned_user_id', self.env.user.id)

            # Backward-/API-friendly behavior: recipient_partner_ids supplied at create
            # are treated as direct recipients and then expanded into a stable snapshot.
            if vals.get('recipient_partner_ids') and not vals.get('direct_recipient_partner_ids'):
                vals['direct_recipient_partner_ids'] = vals['recipient_partner_ids']

            rule = self.env['alertone.alert.rule'].browse(vals.get('rule_id')).exists()
            if rule:
                vals.setdefault('alert_type_id', rule.alert_type_id.id)
                vals.setdefault('severity_id', rule.default_severity_id.id)
            prepared.append(vals)

        alerts = super().create(prepared)
        for alert in alerts:
            alert._ensure_recipient_snapshot()
            alert._history('created', new_state=alert.state, note=_('Alert created.'))
            skip_notifications = self.env.su and self.env.context.get('alertone_skip_notifications')
            if not skip_notifications:
                alert._send_notifications('create')
        return alerts

    def write(self, vals):
        severity_before = {rec.id: rec.severity_id for rec in self} if 'severity_id' in vals and not self.env.su else {}
        recipient_fields = {'recipient_group_ids', 'direct_recipient_partner_ids'}
        recipient_before = {
            rec.id: set(rec.recipient_partner_ids.ids) for rec in self
        } if recipient_fields & set(vals) and not self.env.su else {}
        if not self.env.su:
            user = self.env.user
            is_admin = user.has_group('alertone.group_alertone_admin')
            is_manager = user.has_group('alertone.group_alertone_manager')

            if any(rec.state in CLOSED_STATES for rec in self) and not is_admin:
                raise AccessError(_('Closed AlertOne alerts are read-only. Use the Reopen action.'))

            if not is_admin:
                # All operational lifecycle mutations use guarded actions which perform
                # responsibility/role checks and then write with sudo. Direct model
                # edits are intentionally narrow: Managers may override severity only.
                allowed_direct = {'severity_id'} if is_manager else set()
                forbidden = set(vals) - allowed_direct
                if forbidden:
                    raise AccessError(_(
                        'Use AlertOne actions to update alerts. Direct editing of these fields is not allowed: %s',
                        ', '.join(sorted(forbidden)),
                    ))

        result = super().write(vals)

        if severity_before:
            for rec in self:
                old_severity = severity_before.get(rec.id)
                if old_severity and old_severity != rec.severity_id:
                    rec._history(
                        'severity_changed',
                        old_severity_id=old_severity.id,
                        new_severity_id=rec.severity_id.id,
                        note=_('Severity changed manually.'),
                    )

        if recipient_before:
            self._ensure_recipient_snapshot(force=True)
            for rec in self:
                old_count = len(recipient_before.get(rec.id, set()))
                rec._history(
                    'recipients_refreshed',
                    note=_('Recipient configuration changed: %(old)s → %(new)s recipients.',
                           old=old_count, new=len(rec.recipient_partner_ids)),
                )
        return result

    def unlink(self):
        if not self.env.su:
            raise AccessError(_('AlertOne alerts cannot be deleted. Archive them instead to preserve the audit trail.'))
        return super().unlink()

    @api.constrains('snooze_until')
    def _check_snooze_until(self):
        for rec in self:
            if rec.snooze_until and rec.state == 'snoozed' and rec.snooze_until <= fields.Datetime.now():
                raise ValidationError(_('Snooze Until must be in the future.'))

    def _history(self, event_type, **values):
        self.ensure_one()
        vals = {
            'alert_id': self.id,
            'event_type': event_type,
            'event_datetime': fields.Datetime.now(),
            'user_id': self.env.user.id,
        }
        vals.update(values)
        return self.env['alertone.alert.history'].sudo().create(vals)

    def _expanded_recipient_partners(self):
        self.ensure_one()
        # Assignment and Recipient are intentionally separate concepts.
        # The snapshot contains only configured Recipient Groups + Direct Recipients.
        partners = self.direct_recipient_partner_ids
        partners |= self.recipient_group_ids.mapped('member_partner_ids')
        return partners.exists()

    def _effective_channels(self):
        self.ensure_one()
        channels = self.channel_ids.filtered('active')
        if not channels:
            channels = self.recipient_group_ids.mapped('default_channel_ids').filtered('active')
        if not channels:
            fallback = self.env['alertone.channel']
            in_app = self.env.ref('alertone.channel_in_app', raise_if_not_found=False)
            popup = self.env.ref('alertone.channel_popup', raise_if_not_found=False)
            if in_app:
                fallback |= in_app
            if popup and self._config_bool('alertone.enable_popup', True):
                fallback |= popup
            channels = fallback
        return channels

    def _ensure_recipient_snapshot(self, force=False):
        """Build the recipient/channel snapshot once, unless explicitly refreshed.

        Recipient Groups are dynamic configuration for future alerts. Existing alerts
        keep their actual recipient snapshot for auditability, as required by the V1.1
        design. Explicit assignment/escalation/refresh actions may rebuild it.
        """
        for alert in self:
            if alert.recipient_snapshot_at and not force:
                continue
            partners = alert._expanded_recipient_partners()
            channels = alert._effective_channels()
            vals = {
                'recipient_partner_ids': [(6, 0, partners.ids)],
                'channel_ids': [(6, 0, channels.ids)],
                'recipient_snapshot_at': fields.Datetime.now(),
            }
            alert.sudo().with_context(
                alertone_skip_notifications=True,
                alertone_snapshot_refresh=True,
            ).write(vals)

    def action_refresh_recipients(self):
        if not self.env.user.has_group('alertone.group_alertone_manager'):
            raise AccessError(_('Only AlertOne Managers can refresh recipient snapshots.'))
        for alert in self:
            old_ids = set(alert.recipient_partner_ids.ids)
            alert._ensure_recipient_snapshot(force=True)
            alert._history(
                'recipients_refreshed',
                note=_(
                    'Recipient snapshot refreshed: %(old)s → %(new)s recipients.',
                    old=len(old_ids), new=len(alert.recipient_partner_ids),
                ),
            )
        return True

    def _check_responsible_access(self):
        self.ensure_one()
        if self._user_is_responsible():
            return True
        raise AccessError(_('Only the responsible user/team or AlertOne Manager can perform this action.'))

    def _check_supervisor_access(self):
        if self.env.su or self.env.user.has_group('alertone.group_alertone_manager'):
            return True
        if not self.env.user.has_group('alertone.group_alertone_supervisor'):
            raise AccessError(_('This action requires AlertOne Supervisor access.'))
        for alert in self:
            if not alert._user_is_responsible():
                raise AccessError(_('Supervisors can operate only on alerts within their responsibility/team scope.'))
        return True

    def _check_manager_access(self):
        if self.env.su:
            return True
        if not self.env.user.has_group('alertone.group_alertone_manager'):
            raise AccessError(_('This action requires AlertOne Manager access.'))
        return True

    def _get_reminder_interval_minutes(self):
        self.ensure_one()
        rule = self.rule_id
        if rule and not rule.reminder_enabled:
            return 0
        if self.rule_stage_id and self.rule_stage_id.reminder_interval_minutes:
            return self.rule_stage_id.reminder_interval_minutes
        if rule and rule.reminder_interval_minutes:
            return rule.reminder_interval_minutes
        return self.severity_id.default_reminder_minutes or 0

    def _next_reminder_from(self, base_datetime=None):
        self.ensure_one()
        minutes = self._get_reminder_interval_minutes()
        if not minutes:
            return False
        return (base_datetime or fields.Datetime.now()) + timedelta(minutes=minutes)

    def action_acknowledge(self):
        for alert in self:
            alert._check_responsible_access()
            if alert.state not in ['new', 'active', 'escalated']:
                raise UserError(_('Only active alerts can be acknowledged.'))
            if alert.rule_id and not alert.rule_id.allow_acknowledge:
                raise UserError(_('Acknowledgement is disabled by the alert rule.'))
            old_state = alert.state
            alert.sudo().write({
                'state': 'acknowledged',
                'acknowledged_by': self.env.user.id,
                'acknowledged_at': fields.Datetime.now(),
            })
            alert._history('acknowledged', old_state=old_state, new_state='acknowledged')
        return True

    def action_open_snooze_wizard(self):
        self.ensure_one()
        self._check_responsible_access()
        if self.rule_id and not self.rule_id.allow_snooze:
            raise UserError(_('Snooze is disabled by the alert rule.'))
        if not self.severity_id.allow_snooze:
            raise UserError(_('This severity does not allow snooze.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Snooze Alert'),
            'res_model': 'alertone.snooze.wizard',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {'default_alert_id': self.id},
        }

    def _snooze(self, snooze_until, reason=False):
        self.ensure_one()
        self._check_responsible_access()
        now = fields.Datetime.now()
        if not snooze_until or snooze_until <= now:
            raise ValidationError(_('Snooze Until must be in the future.'))
        rule = self.rule_id
        if rule:
            if not rule.allow_snooze:
                raise UserError(_('Snooze is disabled by the alert rule.'))
            if rule.max_snooze_count and self.snooze_count >= rule.max_snooze_count:
                raise UserError(_('Maximum snooze count has been reached.'))
            if rule.max_snooze_hours and snooze_until > now + timedelta(hours=rule.max_snooze_hours):
                raise UserError(_('Snooze duration exceeds the maximum allowed by the rule.'))
        if not self.severity_id.allow_snooze:
            raise UserError(_('This severity does not allow snooze.'))
        old_state = self.state
        self.sudo().write({
            'state': 'snoozed',
            'snooze_until': snooze_until,
            'snooze_reason': reason or False,
            'snooze_count': self.snooze_count + 1,
            'next_reminder_datetime': False,
        })
        self._close_activities(_('Alert snoozed until %s.', fields.Datetime.to_string(snooze_until)))
        self._history('snoozed', old_state=old_state, new_state='snoozed', note=reason)
        return True

    def action_wake_now(self):
        for alert in self:
            alert._check_responsible_access()
            if alert.state != 'snoozed':
                continue
            now = fields.Datetime.now()
            alert.sudo().write({
                'state': 'active',
                'snooze_until': False,
                'next_reminder_datetime': alert._next_reminder_from(now),
            })
            alert._history('snooze_expired', old_state='snoozed', new_state='active', note=_('Woken manually.'))
            alert._send_notifications('reminder', event_key=f'wake:{fields.Datetime.now()}')
        return True

    def action_open_resolve_wizard(self):
        self.ensure_one()
        self._check_supervisor_access()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Resolve Alert'),
            'res_model': 'alertone.resolve.wizard',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {'default_alert_id': self.id},
        }

    def _resolve(self, note=False, code=False):
        self.ensure_one()
        self._check_supervisor_access()
        if self.state in CLOSED_STATES:
            return True
        old_state = self.state
        resolved_at = fields.Datetime.now()
        self.sudo().write({
            'state': 'resolved',
            'resolved_by': self.env.user.id,
            'resolved_at': resolved_at,
            'resolution_code': code or False,
            'resolution_note': note or False,
            'next_reminder_datetime': False,
            'snooze_until': False,
        })
        self._close_activities(_('Alert resolved.'))
        self._history('resolved', old_state=old_state, new_state='resolved', note=note)
        self._send_notifications('resolve', event_key=fields.Datetime.to_string(resolved_at))
        return True

    def action_open_severity_wizard(self):
        self.ensure_one()
        self._check_manager_access()
        if self.state in CLOSED_STATES:
            raise UserError(_('Closed alerts are read-only. Reopen the alert before changing severity.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Override Severity'),
            'res_model': 'alertone.severity.wizard',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {
                'default_alert_id': self.id,
                'default_severity_id': self.severity_id.id,
            },
        }

    def _change_severity(self, severity, reason):
        self.ensure_one()
        self._check_manager_access()
        if self.state in CLOSED_STATES:
            raise UserError(_('Closed alerts are read-only. Reopen the alert before changing severity.'))
        if not severity:
            raise ValidationError(_('Severity is required.'))
        if not reason:
            raise ValidationError(_('Reason is required when overriding severity.'))
        old_severity = self.severity_id
        if old_severity == severity:
            return True
        self.sudo().write({'severity_id': severity.id})
        self._history(
            'severity_changed',
            old_severity_id=old_severity.id,
            new_severity_id=severity.id,
            note=reason,
        )
        return True

    def action_open_dismiss_wizard(self):
        self.ensure_one()
        self._check_manager_access()
        if self.state in CLOSED_STATES:
            raise UserError(_('Closed alerts cannot be dismissed.'))
        if self.rule_id and not self.rule_id.allow_dismiss:
            raise UserError(_('Dismiss is disabled by the alert rule.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Dismiss Alert'),
            'res_model': 'alertone.dismiss.wizard',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {'default_alert_id': self.id},
        }

    def _dismiss(self, reason):
        self.ensure_one()
        self._check_manager_access()
        if self.state in CLOSED_STATES:
            raise UserError(_('Closed alerts cannot be dismissed.'))
        if not reason:
            raise ValidationError(_('Dismiss reason is required.'))
        if self.rule_id and not self.rule_id.allow_dismiss:
            raise UserError(_('Dismiss is disabled by the alert rule.'))
        old_state = self.state
        self.sudo().write({
            'state': 'dismissed',
            'dismissed_by': self.env.user.id,
            'dismissed_at': fields.Datetime.now(),
            'dismiss_reason': reason,
            'next_reminder_datetime': False,
            'snooze_until': False,
        })
        self._close_activities(_('Alert dismissed.'))
        self._history('dismissed', old_state=old_state, new_state='dismissed', note=reason)
        return True

    def action_reopen(self):
        for alert in self:
            alert._check_manager_access()
            if alert.state not in CLOSED_STATES:
                continue
            if alert.rule_id and not alert.rule_id.allow_reopen:
                raise UserError(_('Reopen is disabled by the alert rule.'))
            old_state = alert.state
            reopen_at = fields.Datetime.now()
            alert.sudo().write({
                'state': 'active',
                'resolved_by': False,
                'resolved_at': False,
                'dismissed_by': False,
                'dismissed_at': False,
                'resolution_code': False,
                'resolution_note': False,
                'dismiss_reason': False,
            })
            alert._history('reopened', old_state=old_state, new_state='active')
            alert._send_notifications('reopen', event_key=fields.Datetime.to_string(reopen_at))
        return True

    def action_open_assign_wizard(self):
        self.ensure_one()
        self._check_supervisor_access()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Assign Alert'),
            'res_model': 'alertone.assign.wizard',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {
                'default_alert_id': self.id,
                'default_assigned_user_id': self.assigned_user_id.id,
                'default_assigned_team_id': self.assigned_team_id.id,
            },
        }

    def _assign(self, user=False, team=False, reason=False):
        self.ensure_one()
        self._check_supervisor_access()
        old = self.assigned_user_id.display_name or self.assigned_team_id.display_name or '-'
        self.sudo().write({
            'assigned_user_id': user.id if user else False,
            'assigned_team_id': team.id if team else False,
        })
        new = user.display_name if user else team.display_name if team else '-'
        self._history('reassigned', note=_('%(old)s → %(new)s. %(reason)s', old=old, new=new, reason=reason or ''))
        return True

    def action_open_escalate_wizard(self):
        self.ensure_one()
        self._check_supervisor_access()
        next_rule = self.rule_id.escalation_rule_ids.filtered(
            lambda r: r.active and r.level > self.escalation_level
        ).sorted(lambda r: (r.level, r.sequence, r.id))[:1]
        return {
            'type': 'ir.actions.act_window',
            'name': _('Escalate Alert'),
            'res_model': 'alertone.escalate.wizard',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {
                'default_alert_id': self.id,
                'default_escalation_rule_id': next_rule.id if next_rule else False,
            },
        }

    def _apply_escalation(self, escalation, reason=False):
        self.ensure_one()
        if not self.env.su:
            self._check_supervisor_access()
        if escalation.rule_id != self.rule_id:
            raise ValidationError(_('Escalation rule does not belong to this alert rule.'))
        old_state = self.state
        old_severity = self.severity_id
        vals = {
            'state': 'escalated',
            'escalation_level': escalation.level,
            'escalated_at': fields.Datetime.now(),
        }
        if escalation.severity_id:
            vals['severity_id'] = escalation.severity_id.id
        if escalation.assign_user_id:
            vals['assigned_user_id'] = escalation.assign_user_id.id
            vals['assigned_team_id'] = escalation.assign_team_id.id or False
        elif escalation.assign_team_id:
            vals['assigned_user_id'] = False
            vals['assigned_team_id'] = escalation.assign_team_id.id

        snapshot_partners = self.recipient_partner_ids
        snapshot_changed = False
        if escalation.recipient_mode == 'replace':
            groups = escalation.recipient_group_ids
            direct_partners = escalation.recipient_partner_ids
            snapshot_partners = direct_partners | groups.mapped('member_partner_ids')
            vals['recipient_group_ids'] = [(6, 0, groups.ids)]
            vals['direct_recipient_partner_ids'] = [(6, 0, direct_partners.ids)]
            snapshot_changed = True
        elif escalation.recipient_mode == 'add':
            groups = self.recipient_group_ids | escalation.recipient_group_ids
            direct_partners = self.direct_recipient_partner_ids | escalation.recipient_partner_ids
            added_partners = escalation.recipient_partner_ids | escalation.recipient_group_ids.mapped('member_partner_ids')
            snapshot_partners |= added_partners
            vals['recipient_group_ids'] = [(6, 0, groups.ids)]
            vals['direct_recipient_partner_ids'] = [(6, 0, direct_partners.ids)]
            snapshot_changed = bool(escalation.recipient_group_ids or escalation.recipient_partner_ids)

        escalation_channels = escalation.recipient_channel_ids
        if escalation.notify_email:
            email_channel = self.env.ref('alertone.channel_email', raise_if_not_found=False)
            if email_channel:
                escalation_channels |= email_channel
        if escalation.create_activity:
            activity_channel = self.env.ref('alertone.channel_mail_activity', raise_if_not_found=False)
            if activity_channel:
                escalation_channels |= activity_channel
        if escalation_channels:
            vals['channel_ids'] = [(6, 0, (self.channel_ids | escalation_channels).ids)]

        if snapshot_changed:
            vals['recipient_partner_ids'] = [(6, 0, snapshot_partners.exists().ids)]
            vals['recipient_snapshot_at'] = fields.Datetime.now()

        self.sudo().write(vals)
        self._history(
            'escalated',
            old_state=old_state,
            new_state='escalated',
            old_severity_id=old_severity.id,
            new_severity_id=self.severity_id.id,
            note=reason or escalation.name,
        )
        self._send_notifications('escalate', event_key=f'level:{escalation.level}')
        return True

    def action_open_source(self):
        self.ensure_one()
        if not self.res_model or not self.res_id:
            raise UserError(_('This alert is not linked to a source record.'))
        if self.res_model not in self.env:
            raise UserError(_('Source model %s is not available.', self.res_model))
        record = self.env[self.res_model].browse(self.res_id).exists()
        if not record:
            raise UserError(_('The source record no longer exists.'))
        record.check_access('read')
        return {
            'type': 'ir.actions.act_window',
            'name': record.display_name,
            'res_model': self.res_model,
            'res_id': self.res_id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
        }

    def action_view_history(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Alert History'),
            'res_model': 'alertone.alert.history',
            'view_mode': 'list,form',
            'views': [(False, 'list'), (False, 'form')],
            'domain': [('alert_id', '=', self.id)],
            'context': {'default_alert_id': self.id},
        }

    def action_view_deliveries(self):
        self.ensure_one()
        self._check_supervisor_access()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Notification Deliveries'),
            'res_model': 'alertone.delivery',
            'view_mode': 'list,form',
            'views': [(False, 'list'), (False, 'form')],
            'domain': [('alert_id', '=', self.id)],
        }

    def _system_cancel(self, note=False):
        for alert in self:
            if alert.state in CLOSED_STATES:
                continue
            old_state = alert.state
            alert.sudo().write({
                'state': 'cancelled',
                'next_reminder_datetime': False,
                'snooze_until': False,
            })
            alert._close_activities(_('Alert cancelled.'))
            alert._history('cancelled', old_state=old_state, new_state='cancelled', note=note)
        return True

    def _close_activities(self, feedback):
        activity_type = self.env.ref('alertone.mail_activity_type_alert_followup', raise_if_not_found=False)
        if not activity_type:
            return
        for alert in self:
            activities = self.env['mail.activity'].sudo().search([
                ('res_model', '=', 'alertone.alert'),
                ('res_id', '=', alert.id),
                ('activity_type_id', '=', activity_type.id),
                ('active', '=', True),
            ])
            if activities:
                try:
                    activities.action_feedback(feedback=feedback)
                except Exception:
                    _logger.exception('AlertOne could not close activities for alert %s', alert.reference)

    def _config_bool(self, key, default=True):
        # Odoo's get_param() defaults to False when a key is absent.  Passing an
        # explicit default is therefore required; checking only for None would
        # incorrectly treat a never-saved True-by-default setting as disabled.
        value = self.env['ir.config_parameter'].sudo().get_param(
            key, 'True' if default else 'False'
        )
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in ('1', 'true', 'yes', 'on')

    def _delivery_digest(self, event, event_key, partner, channel):
        partner_id = partner.id if partner else 0
        return f'{self.id}:{event}:{event_key or "default"}:{partner_id}:{channel.id}'

    def _prepare_delivery(self, event, event_key, partner, channel, user=False):
        self.ensure_one()
        digest = self._delivery_digest(event, event_key, partner, channel)
        Delivery = self.env['alertone.delivery'].sudo()
        delivery = Delivery.search([('digest', '=', digest)], limit=1)
        if delivery and delivery.state in ('delivered', 'queued', 'skipped'):
            return delivery, False
        if not delivery:
            delivery = Delivery.create({
                'alert_id': self.id,
                'partner_id': partner.id if partner else False,
                'user_id': user.id if user else False,
                'channel_id': channel.id,
                'event': event,
                'state': 'pending',
                'digest': digest,
            })
        delivery.write({
            'attempt_count': delivery.attempt_count + 1,
            'attempted_at': fields.Datetime.now(),
            'state': 'pending',
            'error': False,
        })
        return delivery, True

    def _notify_chatter(self, event, event_key, channel):
        delivery, should_send = self._prepare_delivery(event, event_key, False, channel)
        if not should_send:
            return
        if not self._config_bool('alertone.enable_chatter', True):
            delivery.write({'state': 'skipped', 'error': 'Chatter disabled in AlertOne settings.'})
            return
        body = _(
            '<b>AlertOne %(event)s</b><br/>%(reference)s — %(name)s<br/>Severity: %(severity)s',
            event=event.title(),
            reference=self.reference,
            name=self.name,
            severity=self.severity_id.name,
        )
        try:
            self.sudo().message_post(body=body)
            if self.res_model and self.res_id and self.res_model in self.env:
                source = self.env[self.res_model].browse(self.res_id).exists()
                if source and hasattr(source, 'message_post'):
                    try:
                        source.sudo().message_post(body=body)
                    except Exception:
                        _logger.debug('AlertOne could not post on source chatter %s,%s', self.res_model, self.res_id, exc_info=True)
            delivery.write({'state': 'delivered'})
        except Exception as exc:
            delivery.write({'state': 'failed', 'error': str(exc)[:2000]})
            self._history('delivery_failed', note=_('Chatter delivery failed: %s', exc))
            _logger.exception('AlertOne chatter delivery failed for %s', self.reference)

    def _popup_notification_profile(self, event='create'):
        """Return Odoo web notification type/sticky policy for this alert.

        AlertOne popups are interactive: every popup includes at least the Close
        action and may also expose Open Alert, Acknowledge, Snooze, or Dismiss.
        Therefore the popup must never disappear while the user is deciding what
        to do.  All AlertOne interactive popups are sticky regardless of severity
        or event.  The user explicitly closes or acts on the notification.
        """
        self.ensure_one()
        code = self.severity_code or 'info'
        notif_type = {
            'critical': 'danger',
            'high': 'warning',
            'medium': 'warning',
            'low': 'info',
            'info': 'info',
        }.get(code, 'info')
        if event == 'resolve':
            notif_type = 'success'
        return notif_type, True

    def _popup_action_capabilities(self, user=False, event='create'):
        """Return UI capabilities for one recipient's interactive popup.

        These flags are only presentation hints. Every server-side method invoked
        from the browser repeats the normal AlertOne security/responsibility checks.
        """
        self.ensure_one()
        user = user or self.env.user
        if not user:
            return {
                'open': False,
                'acknowledge': False,
                'snooze': False,
                'dismiss': False,
                'close': True,
            }

        alert = self.with_user(user)
        alert_user = alert.env.user
        has_alertone_access = alert_user.has_group('alertone.group_alertone_user')
        is_open = alert.state in OPEN_STATES
        severity_code = alert.severity_code or 'info'

        responsible = bool(has_alertone_access and is_open and alert._user_is_responsible())
        can_acknowledge = bool(
            responsible
            and severity_code in ('medium', 'high', 'critical')
            and alert.state in ('new', 'active', 'escalated')
            and (not alert.rule_id or alert.rule_id.allow_acknowledge)
        )
        can_snooze = bool(
            responsible
            and severity_code in ('medium', 'high')
            and alert.state in ('new', 'active', 'acknowledged', 'escalated')
            and (not alert.rule_id or alert.rule_id.allow_snooze)
            and alert.severity_id.allow_snooze
        )
        can_dismiss = bool(
            has_alertone_access
            and is_open
            and alert_user.has_group('alertone.group_alertone_manager')
            and (not alert.rule_id or alert.rule_id.allow_dismiss)
        )

        # Resolve notifications are informational. They should never offer a
        # lifecycle-changing action from the already-closed alert.
        if event == 'resolve' or alert.state in CLOSED_STATES:
            can_acknowledge = False
            can_snooze = False
            can_dismiss = False

        return {
            'open': bool(has_alertone_access),
            'acknowledge': can_acknowledge,
            'snooze': can_snooze,
            'dismiss': can_dismiss,
            'close': True,
        }

    def _popup_notification_payload(self, event='create', user=False):
        """Build the AlertOne interactive popup payload for the Odoo web client."""
        self.ensure_one()
        notif_type, sticky = self._popup_notification_profile(event)
        event_label = {
            'create': _('New Alert'),
            'reminder': _('Reminder'),
            'escalate': _('Escalation'),
            'resolve': _('Resolved'),
            'reopen': _('Reopened'),
        }.get(event, _('Alert'))
        title = _('%(severity)s — %(event)s — %(reference)s',
                  severity=(self.severity_id.name or '').upper(),
                  event=event_label,
                  reference=self.reference)

        message_parts = [self.name]
        if self.alert_message and self.alert_message.strip() != (self.name or '').strip():
            message_parts.append(self.alert_message.strip())
        if self.due_datetime:
            tz = (user.tz if user else False) or self.env.user.tz
            due_local = fields.Datetime.context_timestamp(
                self.with_context(tz=tz), self.due_datetime,
            )
            message_parts.append(_('Due: %s', due_local.strftime('%d %b %Y %H:%M')))
        if self.recommended_action:
            message_parts.append(_('Action: %s', self.recommended_action.strip()))
        message = '\n'.join(part for part in message_parts if part)
        if len(message) > 1200:
            message = message[:1197] + '...'

        return {
            'alert_id': self.id,
            'reference': self.reference,
            'title': title,
            'message': message,
            'type': notif_type,
            'sticky': sticky,
            'event': event,
            'severity': self.severity_code or 'info',
            'actions': self._popup_action_capabilities(user=user, event=event),
        }

    def _notify_popup(self, event, event_key, partner, channel, user=False):
        """Dispatch one interactive real-time AlertOne popup to an internal Odoo user."""
        self.ensure_one()
        delivery, should_send = self._prepare_delivery(event, event_key, partner, channel, user=user)
        if not should_send:
            return delivery
        if not self._config_bool('alertone.enable_popup', True):
            delivery.write({'state': 'skipped', 'error': 'Popup / Toast disabled in AlertOne settings.'})
            return delivery
        if not user:
            delivery.write({'state': 'skipped', 'error': 'Contact has no internal Odoo user.'})
            return delivery
        try:
            payload = self._popup_notification_payload(event=event, user=user)
            # Custom event: unlike Odoo's simple_notification service, AlertOne's
            # backend service can safely render action buttons and call the normal
            # protected AlertOne lifecycle methods through the ORM service.
            self.env['bus.bus'].sudo()._sendone(
                user.partner_id,
                'alertone_popup',
                payload,
            )
            delivery.write({
                'state': 'delivered',
                'external_ref': f'bus:alertone_popup:user:{user.id}',
            })
        except Exception as exc:
            delivery.write({'state': 'failed', 'error': str(exc)[:2000]})
            self._history(
                'delivery_failed',
                note=_('Popup delivery to %(partner)s failed: %(error)s',
                       partner=partner.display_name, error=exc),
            )
            _logger.exception(
                'AlertOne popup delivery failed for alert %s to user %s',
                self.reference, user.id,
            )
        return delivery

    def _send_notifications(self, event='create', event_key=None):
        for alert in self:
            rule = alert.rule_id
            if rule:
                event_flag = {
                    'create': rule.notify_on_create,
                    'reminder': rule.notify_on_reminder,
                    'escalate': rule.notify_on_escalate,
                    'resolve': rule.notify_on_resolve,
                    'reopen': rule.notify_on_create,
                }.get(event, True)
                if not event_flag:
                    continue
            alert._ensure_recipient_snapshot()
            channels = alert._effective_channels()
            partners = alert.recipient_partner_ids

            for channel in channels:
                if channel.code == 'chatter':
                    alert._notify_chatter(event, event_key, channel)
                    continue
                if channel.code == 'webhook':
                    # Reserved for a future bridge/addon. Do not silently make external calls in core V1.
                    continue

                for partner in partners:
                    users = self.env['res.users'].sudo().search([
                        ('partner_id', '=', partner.id),
                        ('active', '=', True),
                        ('share', '=', False),
                    ], limit=1)
                    user = users[:1]
                    if channel.code == 'popup':
                        alert._notify_popup(event, event_key, partner, channel, user=user)
                        continue
                    delivery, should_send = alert._prepare_delivery(event, event_key, partner, channel, user=user)
                    if not should_send:
                        continue
                    try:
                        if channel.code == 'in_app':
                            if user:
                                delivery.write({'state': 'delivered'})
                            else:
                                delivery.write({'state': 'skipped', 'error': 'Contact has no internal Odoo user.'})

                        elif channel.code == 'mail_activity':
                            if event == 'resolve':
                                delivery.write({'state': 'skipped', 'error': 'Resolved alerts do not create follow-up activities.'})
                            elif not alert._config_bool('alertone.enable_activity', True):
                                delivery.write({'state': 'skipped', 'error': 'Odoo Activity disabled in settings.'})
                            elif not user:
                                delivery.write({'state': 'skipped', 'error': 'Contact has no internal Odoo user.'})
                            else:
                                due_date = fields.Date.context_today(alert.with_context(tz=user.tz or alert.env.user.tz))
                                if alert.due_datetime:
                                    due_local = fields.Datetime.context_timestamp(
                                        alert.with_context(tz=user.tz or alert.env.user.tz),
                                        alert.due_datetime,
                                    )
                                    due_date = due_local.date()
                                activity_type = self.env.ref('alertone.mail_activity_type_alert_followup')
                                existing_activity = self.env['mail.activity'].sudo().search([
                                    ('res_model', '=', 'alertone.alert'),
                                    ('res_id', '=', alert.id),
                                    ('activity_type_id', '=', activity_type.id),
                                    ('user_id', '=', user.id),
                                    ('active', '=', True),
                                ], limit=1)
                                if existing_activity:
                                    existing_activity.write({
                                        'date_deadline': due_date,
                                        'summary': f'{alert.reference} - {alert.name}',
                                        'note': alert.alert_message or alert.name,
                                    })
                                else:
                                    alert.sudo().activity_schedule(
                                        'alertone.mail_activity_type_alert_followup',
                                        date_deadline=due_date,
                                        summary=f'{alert.reference} - {alert.name}',
                                        note=alert.alert_message or alert.name,
                                        user_id=user.id,
                                    )
                                delivery.write({'state': 'delivered'})

                        elif channel.code == 'email':
                            if not alert._config_bool('alertone.enable_email', True):
                                delivery.write({'state': 'skipped', 'error': 'Email disabled in AlertOne settings.'})
                            elif not partner.email:
                                delivery.write({'state': 'skipped', 'error': 'Contact has no email address.'})
                            else:
                                template = self.env.ref('alertone.mail_template_alert_notification', raise_if_not_found=False)
                                if not template:
                                    raise UserError(_('AlertOne email template is missing.'))
                                mail_id = template.sudo().send_mail(
                                    alert.id,
                                    force_send=False,
                                    raise_exception=True,
                                    email_values={'email_to': partner.email},
                                )
                                delivery.write({'state': 'queued', 'external_ref': str(mail_id)})
                        else:
                            delivery.write({'state': 'skipped', 'error': f'Unsupported channel: {channel.code}'})
                    except Exception as exc:
                        delivery.write({'state': 'failed', 'error': str(exc)[:2000]})
                        alert._history(
                            'delivery_failed',
                            note=_('%(channel)s delivery to %(partner)s failed: %(error)s',
                                   channel=channel.name, partner=partner.display_name, error=exc),
                        )
                        _logger.exception(
                            'AlertOne %s delivery failed for alert %s to partner %s',
                            channel.code, alert.reference, partner.id,
                        )
            alert._history('delivery_sent', note=_('Notification event processed: %s', event))
        return True

    def _check_public_api_access(self):
        if self.env.su or self.env.user.has_group('alertone.group_alertone_supervisor'):
            return True
        raise AccessError(_('AlertOne bridge API requires AlertOne Supervisor access.'))

    @api.model
    def _create_from_source(self, rule_code, record, stage_code=None, **overrides):
        """Internal Python bridge API.

        Methods prefixed with ``_`` are intentionally not RPC endpoints. Bridge addons
        can call this method from trusted server-side Python after their own business
        security checks. AlertOne itself remains free of domain-specific dependencies.
        """
        if not record or not record.ids:
            return self.sudo().browse()
        rule_code = (rule_code or '').strip().upper()
        Rule = self.env['alertone.alert.rule'].sudo()
        rule = Rule.search([('code', '=', rule_code), ('active', '=', True)], limit=1)
        if not rule:
            raise UserError(_('AlertOne rule %s was not found or is inactive.', rule_code))
        stage = self.env['alertone.rule.stage'].sudo().browse()
        if stage_code:
            stage_code = stage_code.strip().upper()
            stage = rule.stage_ids.filtered(lambda s: s.code == stage_code and s.active)[:1]
            if not stage:
                raise UserError(_('AlertOne stage %s was not found in rule %s.', stage_code, rule_code))

        AlertSudo = self.sudo()
        alerts = AlertSudo.browse()
        due_override = overrides.get('due_value')
        for source in record:
            if rule.model_name and source._name != rule.model_name:
                raise ValidationError(_(
                    'AlertOne rule %(rule)s expects source model %(expected)s, not %(actual)s.',
                    rule=rule.code, expected=rule.model_name, actual=source._name,
                ))
            if (rule.company_id and 'company_id' in source._fields and source.company_id
                    and source.company_id != rule.company_id):
                raise ValidationError(_(
                    'Source record company does not match AlertOne rule company for %(rule)s.',
                    rule=rule.code,
                ))
            due_value = due_override if len(record) == 1 else None
            if due_value is None and rule.date_field_name and rule.date_field_name in source._fields:
                due_value = source[rule.date_field_name]
            vals = rule._build_alert_values(source, stage=stage, due_value=due_value)
            allowed_overrides = {
                'name', 'alert_type_id', 'severity_id', 'source_application',
                'assigned_user_id', 'assigned_team_id', 'recipient_group_ids',
                'direct_recipient_partner_ids', 'recipient_partner_ids', 'channel_ids', 'trigger_datetime',
                'due_datetime', 'next_reminder_datetime', 'expires_at',
                'alert_message', 'recommended_action', 'dedup_key',
            }
            safe_overrides = {k: v for k, v in overrides.items() if k in allowed_overrides}
            if 'recipient_partner_ids' in safe_overrides and 'direct_recipient_partner_ids' not in safe_overrides:
                safe_overrides['direct_recipient_partner_ids'] = safe_overrides.pop('recipient_partner_ids')
            vals.update(safe_overrides)
            existing = AlertSudo.search([('dedup_key', '=', vals['dedup_key'])], limit=1)
            alerts |= existing or AlertSudo.create(vals)
        return alerts

    @api.model
    def create_from_source(self, rule_code, record, stage_code=None, **overrides):
        """Guarded public/server API for privileged AlertOne users."""
        self._check_public_api_access()
        if record:
            record.check_access('read')
        return self._create_from_source(rule_code, record, stage_code=stage_code, **overrides)

    @api.model
    def create_alert(self, rule_code, record, stage_code=None, **overrides):
        return self.create_from_source(rule_code, record, stage_code=stage_code, **overrides)

    def acknowledge_alert(self):
        return self.action_acknowledge()

    def snooze_alert(self, snooze_until, reason=False):
        for alert in self:
            alert._snooze(snooze_until, reason)
        return True

    def resolve_alert(self, note=False, resolution_code=False):
        for alert in self:
            alert._resolve(note=note, code=resolution_code)
        return True

    def dismiss_alert(self, reason):
        for alert in self:
            alert._dismiss(reason)
        return True

    def escalate_alert(self, escalation_rule, reason=False):
        for alert in self:
            alert._apply_escalation(escalation_rule, reason=reason)
        return True

    def reopen_alert(self):
        return self.action_reopen()

    @api.model
    def _resolve_from_source(self, rule_code, record, note=False):
        """Internal Python bridge API for auto-resolution."""
        rule_code = (rule_code or '').strip().upper()
        rule = self.env['alertone.alert.rule'].sudo().search([('code', '=', rule_code)], limit=1)
        if not rule or not record:
            return False
        AlertSudo = self.sudo()
        alerts = AlertSudo.search([
            ('rule_id', '=', rule.id),
            ('res_model', '=', record._name),
            ('res_id', 'in', record.ids),
            ('state', 'in', OPEN_STATES),
        ])
        for alert in alerts:
            alert._resolve(note=note)
        return True

    @api.model
    def resolve_from_source(self, rule_code, record, note=False):
        self._check_public_api_access()
        if record:
            record.check_access('write')
        return self._resolve_from_source(rule_code, record, note=note)

    @api.model
    def _batch_size(self):
        value = int(self.env['ir.config_parameter'].sudo().get_param('alertone.batch_size', '500') or 500)
        return max(1, min(value, 10000))

    def _system_wake_snoozed(self, now=None):
        """Wake only records in ``self`` whose snooze deadline has elapsed.

        This is the single-record/batch-safe engine used by both the production
        cron and AlertOne System Test Lab. It intentionally does not search for
        unrelated alerts.
        """
        now = now or fields.Datetime.now()
        processed = self.env['alertone.alert']
        for alert in self:
            if alert.state != 'snoozed' or not alert.snooze_until or alert.snooze_until > now:
                continue
            alert.sudo().write({
                'state': 'active',
                'snooze_until': False,
                'next_reminder_datetime': alert._next_reminder_from(now),
            })
            alert._history('snooze_expired', old_state='snoozed', new_state='active')
            alert._send_notifications('reminder', event_key=f'wake:{fields.Datetime.to_string(now)}')
            processed |= alert
        return processed

    def _system_process_reminder(self, now=None):
        """Process due reminders only for records in ``self``."""
        now = now or fields.Datetime.now()
        processed = self.env['alertone.alert']
        for alert in self:
            if alert.state not in OPEN_STATES or alert.state == 'snoozed':
                continue
            if not alert.next_reminder_datetime or alert.next_reminder_datetime > now:
                continue
            rule = alert.rule_id
            if rule and not rule.reminder_enabled:
                alert.sudo().write({'next_reminder_datetime': False})
                continue
            if alert.state == 'acknowledged' and rule and rule.stop_reminder_on_acknowledge:
                alert.sudo().write({'next_reminder_datetime': False})
                continue
            event_key = fields.Datetime.to_string(alert.next_reminder_datetime)
            alert._send_notifications('reminder', event_key=event_key)
            alert._history('reminder_sent', note=_('Reminder processed.'))
            alert.sudo().write({'next_reminder_datetime': alert._next_reminder_from(now)})
            processed |= alert
        return processed

    def _system_process_escalation(self, now=None):
        """Apply at most one due escalation level to each record in ``self``."""
        now = now or fields.Datetime.now()
        processed = self.env['alertone.alert']
        for alert in self:
            if alert.state not in OPEN_STATES or not alert.due_datetime or not alert.rule_id:
                continue

            def escalation_due(escalation):
                multiplier = {'minutes': 1, 'hours': 60, 'days': 1440}[escalation.delay_unit]
                return alert.due_datetime + timedelta(minutes=escalation.delay_value * multiplier)

            eligible = alert.rule_id.escalation_rule_ids.filtered(
                lambda r: r.active
                and r.level > alert.escalation_level
                and escalation_due(r) <= now
            )
            if not eligible:
                continue
            escalation = eligible.sorted(lambda r: (r.level, r.sequence, r.id))[:1]
            alert.sudo()._apply_escalation(escalation)
            processed |= alert
        return processed

    @api.model
    def _cron_wake_snoozed(self):
        now = fields.Datetime.now()
        alerts = self.sudo().search([
            ('state', '=', 'snoozed'),
            ('snooze_until', '!=', False),
            ('snooze_until', '<=', now),
        ], order='snooze_until, id', limit=self._batch_size())
        for alert in alerts:
            try:
                alert._system_wake_snoozed(now=now)
            except Exception:
                _logger.exception('AlertOne wake-up failed for %s', alert.reference)
        return True

    @api.model
    def _cron_process_reminders(self):
        now = fields.Datetime.now()
        alerts = self.sudo().search([
            ('state', 'in', OPEN_STATES),
            ('next_reminder_datetime', '!=', False),
            ('next_reminder_datetime', '<=', now),
        ], order='next_reminder_datetime, id', limit=self._batch_size())
        for alert in alerts:
            try:
                alert._system_process_reminder(now=now)
            except Exception:
                _logger.exception('AlertOne reminder processing failed for %s', alert.reference)
        return True

    @api.model
    def _cron_process_escalations(self):
        now = fields.Datetime.now()
        alerts = self.sudo().search([
            ('state', 'in', OPEN_STATES),
            ('due_datetime', '!=', False),
            ('rule_id', '!=', False),
        ], order='due_datetime, id', limit=self._batch_size())
        for alert in alerts:
            try:
                alert._system_process_escalation(now=now)
            except Exception:
                _logger.exception('AlertOne escalation failed for %s', alert.reference)
        return True

    @api.model
    def _cron_expire_alerts(self):
        now = fields.Datetime.now()
        alerts = self.sudo().search([
            ('state', 'in', OPEN_STATES),
            ('expires_at', '!=', False),
            ('expires_at', '<=', now),
        ], order='expires_at, id', limit=self._batch_size())
        for alert in alerts:
            try:
                old_state = alert.state
                alert.sudo().write({'state': 'expired', 'next_reminder_datetime': False, 'snooze_until': False})
                alert._close_activities(_('Alert expired.'))
                alert._history('expired', old_state=old_state, new_state='expired')
            except Exception:
                _logger.exception('AlertOne expiration failed for %s', alert.reference)
        return True

    @api.model
    def _cron_cleanup(self):
        months = int(self.env['ir.config_parameter'].sudo().get_param('alertone.retention_months', '0') or 0)
        if months <= 0:
            return True
        cutoff = fields.Datetime.now() - relativedelta(months=months)
        alerts = self.sudo().search([
            ('state', 'in', CLOSED_STATES),
            ('active', '=', True),
            ('write_date', '<', cutoff),
        ], order='write_date, id', limit=self._batch_size())
        if alerts:
            alerts.sudo().write({'active': False})
        return True
