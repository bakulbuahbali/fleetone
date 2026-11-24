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


class BindingRunner(models.Model):
    _inherit = "fleetone.alertone.binding"

    def _prepare_alertone_rule(self):
        self.ensure_one()
        profile = self.catalogue_id.profile
        type_code = (
            "financial"
            if profile == "FINANCE"
            else (
                "expiration"
                if profile in ("LEGAL", "WARRANTY")
                else (
                    "maintenance"
                    if profile in ("OIL", "PM")
                    else "system" if profile == "SYSTEM" else "operational"
                )
            )
        )
        values = {
            "name": "FleetOne — " + self.name,
            "code": "FOB-C%s-%s" % (self.company_id.id, self.code),
            "company_id": self.company_id.id,
            "source_application": "FleetOne",
            "trigger_type": "condition",
            "model_id": self.env["ir.model"].sudo()._get(self.source_model).id,
            "date_field_id": False,
            "domain_expression": "[]",
            "assignment_strategy": "fixed_user",
            "assigned_user_id": self.assigned_user_id.id,
            "assigned_team_id": False,
            "alert_type_id": self.env.ref("alertone.type_" + type_code).id,
            "default_severity_id": self.env.ref("alertone.severity_high").id,
            "title_template": self.name,
            "message_template": self.catalogue_id.trigger_note,
            "recipient_channel_ids": [(6, 0, self.channel_ids.ids)],
            "recipient_partner_ids": [],
            "recipient_group_ids": [],
            "auto_resolve": True,
            "reminder_interval_minutes": self.reminder_minutes,
            "active": True,
            "fleetone_bridge_binding_id": self.id,
        }
        Rule = self.env["alertone.alert.rule"].sudo().with_context(**internal_context())
        collision = Rule.search([("code", "=", values["code"])], limit=1)
        if collision and collision.fleetone_bridge_binding_id != self:
            raise ValidationError(
                _("The managed rule code is already owned by another AlertOne rule: %s")
                % values["code"]
            )
        if self.alert_rule_id:
            self.alert_rule_id.with_context(**internal_context()).write(values)
        else:
            values.update(notify_on_resolve=False, stop_reminder_on_acknowledge=False)
            rule = Rule.create(values)
            self.with_context(**internal_context()).write({"alert_rule_id": rule.id})

    def _candidate_where(self, model, node):
        """Push only safe stored scalar predicates to SQL; computed owner status stays in Python."""
        if not node:
            return []
        if "all" in node:
            return list(
                Domain.AND([self._candidate_where(model, n) for n in node["all"]])
            )
        if "any" in node:
            parts = [self._candidate_where(model, n) for n in node["any"]]
            return list(Domain.OR(parts)) if all(parts) else []
        if "." in node["field"] or isinstance(node.get("value"), dict):
            return []
        field = model._fields.get(node["field"])
        if not field or not field.store:
            return []
        op = node["op"]
        value = node.get("value")
        if op == "truth":
            op = "!=" if value else "="
            value = False
        return [(node["field"], op, value)]

    def _source_model_for_evaluator(self):
        return (
            self.env[self.source_model]
            .with_user(self.evaluator_id)
            .with_context(
                allowed_company_ids=[self.company_id.id],
                active_test=False,
                tz=self.timezone,
            )
        )

    def _exclusive_peers(self, spec):
        family = spec.get("exclusive_group")
        if not family:
            return self.browse()
        peers = self.sudo().search(
            [
                ("company_id", "=", self.company_id.id),
                ("source_model", "=", self.source_model),
                ("state", "=", "active"),
            ]
        )
        return peers.filtered(
            lambda peer: json.loads(peer.catalogue_id.spec_json).get("exclusive_group")
            == family
        )

    def _decision_for_source(self, source, spec, now, peers=None):
        source.check_access("read")
        if not source.filtered_domain(self._safe_selector()):
            return Decision()
        if peers:
            matches = peers.filtered(
                lambda peer: bool(source.filtered_domain(peer._safe_selector()))
            )
            matches = matches.sorted(
                key=lambda peer: (not bool(peer._safe_selector()), peer.id)
            )
            if matches and matches[0].id != self.id:
                return Decision(
                    summary="Reminder category owned by another active binding; duplicate suppressed."
                )
        return evaluate(source, spec, self._settings(), now)

    def _execute_batch(self, preview=False):
        self.ensure_one()
        # All entry points are either guarded public actions or the private cron.
        self.env.cr.execute(
            "SELECT pg_advisory_xact_lock(hashtext(%s),%s)",
            ("fleetone.alertone.binding", self.id),
        )
        self.invalidate_recordset()
        if not preview and self.state != "active":
            raise ValidationError(_("Binding is no longer active."))
        spec = self._source_contract()
        now = fields.Datetime.now()
        Run = (
            self.env["fleetone.alertone.run"].sudo().with_context(**internal_context())
        )
        run = Run.create(
            {
                "name": self.code + " / " + fields.Datetime.to_string(now),
                "binding_id": self.id,
                "mode": "preview" if preview else "live",
                "evaluator_id": self.evaluator_id.id,
            }
        )
        counters = {
            "evaluated_count": 0,
            "candidate_count": 0,
            "alerted_count": 0,
            "resolved_count": 0,
            "error_count": 0,
        }
        peers = self._exclusive_peers(spec)
        cursor = 0 if preview else self.cursor_id
        try:
            with self.env.cr.savepoint():
                Model = self._source_model_for_evaluator()
                Model.check_access("read")
                scope = [
                    (spec.get("company_path", "company_id"), "=", self.company_id.id)
                ]
                domain = list(
                    Domain.AND(
                        [
                            scope,
                            self._safe_selector(),
                            self._candidate_where(Model, spec.get("where")),
                            [("id", ">", cursor)],
                        ]
                    )
                )
                records = Model.search(domain, order="id", limit=BATCH_SIZE)
                for source in records:
                    try:
                        with self.env.cr.savepoint():
                            decision = self._decision_for_source(
                                source, spec, now, peers
                            )
                            counters["evaluated_count"] += 1
                            if decision.level:
                                counters["candidate_count"] += 1
                            outcome, alert = self._apply_decision(
                                source, decision, now, preview
                            )
                            if outcome == "alerted":
                                counters["alerted_count"] += 1
                            if outcome == "resolved":
                                counters["resolved_count"] += 1
                            if (preview and decision.level) or outcome in (
                                "alerted",
                                "resolved",
                            ):
                                self._log_line(run, source.id, outcome, decision, alert)
                    except Exception:
                        counters["error_count"] += 1
                        # Keep sensitive source data and arbitrary exception repr out of alerts/audit UI.
                        self._log_line(
                            run,
                            source.id,
                            "error",
                            Decision(),
                            detail="Source evaluation failed. Check evaluator ACL, source contract and server log.",
                        )
                        import logging

                        logging.getLogger(__name__).exception(
                            "FleetOne bridge %s source %s#%s failed",
                            self.code,
                            self.source_model,
                            source.id,
                        )
                if not preview:
                    self._reconcile_open_episodes(spec, now, run, counters, peers)
                    self.with_context(**internal_context()).write(
                        {
                            "cursor_id": (
                                records[-1].id if len(records) == BATCH_SIZE else 0
                            ),
                            "last_run_at": now,
                            "last_run_state": (
                                "partial" if counters["error_count"] else "done"
                            ),
                            "last_success_at": (
                                self.last_success_at if counters["error_count"] else now
                            ),
                            "next_run_at": now
                            + timedelta(minutes=self.evaluation_minutes),
                        }
                    )
                run.write(
                    {
                        **counters,
                        "state": "partial" if counters["error_count"] else "done",
                        "finished_at": fields.Datetime.now(),
                        "message": _(
                            "Bounded batch; at most %s new-source records plus %s open episodes."
                        )
                        % (BATCH_SIZE, BATCH_SIZE),
                    }
                )
        except Exception:
            import logging

            logging.getLogger(__name__).exception(
                "FleetOne bridge binding %s failed", self.id
            )
            run.write(
                {
                    **counters,
                    "alerted_count": 0,
                    "resolved_count": 0,
                    "state": "error",
                    "error_count": counters["error_count"] + 1,
                    "finished_at": fields.Datetime.now(),
                    "message": _(
                        "Evaluation failed; no automatic business resolution is assumed. Check server log and configuration."
                    ),
                }
            )
            if not preview:
                self.with_context(**internal_context()).write(
                    {
                        "last_run_at": now,
                        "last_run_state": "error",
                        "next_run_at": now + timedelta(minutes=self.evaluation_minutes),
                    }
                )
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.alertone.run",
            "res_id": run.id,
            "view_mode": "form",
        }

    def _log_line(self, run, source_id, result, decision, alert=False, detail=None):
        self.env["fleetone.alertone.run.line"].sudo().with_context(
            **internal_context()
        ).create(
            {
                "run_id": run.id,
                "source_model": self.source_model,
                "source_res_id": source_id,
                "result": result,
                "level": decision.level,
                "detail": detail or decision.summary,
                "alert_id": alert.id if alert else False,
            }
        )

    @api.model
    def _cron_evaluate(self):
        now = fields.Datetime.now()
        # Private cron entry point. Every business read still uses each binding's evaluator.
        bindings = self.sudo().search(
            [
                ("state", "=", "active"),
                "|",
                ("next_run_at", "=", False),
                ("next_run_at", "<=", now),
            ],
            order="next_run_at,id",
            limit=20,
        )
        for binding in bindings:
            try:
                with self.env.cr.savepoint():
                    binding._execute_batch()
            except Exception:
                import logging

                logging.getLogger(__name__).exception(
                    "FleetOne bridge configuration %s could not evaluate", binding.id
                )
                binding.invalidate_recordset()
                binding.with_context(**internal_context()).write(
                    {
                        "last_run_state": "error",
                        "last_run_at": now,
                        "validation_message": _(
                            "Source/configuration validation failed. Pause, correct and validate this binding."
                        ),
                        "next_run_at": now
                        + timedelta(minutes=binding.evaluation_minutes),
                    }
                )
        return True
