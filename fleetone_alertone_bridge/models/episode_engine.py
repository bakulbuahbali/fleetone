"""Bounded scheduler, source ACL isolation, episode reconciliation, and AlertOne handoff."""

from datetime import timedelta
import json
from odoo import api, fields, models, _
from odoo.fields import Domain
from odoo.exceptions import AccessError, ValidationError
from ..adapters.evaluator import evaluate
from ..services.policy import Decision, field_value
from .common import internal_context, require_manager, require_company

BATCH_SIZE = 100
OPEN_ALERT_STATES = ["new", "active", "acknowledged", "snoozed", "escalated"]


class BindingEpisodeEngine(models.Model):
    _inherit = "fleetone.alertone.binding"

    def _apply_decision(self, source, decision, now, preview=False):
        if preview:
            return ("preview" if decision.level else "kept"), False
        Episode = (
            self.env["fleetone.alertone.episode"]
            .sudo()
            .with_context(**internal_context())
        )
        episode = Episode.search(
            [
                ("binding_id", "=", self.id),
                ("source_model", "=", source._name),
                ("source_res_id", "=", source.id),
            ],
            limit=1,
        )
        if not decision.level:
            return self._clear_episode(episode, now), False
        vehicle = self.env["fleet.vehicle"].browse()
        if source._name == "fleet.vehicle":
            vehicle = source
        else:
            for candidate in ("current_vehicle_id", "vehicle_id"):
                field = source._fields.get(candidate)
                if (
                    field
                    and field.type == "many2one"
                    and field.comodel_name == "fleet.vehicle"
                ):
                    vehicle = source[candidate]
                    if vehicle:
                        break
        if vehicle and vehicle.company_id != self.company_id:
            vehicle = self.env["fleet.vehicle"].browse()
        if not episode:
            episode = Episode.create(
                {
                    "binding_id": self.id,
                    "source_model": source._name,
                    "source_res_id": source.id,
                    "source_reference": "%s #%s" % (source._name, source.id),
                    "vehicle_id": vehicle.id,
                    "first_seen_at": now,
                }
            )
        changed = (
            episode.state == "clear"
            or episode.cycle_key != decision.cycle
            or episode.vehicle_id != vehicle
        )
        previous = episode.current_alert_id
        generation = episode.generation + (1 if changed else 0)
        replace = changed or episode.level != decision.level or not previous
        if replace and previous and previous.state in OPEN_ALERT_STATES:
            previous.sudo()._resolve(
                note="Bridge stage/cycle superseded; this does not certify business completion.",
                code="BRIDGE_SUPERSEDED",
            )
        if not replace and previous.state not in OPEN_ALERT_STATES:
            if (
                self.reopen_after_hours
                and previous.write_date
                and (now - previous.write_date).total_seconds()
                >= self.reopen_after_hours * 3600
            ):
                previous.sudo().action_reopen()
                previous.sudo().write(
                    {
                        "next_reminder_datetime": now
                        + timedelta(minutes=self.reminder_minutes)
                    }
                )
            episode.write({"last_seen_at": now})
            return "kept", previous
        if not replace:
            episode.write({"last_seen_at": now})
            return "kept", previous
        if episode.vehicle_id != vehicle:
            episode.write({"vehicle_id": vehicle.id})
        partners = (
            self.assigned_user_id.partner_id
            | self.recipient_user_ids.mapped("partner_id")
            | self.recipient_group_ids.mapped("member_partner_ids")
        )
        # The assignee must be able to read the actual source, not merely its model.
        assigned = source.with_user(self.assigned_user_id).with_context(
            allowed_company_ids=[self.company_id.id]
        )
        assigned.check_access("read")
        severity = {1: "low", 2: "medium", 3: "high", 4: "critical"}[decision.level]
        revision = episode.revision + 1
        key = "FOB:%s:%s:%s:%s:%s" % (
            self.id,
            episode.id,
            generation,
            revision,
            decision.level,
        )
        alert = (
            self.env["alertone.alert"]
            .sudo()
            .with_context(**internal_context(_bridge_episode_id=episode.id))
            ._create_from_source(
                self.alert_rule_id.code,
                source,
                name="%s — %s — %s"
                % (
                    self.code,
                    self.name,
                    (
                        ("%s #%s" % (source._name, source.id))
                        if self.code == "FO-RMD-003"
                        else source.display_name[:100]
                    ),
                ),
                due_value=decision.due or False,
                dedup_key=key,
                severity_id=self.env.ref("alertone.severity_" + severity).id,
                recipient_group_ids=[(5, 0, 0)],
                direct_recipient_partner_ids=[(6, 0, partners.ids)],
                assigned_user_id=self.assigned_user_id.id,
                assigned_team_id=False,
                channel_ids=[(6, 0, self.channel_ids.ids)],
                alert_message="%s\n%s\nSumber: %s #%s"
                % (
                    self.catalogue_id.trigger_note,
                    decision.summary,
                    source._name,
                    source.id,
                ),
                recommended_action=self.catalogue_id.resolution_note,
            )
        )
        episode.write(
            {
                "state": "open",
                "cycle_key": decision.cycle,
                "generation": generation,
                "level": decision.level,
                "last_seen_at": now,
                "resolved_at": False,
                "current_alert_id": alert.id,
                "revision": revision,
            }
        )
        return "alerted", alert

    def _clear_episode(
        self,
        episode,
        now,
        note="Source condition cleared through owner data. Alert acknowledgement is not business completion.",
    ):
        if not episode or episode.state == "clear":
            return "kept"
        alert = episode.current_alert_id
        if alert and alert.state in OPEN_ALERT_STATES:
            alert.sudo()._resolve(note=note, code="BRIDGE_SOURCE_CLEAR")
        episode.write(
            {"state": "clear", "level": 0, "resolved_at": now, "last_seen_at": now}
        )
        return "resolved"

    def _reconcile_open_episodes(self, spec, now, run, counters, peers=None):
        Episode = (
            self.env["fleetone.alertone.episode"]
            .sudo()
            .with_context(**internal_context())
        )
        episodes = Episode.search(
            [
                ("binding_id", "=", self.id),
                ("state", "=", "open"),
                ("id", ">", self.reconcile_cursor_id),
            ],
            order="id",
            limit=BATCH_SIZE,
        )
        for episode in episodes:
            try:
                with self.env.cr.savepoint():
                    raw = (
                        self.env[self.source_model]
                        .sudo()
                        .with_context(active_test=False)
                        .browse(episode.source_res_id)
                        .exists()
                    )
                    # Sudo is limited to existence/company checks, never business decision evaluation.
                    if (
                        not raw
                        or field_value(raw, spec.get("company_path", "company_id"))
                        != self.company_id
                    ):
                        self._clear_episode(
                            episode,
                            now,
                            "Source deleted or moved out of company scope; monitor closed, not proof of payment/service.",
                        )
                        counters["resolved_count"] += 1
                        continue
                    source = self._source_model_for_evaluator().browse(raw.id)
                    decision = self._decision_for_source(source, spec, now, peers)
                    outcome, alert = self._apply_decision(source, decision, now)
                    if outcome == "resolved":
                        counters["resolved_count"] += 1
                    if outcome == "alerted":
                        counters["alerted_count"] += 1
                    if outcome in ("resolved", "alerted"):
                        self._log_line(run, source.id, outcome, decision, alert)
            except Exception:
                counters["error_count"] += 1
                self._log_line(
                    run,
                    episode.source_res_id,
                    "error",
                    Decision(),
                    detail="Open episode recheck failed; existing alert retained.",
                )
        self.with_context(**internal_context()).write(
            {
                "reconcile_cursor_id": (
                    episodes[-1].id if len(episodes) == BATCH_SIZE else 0
                )
            }
        )
