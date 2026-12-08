import json
import time
import traceback

from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class QueryOneExecutionService(models.AbstractModel):
    """Coordinates validation, policy, execution, result persistence and audit."""

    _name = "queryone.execution.service"
    _description = "QueryOne Execution Service"

    def _run_query(
        self,
        query,
        parameters=None,
        *,
        preview=False,
        origin="manual",
        scenario_run=None,
        scenario_step=None,
    ):
        query.ensure_one()
        raw_parameters = dict(parameters or {})
        started_at = fields.Datetime.now()
        started_clock = time.monotonic()

        try:
            prepared = self._prepare(query, raw_parameters, preview=preview)
        except Exception as exc:  # hard gate: blocked attempts are still auditable
            audit = self._create_audit(
                query,
                raw_parameters,
                state="blocked",
                started_at=started_at,
                finished_at=fields.Datetime.now(),
                duration_ms=self._duration_ms(started_clock),
                error=exc,
                origin=origin,
                preview=preview,
                scenario_run=scenario_run,
                scenario_step=scenario_step,
            )
            query._set_last_execution(audit)
            return audit

        audit = self._create_audit(
            query,
            prepared["parameters"],
            state="running",
            started_at=started_at,
            origin=origin,
            preview=preview,
            scenario_run=scenario_run,
            scenario_step=scenario_step,
            environment=prepared["limits"]["environment"],
        )

        try:
            with self.env.cr.savepoint():
                result = self._execute_prepared(query, prepared, preview=preview)
                if (
                    scenario_run
                    and scenario_step
                    and scenario_step.rollback_strategy == "registry"
                    and result.get("provenance")
                ):
                    self.env["queryone.demo.registry"]._register_provenance(
                        result["provenance"], scenario_run, scenario_step, execution=audit
                    )
                result_record = self._persist_result(audit, result)
        except Exception as exc:
            audit._write_internal(
                {
                    "state": "failed",
                    "finished_at": fields.Datetime.now(),
                    "duration_ms": self._duration_ms(started_clock),
                    "error_type": exc.__class__.__name__,
                    "error_message": str(exc),
                    "technical_trace": traceback.format_exc(),
                    "message": _(
                        "Execution failed and its database changes were rolled back to the "
                        "QueryOne savepoint."
                    ),
                }
            )
            query._set_last_execution(audit)
            return audit

        audit._write_internal(
            {
                "state": "success",
                "finished_at": fields.Datetime.now(),
                "duration_ms": self._duration_ms(started_clock),
                "affected_rows": result.get("affected_rows", 0),
                "result_row_count": result.get("row_count", 0),
                "result_truncated": result.get("truncated", False),
                "message": result.get("message") or _("Execution completed successfully."),
                "result_id": result_record.id if result_record else False,
                "business_readiness": result.get("readiness", "unknown") if preview else "unknown",
            }
        )
        query._set_last_execution(audit)
        return audit

    def _prepare(self, query, raw_parameters, *, preview=False):
        validation = self.env["queryone.validator"]._validate_definition(query)
        if validation["risk_level"] == "critical":
            raise AccessError(_("Critical definitions are blocked from normal QueryOne runtime."))
        normalized = self._normalize_parameters(query, raw_parameters)
        policy = self.env["queryone.policy.service"]._check_execution(query, preview=preview)
        limits = {
            "max_rows": policy["max_rows"],
            "timeout_ms": policy["timeout_ms"],
            "lock_timeout_ms": policy["lock_timeout_ms"],
            "environment": policy["environment"],
            "require_confirmation": policy["require_confirmation"],
        }
        return {
            "validation": validation,
            "parameters": normalized,
            "limits": limits,
        }

    def _execute_prepared(self, query, prepared, *, preview=False):
        parameters = prepared["parameters"]
        limits = prepared["limits"]
        if query.execution_mode == "sql":
            return self.env["queryone.sql.executor"]._execute(query, parameters, limits, preview=preview)
        if query.execution_mode == "orm":
            return self.env["queryone.orm.executor"]._execute(query, parameters, limits, preview=preview)
        if query.execution_mode == "handler":
            return self.env["queryone.handler.registry"]._execute_handler(query, parameters, limits, preview=preview)
        raise ValidationError(_("Unsupported QueryOne execution mode."))

    def _record_atomic_outcome(
        self,
        query,
        parameters,
        prepared,
        *,
        state,
        result=None,
        error=None,
        origin="scenario",
        scenario_run=None,
        scenario_step=None,
        started_at=None,
        duration_ms=0,
        preview=False,
    ):
        audit = self._create_audit(
            query,
            parameters,
            state=state,
            started_at=started_at or fields.Datetime.now(),
            finished_at=fields.Datetime.now(),
            duration_ms=duration_ms,
            error=error,
            origin=origin,
            preview=preview,
            scenario_run=scenario_run,
            scenario_step=scenario_step,
            environment=prepared["limits"]["environment"] if prepared else None,
        )
        result_record = False
        if result:
            result_record = self._persist_result(audit, result)
            audit._write_internal(
                {
                    "affected_rows": result.get("affected_rows", 0),
                    "result_row_count": result.get("row_count", 0),
                    "result_truncated": result.get("truncated", False),
                    "message": result.get("message") or audit.message,
                    "result_id": result_record.id if result_record else False,
                    "business_readiness": result.get("readiness", "unknown") if preview else "unknown",
                }
            )
        query._set_last_execution(audit)
        return audit

    def _create_audit(
        self,
        query,
        parameters,
        *,
        state,
        started_at,
        finished_at=None,
        duration_ms=0,
        error=None,
        origin="manual",
        preview=False,
        scenario_run=None,
        scenario_step=None,
        environment=None,
    ):
        environment = environment or self.env["queryone.policy.service"]._environment()
        values = {
            "query_id": query.id,
            "query_name_snapshot": query.name,
            "query_code_snapshot": query.code,
            "query_version": query.version,
            "query_checksum": query.checksum,
            "scenario_id": scenario_run.scenario_id.id if scenario_run else False,
            "scenario_step_id": scenario_step.id if scenario_step else False,
            "scenario_run_id": scenario_run.id if scenario_run else False,
            "user_id": self.env.user.id,
            "company_id": self.env.company.id,
            "database_name": self.env.cr.dbname,
            "environment_type": environment,
            "execution_mode": query.execution_mode,
            "operation_type": query.operation_type,
            "risk_level": query.risk_level,
            "state": state,
            "is_preview": preview,
            "request_origin": origin,
            "started_at": started_at,
            "finished_at": finished_at,
            "duration_ms": duration_ms,
            "parameter_snapshot": self._mask_parameters(query, parameters),
            "query_snapshot": self._query_snapshot(query),
            "definition_snapshot": self._definition_snapshot(query),
        }
        if error:
            values.update(
                {
                    "error_type": error.__class__.__name__,
                    "error_message": str(error),
                    "technical_trace": traceback.format_exc() if state == "failed" else False,
                    "message": (
                        _("Execution was blocked by QueryOne safety controls.")
                        if state == "blocked"
                        else str(error)
                    ),
                }
            )
        return self.env["queryone.query.execution"]._create_internal(values)

    def _persist_result(self, audit, result):
        rows = result.get("rows") or []
        columns = result.get("columns") or []
        if not rows and not columns:
            return False
        serialized_rows = self.env["queryone.result.serializer"]._serialize_rows(rows)
        return self.env["queryone.query.result"]._create_internal(
            {
                "name": f"{audit.name} Result",
                "execution_id": audit.id,
                "column_metadata_json": columns,
                "preview_json": serialized_rows,
                "row_count": result.get("row_count", len(serialized_rows)),
                "truncated": result.get("truncated", False),
                "storage_mode": "preview",
            }
        )

    def _normalize_parameters(self, query, raw_parameters):
        normalized = {}
        for parameter in query.parameter_ids:
            if parameter.name in raw_parameters:
                raw = raw_parameters[parameter.name]
            elif parameter.default_value not in (False, None, ""):
                raw = parameter.default_value
            elif parameter.required:
                raise ValidationError(_("Required parameter '%s' was not provided.") % parameter.label)
            else:
                raw = None
            normalized[parameter.name] = self._coerce_parameter(parameter, raw)
        return normalized

    def _coerce_parameter(self, parameter, value):
        if value is None:
            return None
        data_type = parameter.data_type
        try:
            if data_type == "string":
                return str(value)
            if data_type == "integer":
                return int(value)
            if data_type == "float":
                return float(value)
            if data_type == "boolean":
                if isinstance(value, bool):
                    return value
                return str(value).strip().lower() in {"1", "true", "yes", "on"}
            if data_type == "date":
                return fields.Date.to_date(value)
            if data_type == "datetime":
                return fields.Datetime.to_datetime(value)
            if data_type == "many2one":
                record_id = int(value)
                if parameter.model_name not in self.env:
                    raise ValidationError(_("Parameter target model '%s' is unavailable.") % parameter.model_name)
                record = self.env[parameter.model_name].browse(record_id).exists()
                if not record:
                    raise ValidationError(_("Parameter '%s' references a missing record ID.") % parameter.label)
                return record_id
            if data_type == "json":
                return json.loads(value) if isinstance(value, str) else value
        except (TypeError, ValueError) as exc:
            raise ValidationError(
                _("Parameter '%(name)s' cannot be converted to %(type)s.")
                % {"name": parameter.label, "type": data_type}
            ) from exc
        return value

    @staticmethod
    def _duration_ms(started_clock):
        return max(int((time.monotonic() - started_clock) * 1000), 0)

    @staticmethod
    def _query_snapshot(query):
        if query.execution_mode == "sql":
            return query.sql_text or ""
        if query.execution_mode == "orm":
            return json.dumps(
                {
                    "model": query.orm_model,
                    "operation": query.operation_type,
                    "domain": query.domain_json,
                    "values": query.orm_values_json,
                },
                ensure_ascii=False,
                indent=2,
            )
        return f"registered_handler:{query.handler_code}"

    @staticmethod
    def _definition_snapshot(query):
        return {
            "execution_mode": query.execution_mode,
            "operation_type": query.operation_type,
            "risk_level": query.risk_level,
            "allow_production": bool(query.allow_production),
            "allow_full_table_write": bool(query.allow_full_table_write),
            "allow_sensitive_model": bool(query.allow_sensitive_model),
            "require_confirmation": bool(query.require_confirmation),
            "max_rows": query.max_rows,
            "timeout_ms": query.timeout_ms,
            "company_id": query.company_id.id or False,
            "parameters": [
                {
                    "sequence": parameter.sequence,
                    "name": parameter.name,
                    "label": parameter.label,
                    "data_type": parameter.data_type,
                    "required": bool(parameter.required),
                    "model_name": parameter.model_name or False,
                    "sensitive": bool(parameter.sensitive),
                }
                for parameter in query.parameter_ids.sorted(lambda item: (item.sequence, item.id))
            ],
        }

    def _mask_parameters(self, query, parameters):
        sensitive = set(query.parameter_ids.filtered("sensitive").mapped("name"))
        serializer = self.env["queryone.result.serializer"]
        return {
            key: ("***MASKED***" if key in sensitive else serializer._serialize_value(value))
            for key, value in (parameters or {}).items()
        }
