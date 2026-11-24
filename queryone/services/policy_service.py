from odoo import _, models
from odoo.exceptions import AccessError, UserError


class QueryOnePolicyService(models.AbstractModel):
    """Single server-side policy gate used by manual and scenario execution."""

    _name = "queryone.policy.service"
    _description = "QueryOne Policy Service"

    def _environment(self):
        value = self.env["ir.config_parameter"].sudo().get_param("queryone.environment", "production")
        if value not in {"development", "test", "demo", "staging", "production"}:
            return "production"
        return value

    def _get_policy(self, query):
        policy = self.env["queryone.execution.policy"].sudo().search(
            [
                ("active", "=", True),
                ("environment_type", "=", self._environment()),
                ("execution_mode", "=", query.execution_mode),
                ("operation_type", "=", query.operation_type),
            ],
            limit=1,
        )
        if not policy:
            raise AccessError(_("No QueryOne execution policy exists for this environment and operation."))
        return policy

    def _check_execution(self, query, *, preview=False):
        query.ensure_one()
        policy = self._get_policy(query)

        if query.state != "approved":
            raise AccessError(_("Only approved QueryOne definitions may be executed."))
        if not policy.enabled:
            raise AccessError(_("The applicable QueryOne execution policy is disabled."))
        if policy.required_group_xmlid and not self.env.user.has_group(policy.required_group_xmlid):
            raise AccessError(_("Your QueryOne role does not permit this operation."))
        if policy.require_approval and query.state != "approved":
            raise AccessError(_("The applicable execution policy requires approval."))

        environment = self._environment()
        is_write = query.operation_type in {"insert", "update", "delete", "create", "write", "unlink", "handler"}
        if environment == "production" and is_write and not query.allow_production:
            raise AccessError(
                _("This definition is not explicitly approved for Production execution.")
            )

        if not preview and query.execution_mode == "sql" and query.operation_type != "select":
            if not self._config_bool("queryone.allow_sql_write", default=False):
                raise AccessError(_("Raw SQL write is disabled by the global QueryOne safety switch."))
        if not preview and query.execution_mode == "orm" and query.operation_type == "unlink":
            if not self._config_bool("queryone.allow_orm_unlink", default=False):
                raise AccessError(_("ORM Delete is disabled by the global QueryOne safety switch."))

        max_rows = query.max_rows or policy.max_rows
        timeout_ms = query.timeout_ms or policy.timeout_ms
        if max_rows <= 0 or timeout_ms <= 0:
            raise UserError(_("QueryOne policy limits must be positive."))

        if preview:
            preview_limit = self._config_int("queryone.max_preview_rows", default=200, minimum=1)
            max_rows = min(max_rows, preview_limit)

        return {
            "policy": policy,
            "environment": environment,
            "max_rows": max_rows,
            "timeout_ms": timeout_ms,
            "lock_timeout_ms": policy.lock_timeout_ms,
            "require_confirmation": bool(policy.require_confirmation or query.require_confirmation),
        }

    def _blocked_orm_models(self):
        raw = self.env["ir.config_parameter"].sudo().get_param(
            "queryone.blocked_orm_models",
            "res.users,res.groups,ir.model.access,ir.rule,ir.config_parameter",
        )
        return {item.strip() for item in (raw or "").split(",") if item.strip()}

    def _scenario_reset_allowed(self):
        if self._environment() == "production":
            return False
        return self._config_bool("queryone.allow_scenario_reset", default=False)

    def _config_bool(self, key, default=False):
        raw = self.env["ir.config_parameter"].sudo().get_param(key)
        if raw is None:
            return default
        return str(raw).strip().lower() in {"1", "true", "yes", "on"}

    def _config_int(self, key, default, minimum=None):
        raw = self.env["ir.config_parameter"].sudo().get_param(key, str(default))
        try:
            value = int(raw)
        except (TypeError, ValueError):
            value = default
        if minimum is not None:
            value = max(value, minimum)
        return value
