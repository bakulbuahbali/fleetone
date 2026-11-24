from datetime import timedelta
import logging
import time

from odoo import api, fields, models, _, Command
from odoo.exceptions import AccessError, UserError, ValidationError

_logger = logging.getLogger(__name__)


class AlertOneTestLab(models.Model):
    _name = 'alertone.test.lab'
    _description = 'AlertOne System Test Lab'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _check_company_auto = True

    @api.model
    def _default_severity(self):
        return self.env.ref('alertone.severity_medium', raise_if_not_found=False)

    @api.model
    def _default_alert_type(self):
        return self.env.ref('alertone.type_system', raise_if_not_found=False)

    @api.model
    def _default_channels(self):
        refs = [
            self.env.ref('alertone.channel_in_app', raise_if_not_found=False),
            self.env.ref('alertone.channel_popup', raise_if_not_found=False),
            self.env.ref('alertone.channel_mail_activity', raise_if_not_found=False),
            self.env.ref('alertone.channel_chatter', raise_if_not_found=False),
        ]
        return [rec.id for rec in refs if rec]

    name = fields.Char(required=True, default='AlertOne System Test', tracking=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        'res.company', required=True, default=lambda self: self.env.company,
        index=True, tracking=True,
    )
    test_status = fields.Selection(
        [
            ('draft', 'Not Tested'),
            ('running', 'Running'),
            ('pass', 'PASS'),
            ('fail', 'FAIL'),
        ],
        required=True, default='draft', tracking=True,
    )

    test_title = fields.Char(
        string='Test Alert Title', required=True,
        default='[TEST] AlertOne end-to-end system message',
    )
    test_message = fields.Text(
        string='Test Message', required=True,
        default='This is an AlertOne System Test Lab message. No business action is required.',
    )
    recommended_action = fields.Text(
        default='Use the Test Lab buttons to exercise the complete AlertOne lifecycle.',
    )
    test_due_datetime = fields.Datetime(
        string='Test Due Date/Time', required=True,
        default=lambda self: fields.Datetime.now() + timedelta(minutes=15),
    )
    severity_id = fields.Many2one(
        'alertone.severity', required=True, ondelete='restrict',
        default=_default_severity,
    )
    alert_type_id = fields.Many2one(
        'alertone.alert.type', required=True, ondelete='restrict',
        default=_default_alert_type,
    )
    assigned_user_id = fields.Many2one(
        'res.users', required=True, default=lambda self: self.env.user,
        domain="[('share', '=', False)]", check_company=True,
    )
    recipient_group_ids = fields.Many2many(
        'alertone.recipient.group',
        'alertone_test_lab_recipient_group_rel',
        'lab_id', 'group_id',
        string='Recipient Groups', check_company=True,
    )
    recipient_partner_ids = fields.Many2many(
        'res.partner',
        'alertone_test_lab_recipient_partner_rel',
        'lab_id', 'partner_id',
        string='Direct Test Recipients',
    )
    channel_ids = fields.Many2many(
        'alertone.channel',
        'alertone_test_lab_channel_rel',
        'lab_id', 'channel_id',
        string='Test Channels',
        default=_default_channels,
    )
    test_email = fields.Boolean(
        string='Include Email Test',
        help='When enabled, the full self-test also queues an AlertOne email to the current test recipient. Email is OFF by default to avoid accidental mail during functional testing.',
    )

    generated_rule_id = fields.Many2one(
        'alertone.alert.rule', string='Test Rule', readonly=True, copy=False,
        ondelete='set null',
    )
    generated_alert_id = fields.Many2one(
        'alertone.alert', string='Latest Test Alert', readonly=True, copy=False,
        ondelete='set null',
    )
    latest_alert_state = fields.Selection(
        related='generated_alert_id.state', string='Latest Alert State', readonly=True,
    )
    latest_alert_reference = fields.Char(
        related='generated_alert_id.reference', string='Latest Alert Reference', readonly=True,
    )

    last_run_at = fields.Datetime(readonly=True, copy=False)
    last_result = fields.Text(readonly=True, copy=False)
    result_ids = fields.One2many(
        'alertone.test.result', 'lab_id', string='Test Results', readonly=True,
    )
    passed_count = fields.Integer(compute='_compute_result_counts')
    failed_count = fields.Integer(compute='_compute_result_counts')
    skipped_count = fields.Integer(compute='_compute_result_counts')
    result_count = fields.Integer(compute='_compute_result_counts')

    @api.depends('result_ids.status')
    def _compute_result_counts(self):
        for lab in self:
            lab.result_count = len(lab.result_ids)
            lab.passed_count = len(lab.result_ids.filtered(lambda r: r.status == 'pass'))
            lab.failed_count = len(lab.result_ids.filtered(lambda r: r.status == 'fail'))
            lab.skipped_count = len(lab.result_ids.filtered(lambda r: r.status == 'skipped'))

    def _check_test_admin(self):
        if self.env.su or self.env.user.has_group('alertone.group_alertone_admin'):
            return True
        raise AccessError(_('AlertOne System Test Lab is restricted to AlertOne Administrators.'))

    def _ensure_defaults(self):
        for lab in self:
            vals = {}
            if not lab.severity_id:
                vals['severity_id'] = self.env.ref('alertone.severity_medium').id
            if not lab.alert_type_id:
                vals['alert_type_id'] = self.env.ref('alertone.type_system').id
            if not lab.assigned_user_id:
                vals['assigned_user_id'] = self.env.user.id
            if not lab.recipient_partner_ids:
                vals['recipient_partner_ids'] = [Command.set([self.env.user.partner_id.id])]
            if not lab.channel_ids:
                vals['channel_ids'] = [Command.set(self._default_channels())]
            if vals:
                lab.sudo().write(vals)
        return True

    def _test_group_code(self):
        self.ensure_one()
        return f'ALERTONE_TEST_{self.company_id.id}_{self.id}'

    def _test_rule_code(self):
        self.ensure_one()
        return f'ALERTONE_SYSTEM_TEST_{self.company_id.id}_{self.id}'

    def _ensure_test_recipient_group(self):
        self.ensure_one()
        self._check_test_admin()
        self._ensure_defaults()
        Group = self.env['alertone.recipient.group'].sudo()
        group = Group.search([
            ('code', '=', self._test_group_code()),
            ('company_id', '=', self.company_id.id),
        ], limit=1)
        vals = {
            'name': f'AlertOne Test Recipients #{self.id}',
            'code': self._test_group_code(),
            'company_id': self.company_id.id,
            'manager_user_id': self.assigned_user_id.id,
            # Put the same partner in group + direct recipients on purpose.
            # The engine must deduplicate it in recipient_partner_ids snapshot.
            'member_partner_ids': [Command.set([self.env.user.partner_id.id])],
            'default_channel_ids': [Command.set(self.channel_ids.ids)],
            'description': 'Generated by AlertOne System Test Lab. Safe to archive after testing.',
            'active': True,
        }
        if group:
            group.write(vals)
        else:
            group = Group.create(vals)
        if group not in self.recipient_group_ids:
            self.sudo().write({'recipient_group_ids': [Command.link(group.id)]})
        return group

    def _ensure_test_rule(self):
        self.ensure_one()
        self._check_test_admin()
        self._ensure_defaults()
        group = self._ensure_test_recipient_group()
        IrModel = self.env['ir.model'].sudo()
        IrField = self.env['ir.model.fields'].sudo()
        model = IrModel._get('alertone.test.lab')
        date_field = IrField._get('alertone.test.lab', 'test_due_datetime')
        if not model or not date_field:
            raise UserError(_('AlertOne Test Lab model metadata is not available. Upgrade the module and try again.'))

        Rule = self.env['alertone.alert.rule'].sudo()
        rule = Rule.search([('code', '=', self._test_rule_code())], limit=1)
        rule_vals = {
            'name': f'AlertOne System Test Rule #{self.id}',
            'code': self._test_rule_code(),
            'active': True,
            'company_id': self.company_id.id,
            'source_application': 'AlertOne Test Lab',
            'alert_type_id': self.alert_type_id.id,
            'default_severity_id': self.severity_id.id,
            'trigger_type': 'date',
            'model_id': model.id,
            'date_field_id': date_field.id,
            'domain_expression': f"[('id', '=', {self.id}), ('active', '=', True)]",
            'title_template': self.test_title,
            'message_template': self.test_message,
            'recommended_action_template': self.recommended_action or '',
            'assignment_strategy': 'fixed_user',
            'assigned_user_id': self.assigned_user_id.id,
            'assigned_team_id': False,
            'recipient_group_ids': [Command.set([group.id])],
            # Duplicate current partner intentionally to verify deduplication.
            'recipient_partner_ids': [Command.set([self.env.user.partner_id.id])],
            'recipient_channel_ids': [Command.set(self.channel_ids.ids)],
            'allow_snooze': True,
            'allow_acknowledge': True,
            'allow_dismiss': True,
            'allow_reopen': True,
            'reminder_enabled': True,
            'reminder_interval_minutes': 1,
            'stop_reminder_on_acknowledge': False,
            'notify_on_create': True,
            'notify_on_reminder': True,
            'notify_on_escalate': True,
            'notify_on_resolve': True,
            'evaluation_interval_minutes': 1,
            'next_evaluation_at': False,
            'evaluation_cursor_id': 0,
        }
        if rule:
            rule.write(rule_vals)
        else:
            rule = Rule.create(rule_vals)

        Stage = self.env['alertone.rule.stage'].sudo()
        stage = Stage.search([('rule_id', '=', rule.id), ('code', '=', 'DUE')], limit=1)
        stage_vals = {
            'rule_id': rule.id,
            'name': 'Due Now',
            'code': 'DUE',
            'sequence': 10,
            'active': True,
            'offset_value': 0,
            'offset_unit': 'days',
            'severity_id': self.severity_id.id,
            'assigned_user_id': self.assigned_user_id.id,
            'assigned_team_id': False,
            'recipient_group_ids': [Command.set([group.id])],
            'recipient_partner_ids': [Command.set([self.env.user.partner_id.id])],
            'recipient_channel_ids': [Command.set(self.channel_ids.ids)],
            'reminder_interval_minutes': 1,
        }
        if stage:
            stage.write(stage_vals)
        else:
            stage = Stage.create(stage_vals)

        Escalation = self.env['alertone.escalation.rule'].sudo()
        escalation = Escalation.search([('rule_id', '=', rule.id), ('level', '=', 1)], limit=1)
        high = self.env.ref('alertone.severity_high')
        escalation_vals = {
            'name': 'System Test Escalation Level 1',
            'rule_id': rule.id,
            'active': True,
            'sequence': 10,
            'level': 1,
            'delay_value': 0,
            'delay_unit': 'minutes',
            'severity_id': high.id,
            'assign_user_id': self.assigned_user_id.id,
            'assign_team_id': False,
            'recipient_mode': 'add',
            'recipient_group_ids': [Command.set([group.id])],
            'recipient_partner_ids': [Command.set([self.env.user.partner_id.id])],
            'recipient_channel_ids': [Command.set(self.channel_ids.ids)],
            'notify_email': False,
            'create_activity': True,
        }
        if escalation:
            escalation.write(escalation_vals)
        else:
            escalation = Escalation.create(escalation_vals)

        self.sudo().write({'generated_rule_id': rule.id})
        return rule

    def _new_test_dedup_key(self):
        self.ensure_one()
        stamp = fields.Datetime.to_string(fields.Datetime.now()).replace(' ', 'T')
        return f'ALERTONE_TEST:{self.id}:{stamp}:{time.time_ns()}'

    def _create_test_alert(self, *, via_rule_engine=False):
        self.ensure_one()
        self._check_test_admin()
        self._ensure_defaults()
        rule = self._ensure_test_rule()

        if via_rule_engine:
            # The real date-rule engine requires the source due value to be due.
            due = fields.Datetime.now() - timedelta(minutes=2)
            self.sudo().write({'test_due_datetime': due})
            rule.sudo().write({'next_evaluation_at': False, 'evaluation_cursor_id': 0})
            rule.sudo()._evaluate_rule()
            alert = self.env['alertone.alert'].sudo().search([
                ('rule_id', '=', rule.id),
                ('res_model', '=', self._name),
                ('res_id', '=', self.id),
            ], order='id desc', limit=1)
            if not alert:
                raise UserError(_('Rule engine did not create an AlertOne alert.'))
        else:
            due = self.test_due_datetime or (fields.Datetime.now() + timedelta(minutes=15))
            alert = self.env['alertone.alert'].sudo()._create_from_source(
                rule.code,
                self,
                stage_code='DUE',
                due_value=due,
                name=self.test_title,
                source_application='AlertOne Test Lab',
                severity_id=self.severity_id.id,
                alert_type_id=self.alert_type_id.id,
                assigned_user_id=self.assigned_user_id.id,
                assigned_team_id=False,
                recipient_group_ids=[Command.set(self.recipient_group_ids.ids)],
                direct_recipient_partner_ids=[Command.set(self.recipient_partner_ids.ids)],
                channel_ids=[Command.set(self.channel_ids.ids)],
                alert_message=self.test_message,
                recommended_action=self.recommended_action,
                dedup_key=self._new_test_dedup_key(),
            )
        self.sudo().write({'generated_alert_id': alert.id, 'generated_rule_id': rule.id})
        return alert

    def _append_result(self, code, name, status, detail, duration_ms=0):
        self.ensure_one()
        return self.env['alertone.test.result'].sudo().create({
            'lab_id': self.id,
            'sequence': self.env['alertone.test.result'].sudo().search_count([('lab_id', '=', self.id)]) + 1,
            'code': code,
            'name': name,
            'status': status,
            'detail': str(detail or ''),
            'executed_at': fields.Datetime.now(),
            'duration_ms': int(duration_ms),
        })

    def _run_case(self, code, name, callback, *, skip=False, skip_detail=''):
        self.ensure_one()
        if skip:
            self._append_result(code, name, 'skipped', skip_detail or _('Skipped by configuration.'))
            return True
        started = time.perf_counter()
        try:
            with self.env.cr.savepoint():
                detail = callback()
            elapsed = (time.perf_counter() - started) * 1000
            self._append_result(code, name, 'pass', detail or 'PASS', elapsed)
            return True
        except Exception as exc:  # Test Lab intentionally captures individual failures.
            elapsed = (time.perf_counter() - started) * 1000
            _logger.exception('AlertOne System Test %s failed', code)
            self._append_result(code, name, 'fail', f'{type(exc).__name__}: {exc}', elapsed)
            return False

    # ------------------------------------------------------------------
    # Individual functional test actions
    # ------------------------------------------------------------------
    def action_prepare_test(self):
        self.ensure_one()
        self._check_test_admin()
        self._ensure_defaults()
        group = self._ensure_test_recipient_group()
        rule = self._ensure_test_rule()
        self.message_post(body=_('AlertOne Test Lab prepared. Recipient Group: %s; Rule: %s.', group.display_name, rule.display_name))
        return True

    def action_create_test_alert(self):
        self.ensure_one()
        alert = self._create_test_alert(via_rule_engine=False)
        self._append_result(
            'MANUAL-CREATE',
            'Create test alert',
            'pass',
            f'{alert.reference} created in state {alert.state}.',
        )
        # Stay on the Test Lab so the next acceptance action (Send Popup Now)
        # remains visible.  The generated alert can still be opened through the
        # Latest Alert smart button.
        return {
            'type': 'ir.actions.act_window',
            'name': _('AlertOne System Test'),
            'res_model': 'alertone.test.lab',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }

    def action_open_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            raise UserError(_('Create or run a test alert first.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('AlertOne Test Alert'),
            'res_model': 'alertone.alert',
            'view_mode': 'form',
            'res_id': self.generated_alert_id.id,
            'target': 'current',
        }

    def action_open_rule(self):
        self.ensure_one()
        if not self.generated_rule_id:
            raise UserError(_('Prepare the test rule first.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('AlertOne Test Rule'),
            'res_model': 'alertone.alert.rule',
            'view_mode': 'form',
            'res_id': self.generated_rule_id.id,
            'target': 'current',
        }

    def action_view_results(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('System Test Results'),
            'res_model': 'alertone.test.result',
            'view_mode': 'list',
            'domain': [('lab_id', '=', self.id)],
            'context': {'create': False, 'edit': False, 'delete': False},
            'target': 'current',
        }

    def action_acknowledge_test_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        self.generated_alert_id.with_user(self.env.user).action_acknowledge()
        return True

    def action_snooze_test_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        alert = self.generated_alert_id.with_user(self.env.user)
        alert._snooze(fields.Datetime.now() + timedelta(minutes=1), _('AlertOne Test Lab snooze test.'))
        return True

    def action_wake_test_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            raise UserError(_('No test alert exists.'))
        self.generated_alert_id.with_user(self.env.user).action_wake_now()
        return True

    def action_process_test_reminder(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        alert = self.generated_alert_id
        if alert.is_closed:
            alert.with_user(self.env.user).action_reopen()
        if alert.state == 'snoozed':
            alert.with_user(self.env.user).action_wake_now()
        alert.sudo().write({'next_reminder_datetime': fields.Datetime.now() - timedelta(seconds=1)})
        alert.sudo()._system_process_reminder(now=fields.Datetime.now())
        return True

    def action_process_test_escalation(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        alert = self.generated_alert_id
        if alert.is_closed:
            alert.with_user(self.env.user).action_reopen()
        if alert.state == 'snoozed':
            alert.with_user(self.env.user).action_wake_now()
        alert.sudo().write({
            'state': 'active',
            'due_datetime': fields.Datetime.now() - timedelta(minutes=2),
            'escalation_level': 0,
        })
        alert.sudo()._system_process_escalation(now=fields.Datetime.now())
        return True

    def action_resolve_test_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        self.generated_alert_id.with_user(self.env.user)._resolve(
            note=_('Resolved by AlertOne System Test Lab.'),
            code='SYSTEM_TEST',
        )
        return True

    def action_reopen_test_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            raise UserError(_('No test alert exists.'))
        self.generated_alert_id.with_user(self.env.user).action_reopen()
        return True

    def action_dismiss_test_alert(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        alert = self.generated_alert_id
        if alert.state in ('resolved', 'dismissed', 'expired', 'cancelled'):
            alert.with_user(self.env.user).action_reopen()
        alert.with_user(self.env.user)._dismiss(_('Dismissed by AlertOne System Test Lab.'))
        return True

    def action_send_test_notification(self):
        self.ensure_one()
        if not self.generated_alert_id:
            self._create_test_alert()
        self.generated_alert_id._send_notifications(
            'reminder', event_key=f'manual-test:{time.time_ns()}'
        )
        return True

    def action_send_popup_now(self):
        """Send one isolated real-time popup to the current logged-in user.

        This deliberately bypasses the other configured channels so an administrator
        can visually verify the browser popup without creating Activity/Email noise.
        """
        self.ensure_one()
        self._check_test_admin()
        if not self.generated_alert_id:
            self._create_test_alert()
        alert = self.generated_alert_id
        popup = self.env.ref('alertone.channel_popup')
        partner = self.env.user.partner_id
        key = f'popup-now:{time.time_ns()}'
        delivery = alert.sudo()._notify_popup(
            'reminder', key, partner, popup, user=self.env.user,
        )
        if not delivery or delivery.state != 'delivered':
            raise UserError(_(
                'Popup could not be dispatched. Delivery state: %(state)s. Error: %(error)s',
                state=delivery.state if delivery else 'missing',
                error=delivery.error if delivery else '',
            ))
        return True

    def action_clear_results(self):
        self.ensure_one()
        self._check_test_admin()
        self.result_ids.sudo().unlink()
        self.sudo().write({
            'test_status': 'draft',
            'last_run_at': False,
            'last_result': False,
        })
        return True

    # ------------------------------------------------------------------
    # End-to-end self-test
    # ------------------------------------------------------------------
    def action_run_full_self_test(self):
        self.ensure_one()
        self._check_test_admin()
        self.result_ids.sudo().unlink()
        self.sudo().write({'test_status': 'running', 'last_run_at': fields.Datetime.now(), 'last_result': False})
        self._ensure_defaults()
        # Full Self-Test uses a controlled baseline so a user's message-trial
        # configuration (for example CRITICAL severity with snooze disabled) does
        # not produce a false infrastructure failure.
        required_channels = self.env['alertone.channel'].browse([
            self.env.ref('alertone.channel_in_app').id,
            self.env.ref('alertone.channel_popup').id,
            self.env.ref('alertone.channel_mail_activity').id,
            self.env.ref('alertone.channel_chatter').id,
        ])
        if self.test_email:
            required_channels |= self.env.ref('alertone.channel_email')
        self.sudo().write({
            'severity_id': self.env.ref('alertone.severity_medium').id,
            'alert_type_id': self.env.ref('alertone.type_system').id,
            # Email is excluded unless Include Email Test is explicitly enabled.
            'channel_ids': [Command.set(required_channels.ids)],
        })

        def master_data_case():
            required = [
                'alertone.severity_info', 'alertone.severity_medium', 'alertone.severity_high',
                'alertone.severity_critical', 'alertone.type_system',
                'alertone.channel_in_app', 'alertone.channel_popup', 'alertone.channel_mail_activity', 'alertone.channel_chatter',
                'alertone.mail_activity_type_alert_followup', 'alertone.mail_template_alert_notification',
                'alertone.cron_alertone_evaluate_rules', 'alertone.cron_alertone_wake_snoozed',
                'alertone.cron_alertone_process_reminders', 'alertone.cron_alertone_process_escalations',
                'alertone.cron_alertone_expire_alerts', 'alertone.cron_alertone_cleanup',
            ]
            missing = [xmlid for xmlid in required if not self.env.ref(xmlid, raise_if_not_found=False)]
            if missing:
                raise ValidationError(_('Missing AlertOne master data: %s', ', '.join(missing)))
            return f'{len(required)} required master/config records found.'

        self._run_case('ST01', 'Master data and cron definitions', master_data_case)

        def recipient_case():
            group = self._ensure_test_recipient_group()
            if self.env.user.partner_id not in group.member_partner_ids:
                raise ValidationError(_('Current user contact is missing from the test Recipient Group.'))
            return f'Recipient Group {group.code} prepared with {len(group.member_partner_ids)} contact(s).'

        self._run_case('ST02', 'Recipient Group setup', recipient_case)

        def rule_engine_case():
            alert = self._create_test_alert(via_rule_engine=True)
            if alert.state != 'active':
                raise ValidationError(_('Expected ACTIVE after rule evaluation, got %s.', alert.state))
            if alert.res_model != self._name or alert.res_id != self.id:
                raise ValidationError(_('Generated alert does not point back to the Test Lab source record.'))
            return f'{alert.reference} created by the real date-rule engine.'

        self._run_case('ST03', 'Date rule engine creates alert', rule_engine_case)

        def recipient_snapshot_case():
            alert = self.generated_alert_id
            if not alert:
                raise ValidationError(_('No generated test alert is available.'))
            current_partner = self.env.user.partner_id
            matches = alert.recipient_partner_ids.filtered(lambda p: p == current_partner)
            if len(matches) != 1:
                raise ValidationError(_('Recipient deduplication failed; expected current contact exactly once.'))
            if not alert.recipient_snapshot_at:
                raise ValidationError(_('Recipient snapshot timestamp is missing.'))
            return f'Recipient snapshot deduplicated to {len(alert.recipient_partner_ids)} unique contact(s).'

        self._run_case('ST04', 'Recipient snapshot and deduplication', recipient_snapshot_case)

        def acknowledge_case():
            alert = self.generated_alert_id.with_user(self.env.user)
            alert.action_acknowledge()
            if alert.state != 'acknowledged' or not alert.acknowledged_at:
                raise ValidationError(_('Acknowledge lifecycle transition failed.'))
            return f'{alert.reference} acknowledged by {self.env.user.display_name}.'

        self._run_case('ST05', 'Acknowledge lifecycle', acknowledge_case)

        def snooze_wake_case():
            alert = self.generated_alert_id.with_user(self.env.user)
            alert._snooze(fields.Datetime.now() + timedelta(minutes=5), 'System Test Lab')
            if alert.state != 'snoozed':
                raise ValidationError(_('Snooze transition failed.'))
            # Force the clock condition only inside this explicit test model so the
            # real wake-up cron can be executed immediately without waiting five minutes.
            self.env.cr.execute(
                'UPDATE alertone_alert SET snooze_until = %s WHERE id = %s',
                [fields.Datetime.now() - timedelta(seconds=1), alert.id],
            )
            alert.invalidate_recordset(['snooze_until'])
            alert.sudo()._system_wake_snoozed(now=fields.Datetime.now())
            alert.invalidate_recordset(['state', 'snooze_until'])
            if alert.state != 'active' or alert.snooze_until:
                raise ValidationError(_('Wake Snoozed cron did not reactivate the test alert.'))
            return 'Snooze and real wake-up cron PASS.'

        self._run_case('ST06', 'Snooze and wake-up cron', snooze_wake_case)

        def reminder_case():
            alert = self.generated_alert_id
            alert.sudo().write({'next_reminder_datetime': fields.Datetime.now() - timedelta(seconds=1)})
            before = self.env['alertone.alert.history'].sudo().search_count([
                ('alert_id', '=', alert.id), ('event_type', '=', 'reminder_sent')
            ])
            alert.sudo()._system_process_reminder(now=fields.Datetime.now())
            after = self.env['alertone.alert.history'].sudo().search_count([
                ('alert_id', '=', alert.id), ('event_type', '=', 'reminder_sent')
            ])
            if after <= before:
                raise ValidationError(_('Reminder cron did not create REMINDER_SENT history.'))
            return f'Reminder cron processed; {after - before} reminder event(s) added.'

        self._run_case('ST07', 'Reminder cron and notification routing', reminder_case)

        def escalation_case():
            alert = self.generated_alert_id
            if alert.state == 'snoozed':
                alert.with_user(self.env.user).action_wake_now()
            alert.sudo().write({
                'state': 'active',
                'due_datetime': fields.Datetime.now() - timedelta(minutes=2),
                'escalation_level': 0,
            })
            alert.sudo()._system_process_escalation(now=fields.Datetime.now())
            alert.invalidate_recordset(['state', 'escalation_level', 'severity_id'])
            if alert.state != 'escalated' or alert.escalation_level != 1:
                raise ValidationError(_('Escalation cron did not reach Level 1.'))
            return f'Escalated to level {alert.escalation_level} with severity {alert.severity_id.display_name}.'

        self._run_case('ST08', 'Escalation cron', escalation_case)

        def resolve_case():
            alert = self.generated_alert_id.with_user(self.env.user)
            alert._resolve('AlertOne System Test Lab resolution.', 'SYSTEM_TEST')
            if alert.state != 'resolved' or not alert.resolved_at:
                raise ValidationError(_('Resolve lifecycle transition failed.'))
            return f'{alert.reference} resolved.'

        self._run_case('ST09', 'Resolve lifecycle', resolve_case)

        def reopen_case():
            alert = self.generated_alert_id.with_user(self.env.user)
            alert.action_reopen()
            if alert.state != 'active':
                raise ValidationError(_('Reopen lifecycle transition failed.'))
            return f'{alert.reference} reopened to ACTIVE.'

        self._run_case('ST10', 'Reopen lifecycle', reopen_case)

        def source_action_case():
            user_alert = self.generated_alert_id.with_user(self.env.user)
            user_alert.check_access('read')
            self.with_user(self.env.user).check_access('read')
            action = user_alert.action_open_source()
            if action.get('res_model') != self._name or action.get('res_id') != self.id:
                raise ValidationError(_('Open Source action returned an incorrect source target.'))
            return 'Alert + source are readable through normal ACL and Open Source targets the Test Lab record.'

        self._run_case('ST11', 'Source record action and ACL path', source_action_case)

        def delivery_case():
            alert = self.generated_alert_id
            alert._send_notifications('reminder', event_key=f'self-test:{time.time_ns()}')
            deliveries = alert.delivery_ids
            if not deliveries:
                raise ValidationError(_('No notification delivery audit records were produced.'))
            states = ', '.join(sorted(set(deliveries.mapped('state'))))
            return f'{len(deliveries)} delivery audit record(s); states: {states}.'

        self._run_case('ST12', 'Notification delivery audit', delivery_case)

        def popup_case():
            alert = self.generated_alert_id
            popup = self.env.ref('alertone.channel_popup')
            partner = self.env.user.partner_id
            key = f'popup-self-test:{time.time_ns()}'
            delivery = alert.sudo()._notify_popup(
                'reminder', key, partner, popup, user=self.env.user,
            )
            if not delivery or delivery.state != 'delivered':
                raise ValidationError(_(
                    'Popup delivery was not dispatched. State: %(state)s. Error: %(error)s',
                    state=delivery.state if delivery else 'missing',
                    error=delivery.error if delivery else '',
                ))
            return 'Real-time interactive Popup / Toast dispatched to the current Odoo user through bus alertone_popup.'

        self._run_case('ST13', 'Interactive Popup / Toast delivery', popup_case)

        def email_case():
            partner = self.env.user.partner_id
            if not partner.email:
                raise ValidationError(_('Current user Contact has no email address.'))
            email_channel = self.env.ref('alertone.channel_email')
            alert = self.generated_alert_id
            alert.sudo().write({'channel_ids': [Command.link(email_channel.id)]})
            key = f'email-self-test:{time.time_ns()}'
            alert._send_notifications('reminder', event_key=key)
            delivery = self.env['alertone.delivery'].sudo().search([
                ('alert_id', '=', alert.id),
                ('partner_id', '=', partner.id),
                ('channel_id', '=', email_channel.id),
                ('event', '=', 'reminder'),
            ], order='id desc', limit=1)
            if not delivery or delivery.state not in ('queued', 'delivered'):
                raise ValidationError(_('Email delivery was not queued/delivered. State: %s', delivery.state if delivery else 'missing'))
            return f'Email test delivery state: {delivery.state}.'

        self._run_case(
            'ST14', 'Optional email queue test', email_case,
            skip=not self.test_email,
            skip_detail='Email Test is OFF. Enable Include Email Test to exercise mail queue delivery.',
        )

        def dismiss_case():
            alert = self.generated_alert_id.with_user(self.env.user)
            if alert.is_closed:
                alert.action_reopen()
            alert._dismiss('AlertOne System Test Lab final lifecycle test.')
            if alert.state != 'dismissed':
                raise ValidationError(_('Dismiss lifecycle transition failed.'))
            return f'{alert.reference} dismissed as final test state.'

        self._run_case('ST15', 'Dismiss lifecycle', dismiss_case)

        self.invalidate_recordset(['result_ids'])
        failed = self.result_ids.filtered(lambda r: r.status == 'fail')
        final_status = 'fail' if failed else 'pass'
        summary = _(
            'AlertOne self-test %(status)s. PASS=%(passed)s, FAIL=%(failed)s, SKIPPED=%(skipped)s.',
            status=final_status.upper(),
            passed=len(self.result_ids.filtered(lambda r: r.status == 'pass')),
            failed=len(failed),
            skipped=len(self.result_ids.filtered(lambda r: r.status == 'skipped')),
        )
        self.sudo().write({
            'test_status': final_status,
            'last_result': summary,
            'last_run_at': fields.Datetime.now(),
        })
        self.message_post(body=summary)
        return True


class AlertOneTestResult(models.Model):
    _name = 'alertone.test.result'
    _description = 'AlertOne System Test Result'
    _order = 'sequence, id'

    lab_id = fields.Many2one('alertone.test.lab', required=True, index=True, ondelete='cascade')
    company_id = fields.Many2one(related='lab_id.company_id', store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    status = fields.Selection(
        [('pass', 'PASS'), ('fail', 'FAIL'), ('skipped', 'SKIPPED')],
        required=True, index=True,
    )
    detail = fields.Text()
    executed_at = fields.Datetime(required=True, default=fields.Datetime.now, index=True)
    duration_ms = fields.Integer(string='Duration (ms)')
