from odoo import _, models
from odoo.exceptions import AccessError, ValidationError


class QueryOneHandlerRegistry(models.AbstractModel):
    """Python-owned allowlist for application bridge handlers.

    Bridge addons extend ``_get_handlers``. Handler model/method names never come
    from editable database configuration, which prevents QueryOne from becoming
    an arbitrary method dispatcher.
    """

    _name = "queryone.handler.registry"
    _description = "QueryOne Registered Handler Registry"

    def _get_handlers(self):
        return {}

    def _get_handler(self, code):
        return self._get_handlers().get(code)

    def _is_reset_safe(self, code):
        """Return whether bridge code explicitly guarantees reset-safe semantics.

        A reset-safe handler may create records and may reuse existing records, but
        it must not mutate existing business data that QueryOne cannot restore.
        Runtime provenance is checked again, so this declaration is not trusted
        as the only safety layer.
        """
        definition = self._get_handler(code) or {}
        return bool(definition.get("reset_safe", False))

    def _execute_handler(self, query, parameters, limits, *, preview=False):
        definition = self._get_handler(query.handler_code)
        if not definition:
            raise ValidationError(_("Handler '%s' is not registered.") % query.handler_code)

        model_name = definition.get("model")
        method_name = definition.get("method")
        if not model_name or model_name not in self.env:
            raise ValidationError(_("Registered handler references an unavailable Odoo model."))
        if not method_name or not method_name.startswith("_queryone_handler_"):
            raise ValidationError(_("Registered handler methods must use the private '_queryone_handler_' prefix."))

        target = self.env[model_name]
        method = getattr(target, method_name, None)
        if not method or not callable(method):
            raise ValidationError(_("Registered QueryOne handler method is unavailable."))

        result = method(
            parameters=dict(parameters),
            preview=bool(preview),
            max_rows=int(limits["max_rows"]),
        )
        if not isinstance(result, dict):
            raise ValidationError(_("Registered handlers must return a result dictionary."))

        normalized = {
            "affected_rows": int(result.get("affected_rows", 0) or 0),
            "row_count": int(result.get("row_count", 0) or 0),
            "truncated": bool(result.get("truncated", False)),
            "columns": result.get("columns", []) or [],
            "rows": result.get("rows", []) or [],
            "message": result.get("message") or _("Registered handler completed."),
            "provenance": result.get("provenance", []) or [],
        }
        readiness = result.get("readiness", self._legacy_readiness(normalized["columns"], normalized["rows"], normalized["truncated"]) if preview else "unknown")
        if readiness not in ("ready", "blocked", "unknown"):
            raise ValidationError(_("Invalid handler readiness value."))
        normalized["readiness"] = readiness
        if not preview and readiness == "blocked":
            raise ValidationError(_("Handler reported blocked readiness."))
        if normalized["affected_rows"] > limits["max_rows"]:
            raise AccessError(
                _("Registered handler reported more affected rows than the active QueryOne policy allows.")
            )
        return normalized

    @staticmethod
    def _legacy_readiness(columns, rows, truncated=False):
        """Compatibility for explicit decision columns; never infer from Success."""
        if truncated or not isinstance(columns, list) or not isinstance(rows, list):
            return "unknown"
        names = [c.get("name") if isinstance(c, dict) else c for c in columns]
        if names.count("decision") != 1 or not rows:
            return "unknown"
        index = names.index("decision")
        if any(not isinstance(row, (list, tuple)) or len(row) <= index for row in rows):
            return "unknown"
        decisions = [row[index] for row in rows]
        if "BLOCKED" in decisions:
            return "blocked"
        if all(value == "READY" for value in decisions):
            return "ready"
        return "unknown"
