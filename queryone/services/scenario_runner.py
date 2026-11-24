import time

from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError


class _ScenarioAbort(Exception):
    """Internal control-flow exception used only to roll back an atomic scenario."""


class QueryOneScenarioRunner(models.AbstractModel):
    """Executes scenarios once, deterministically, without hidden retry loops."""

    _name = "queryone.scenario.runner"
    _description = "QueryOne Scenario Runner"

    def _run_scenario(self, scenario, parameters=None):
        scenario.ensure_one()
        if not self.env.user.has_group("queryone.group_queryone_operator"):
            raise AccessError(_("QueryOne Operator access is required to run scenarios."))
        if scenario.state != "active":
            raise UserError(_("Only active QueryOne scenarios can be executed."))

        parameters = dict(parameters or {})
        self._apply_rerun_policy_before_start(scenario)
        run = self._create_run(scenario, parameters)
        scenario._set_last_run(run)

        if scenario.atomicity == "scenario":
            self._run_atomic_scenario(run, parameters)
        else:
            self._run_step_atomic_scenario(run, parameters)
        return run

    def _create_run(self, scenario, parameters):
        policy = self.env["queryone.policy.service"]
        values = {
            "scenario_id": scenario.id,
            "user_id": self.env.user.id,
            "company_id": self.env.company.id,
            "database_name": self.env.cr.dbname,
            "environment_type": policy._environment(),
            "state": "running",
            "atomicity": scenario.atomicity,
            "rerun_policy": scenario.rerun_policy,
            "parameter_snapshot": self._mask_scenario_parameters(parameters),
            "started_at": fields.Datetime.now(),
            "running_lock_key": f"{scenario.id}:{self.env.company.id}",
        }
        return self.env["queryone.scenario.run"]._create_internal(values)

    def _run_step_atomic_scenario(self, run, parameters):
        failed_required = False
        optional_failures = False
        service = self.env["queryone.execution.service"].with_context(
            queryone_scenario_rerun_policy=run.rerun_policy,
            queryone_scenario_run_id=run.id,
        )

        for step in run.scenario_id.step_ids.filtered("active"):
            if not self._condition_matches(step, parameters):
                service._record_atomic_outcome(
                    step.query_id,
                    {},
                    None,
                    state="cancelled",
                    origin="scenario",
                    scenario_run=run,
                    scenario_step=step,
                    started_at=fields.Datetime.now(),
                )
                continue

            execution = service._run_query(
                step.query_id,
                parameters,
                preview=False,
                origin="scenario",
                scenario_run=run,
                scenario_step=step,
            )
            if execution.state != "success":
                if step.required:
                    failed_required = True
                    if step.stop_on_error:
                        break
                else:
                    optional_failures = True

        final_state = "failed" if failed_required else ("partial" if optional_failures else "success")
        self._finish_run(run, final_state)

    def _run_atomic_scenario(self, run, parameters):
        service = self.env["queryone.execution.service"].with_context(
            queryone_scenario_rerun_policy=run.rerun_policy,
            queryone_scenario_run_id=run.id,
        )
        outcomes = []
        abort = False

        try:
            with self.env.cr.savepoint():
                for step in run.scenario_id.step_ids.filtered("active"):
                    if not self._condition_matches(step, parameters):
                        outcomes.append(
                            {
                                "step": step,
                                "query": step.query_id,
                                "state": "cancelled",
                                "prepared": None,
                                "parameters": {},
                                "result": None,
                                "error": None,
                                "started_at": fields.Datetime.now(),
                                "duration_ms": 0,
                            }
                        )
                        continue

                    started_at = fields.Datetime.now()
                    started_clock = time.monotonic()
                    prepared = None
                    result = None
                    error = None
                    state = "success"

                    try:
                        prepared = service._prepare(step.query_id, parameters, preview=False)
                        with self.env.cr.savepoint():
                            result = service._execute_prepared(step.query_id, prepared, preview=False)
                            if step.rollback_strategy == "registry" and result.get("provenance"):
                                self.env["queryone.demo.registry"]._register_provenance(
                                    result["provenance"], run, step, execution=None
                                )
                    except Exception as exc:
                        error = exc
                        state = "blocked" if isinstance(exc, (AccessError, UserError)) else "failed"

                    outcomes.append(
                        {
                            "step": step,
                            "query": step.query_id,
                            "state": state,
                            "prepared": prepared,
                            "parameters": prepared["parameters"] if prepared else parameters,
                            "result": result,
                            "error": error,
                            "started_at": started_at,
                            "duration_ms": max(int((time.monotonic() - started_clock) * 1000), 0),
                        }
                    )

                    if state != "success" and step.required and step.stop_on_error:
                        abort = True
                        raise _ScenarioAbort()
        except _ScenarioAbort:
            pass

        if abort:
            for outcome in outcomes:
                if outcome["state"] == "success":
                    outcome["state"] = "rolled_back"
            final_state = "failed"
        else:
            required_failure = any(
                item["state"] in {"failed", "blocked"} and item["step"].required
                for item in outcomes
            )
            optional_failure = any(
                item["state"] in {"failed", "blocked"} and not item["step"].required
                for item in outcomes
            )
            final_state = "failed" if required_failure else ("partial" if optional_failure else "success")

        for outcome in outcomes:
            audit = service._record_atomic_outcome(
                outcome["query"],
                outcome["parameters"],
                outcome["prepared"],
                state=outcome["state"],
                result=outcome["result"],
                error=outcome["error"],
                origin="scenario",
                scenario_run=run,
                scenario_step=outcome["step"],
                started_at=outcome["started_at"],
                duration_ms=outcome["duration_ms"],
            )
            if outcome["state"] == "rolled_back":
                audit._write_internal(
                    {
                        "message": _(
                            "Step executed but was rolled back because the whole scenario is atomic "
                            "and a required step failed."
                        )
                    }
                )
            elif outcome["state"] == "success":
                self.env["queryone.demo.registry"]._attach_execution(run, outcome["step"], audit)

        self._finish_run(run, final_state)

    def _finish_run(self, run, state):
        now = fields.Datetime.now()
        created_count = self.env["queryone.demo.record"].sudo().search_count(
            [("scenario_run_id", "=", run.id), ("ownership_type", "=", "created"), ("reset_state", "=", "active")]
        )
        updated_count = self.env["queryone.demo.record"].sudo().search_count(
            [("scenario_run_id", "=", run.id), ("ownership_type", "=", "updated")]
        )
        started = fields.Datetime.to_datetime(run.started_at)
        finished = fields.Datetime.to_datetime(now)
        duration_ms = max(int((finished - started).total_seconds() * 1000), 0) if started and finished else 0
        run._write_internal(
            {
                "state": state,
                "finished_at": now,
                "duration_ms": duration_ms,
                "created_record_count": created_count,
                "updated_record_count": updated_count,
                "running_lock_key": False,
                "message": _("Scenario completed with state: %s") % state,
            }
        )

    def _apply_rerun_policy_before_start(self, scenario):
        prior_success = self.env["queryone.scenario.run"].sudo().search_count(
            [("scenario_id", "=", scenario.id), ("state", "in", ["success", "partial"])]
        )
        if not prior_success:
            return
        if scenario.rerun_policy == "block":
            raise UserError(_("This scenario already has a successful/partial run and its rerun policy is Block."))
        if scenario.rerun_policy == "recreate":
            self.env["queryone.demo.registry"]._reset_scenario(scenario)

    @staticmethod
    def _condition_matches(step, parameters):
        if step.condition_type == "none":
            return True
        current = parameters.get(step.condition_parameter_name)
        expected = step.condition_value_text
        if step.condition_type == "parameter_equals":
            return str(current) == str(expected)
        if step.condition_type == "parameter_not_equals":
            return str(current) != str(expected)
        return False

    def _mask_scenario_parameters(self, parameters):
        serializer = self.env["queryone.result.serializer"]
        masked = {}
        sensitive_markers = ("password", "secret", "token", "api_key", "private_key")
        for key, value in (parameters or {}).items():
            if any(marker in str(key).lower() for marker in sensitive_markers):
                masked[key] = "***MASKED***"
            else:
                masked[key] = serializer._serialize_value(value)
        return masked

    def _reset_scenario(self, scenario):
        result = self.env["queryone.demo.registry"]._reset_scenario(scenario)
        runs = self.env["queryone.scenario.run"].sudo().search(
            [("scenario_id", "=", scenario.id), ("state", "in", ["success", "partial"])]
        )
        for run in runs:
            active_owned = self.env["queryone.demo.record"].sudo().search_count(
                [("scenario_run_id", "=", run.id), ("ownership_type", "=", "created"), ("reset_state", "=", "active")]
            )
            if not active_owned:
                run._write_internal(
                    {
                        "state": "reset",
                        "reset_at": fields.Datetime.now(),
                        "reset_by": self.env.user.id,
                    }
                )
        return result
