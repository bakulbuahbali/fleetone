"""Use AlertOne's bridge API; ordinary AlertOne alerts retain their existing lifecycle."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from .common import is_internal, internal_context


class AlertOneRule(models.Model):
    _inherit = "alertone.alert.rule"
    fleetone_bridge_binding_id = fields.Many2one(
        "fleetone.alertone.binding",
        readonly=True,
        ondelete="restrict",
        copy=False,
        index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env) and any(
            v.get("fleetone_bridge_binding_id") for v in vals_list
        ):
            raise AccessError(
                _("Create managed FleetOne rules through the binding workflow.")
            )
        return super().create(vals_list)

    def write(self, vals):
        managed = {
            "code",
            "active",
            "company_id",
            "model_id",
            "date_field_id",
            "trigger_type",
            "source_application",
            "fleetone_bridge_binding_id",
            "assigned_user_id",
            "assigned_team_id",
            "assignment_strategy",
            "recipient_group_ids",
            "recipient_partner_ids",
            "recipient_channel_ids",
            "default_severity_id",
            "alert_type_id",
            "title_template",
            "message_template",
            "auto_resolve",
            "reminder_interval_minutes",
        }
        if (
            not is_internal(self.env)
            and (managed.intersection(vals))
            and any(r.fleetone_bridge_binding_id for r in self)
        ):
            raise AccessError(
                _(
                    "Pause and configure the FleetOne binding for managed source/routing fields. Native escalation and Snooze policies remain configurable in AlertOne."
                )
            )
        return super().write(vals)

    def unlink(self):
        if any(r.fleetone_bridge_binding_id for r in self):
            raise AccessError(_("Managed bridge rules are retained for audit."))
        return super().unlink()


class AlertOneAlert(models.Model):
    _inherit = "alertone.alert"
    fleetone_bridge_binding_id = fields.Many2one(
        "fleetone.alertone.binding",
        readonly=True,
        ondelete="restrict",
        copy=False,
        index=True,
    )
    fleetone_bridge_episode_id = fields.Many2one(
        "fleetone.alertone.episode",
        readonly=True,
        ondelete="restrict",
        copy=False,
        index=True,
    )

    fleetone_bridge_vehicle_id = fields.Many2one(
        "fleet.vehicle", readonly=True, ondelete="restrict", copy=False, index=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            binding = (
                self.env["alertone.alert.rule"]
                .sudo()
                .browse(vals.get("rule_id"))
                .fleetone_bridge_binding_id
                if vals.get("rule_id")
                else False
            )
            if (
                binding
                or vals.get("fleetone_bridge_binding_id")
                or vals.get("fleetone_bridge_episode_id")
                or vals.get("fleetone_bridge_vehicle_id")
            ):
                if not is_internal(self.env):
                    raise AccessError(
                        _(
                            "Managed bridge alerts must be created by the guarded evaluator."
                        )
                    )
                episode = (
                    self.env["fleetone.alertone.episode"]
                    .sudo()
                    .browse(self.env.context.get("_bridge_episode_id"))
                    .exists()
                )
                if (
                    not episode
                    or episode.binding_id != binding
                    or vals.get("company_id") != binding.company_id.id
                ):
                    raise AccessError(_("Invalid bridge episode/company capability."))
                vals.update(
                    fleetone_bridge_binding_id=binding.id,
                    fleetone_bridge_episode_id=episode.id,
                    fleetone_bridge_vehicle_id=episode.vehicle_id.id,
                    res_name="%s #%s" % (episode.source_model, episode.source_res_id),
                )
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        provenance = {
            "fleetone_bridge_binding_id",
            "fleetone_bridge_episode_id",
            "fleetone_bridge_vehicle_id",
        }
        if not is_internal(self.env) and provenance.intersection(vals):
            raise AccessError(_("Bridge alert provenance cannot be changed directly."))
        managed = self.filtered("fleetone_bridge_binding_id")
        if (
            managed
            and not is_internal(self.env)
            and {
                "res_model",
                "res_id",
                "company_id",
                "rule_id",
                "res_name",
            }.intersection(vals)
        ):
            raise AccessError(_("Managed FleetOne alert source identity is immutable."))
        for alert in managed:
            users = self.env["res.users"].browse()
            if vals.get("assigned_user_id"):
                users |= self.env["res.users"].browse(vals["assigned_user_id"])
            if vals.get("assigned_team_id"):
                team = self.env["alertone.team"].browse(vals["assigned_team_id"])
                users |= team.member_ids | team.manager_id
            for user in users:
                if (
                    not user.active
                    or user.share
                    or alert.company_id not in user.company_ids
                    or not user.has_group("alertone.group_alertone_user")
                ):
                    raise ValidationError(
                        _(
                            "Assigned/escalated users must be active AlertOne users in the source company."
                        )
                    )
                source = (
                    self.env[alert.res_model]
                    .with_user(user)
                    .with_context(allowed_company_ids=[alert.company_id.id])
                    .browse(alert.res_id)
                    .exists()
                )
                if source:
                    source.check_access("read")
                else:
                    raise ValidationError(
                        _(
                            "The source no longer exists; review the current alert instead of reassigning it."
                        )
                    )
        result = super().write(vals)
        if "recipient_partner_ids" in vals and not (
            is_internal(self.env) and self.env.context.get("_bridge_pruning_recipients")
        ):
            for alert in managed:
                eligible = alert._bridge_eligible_partners(alert.recipient_partner_ids)
                if eligible != alert.recipient_partner_ids:
                    alert.sudo().with_context(
                        **internal_context(_bridge_pruning_recipients=True)
                    ).write({"recipient_partner_ids": [(6, 0, eligible.ids)]})
        return result

    def _bridge_eligible_partners(self, partners):
        self.ensure_one()
        if not self.fleetone_bridge_binding_id:
            return partners
        company = self.company_id
        eligible = self.env["res.partner"].sudo().browse()
        if self.res_model not in self.env:
            return eligible
        for partner in partners:
            users = partner.sudo().user_ids.filtered(
                lambda user: user.active and not user.share
            )
            allowed = bool(users)
            for user in users:
                if company not in user.company_ids or not user.has_group(
                    "alertone.group_alertone_user"
                ):
                    allowed = False
                    break
                source = (
                    self.env[self.res_model]
                    .with_user(user)
                    .with_context(allowed_company_ids=[company.id])
                    .browse(self.res_id)
                    .exists()
                )
                try:
                    if source:
                        source.check_access("read")
                    else:
                        allowed = False
                        break
                except AccessError:
                    allowed = False
                    break
            if allowed:
                eligible |= partner
        return eligible

    def _expanded_recipient_partners(self):
        partners = super()._expanded_recipient_partners()
        return (
            self._bridge_eligible_partners(partners)
            if self.fleetone_bridge_binding_id
            else partners
        )

    def _send_notifications(self, event="create", event_key=None):
        result = True
        for alert in self:
            if alert.fleetone_bridge_binding_id:
                if (
                    alert.fleetone_bridge_binding_id.state != "active"
                    and event != "create"
                ):
                    continue
                # Recheck source ACL before every delivery, including reminders/escalation.
                eligible = alert._bridge_eligible_partners(alert.recipient_partner_ids)
                if eligible != alert.recipient_partner_ids:
                    alert.sudo().write(
                        {"recipient_partner_ids": [(6, 0, eligible.ids)]}
                    )
                    alert._history(
                        "recipients_refreshed",
                        note="Bridge removed recipients whose current source access is no longer valid.",
                    )
            result = super(AlertOneAlert, alert)._send_notifications(event, event_key)
        return result
