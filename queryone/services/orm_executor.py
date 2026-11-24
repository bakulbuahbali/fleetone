import json

from odoo import _, models
from odoo.exceptions import AccessError, UserError, ValidationError


class QueryOneOrmExecutor(models.AbstractModel):
    """Business-data executor using normal Odoo ORM security and business logic."""

    _name = "queryone.orm.executor"
    _description = "QueryOne ORM Executor"

    def _execute(self, query, parameters, limits, *, preview=False):
        query.ensure_one()
        model = self.env[query.orm_model]
        values = self._resolve_template(self._load_json(query.orm_values_json or "{}"), parameters)
        domain = self._resolve_template(self._load_json(query.domain_json or "[]"), parameters)

        # Explicit checks make the safety boundary obvious even though normal ORM
        # CRUD would also enforce access rights later.
        if query.operation_type == "create":
            model.check_access("create")
            if preview:
                return {
                    "affected_rows": 0,
                    "row_count": 0,
                    "truncated": False,
                    "columns": [],
                    "rows": [],
                    "message": _("ORM Create preview validated access and values. No record was created."),
                    "provenance": [],
                }
            record = model.create(values)
            return {
                "affected_rows": len(record),
                "row_count": 0,
                "truncated": False,
                "columns": [],
                "rows": [],
                "message": _("Created %(count)s %(model)s record(s).")
                % {"count": len(record), "model": query.orm_model},
                "provenance": [
                    {
                        "model_name": query.orm_model,
                        "res_id": item.id,
                        "external_key": self._external_key_from_values(query, values, item),
                        "ownership_type": "created",
                    }
                    for item in record
                ],
            }

        if query.operation_type not in {"write", "unlink"}:
            raise ValidationError(_("Unsupported ORM operation."))

        model.check_access("write" if query.operation_type == "write" else "unlink")
        records = model.search(domain, limit=limits["max_rows"] + 1)
        if len(records) > limits["max_rows"]:
            raise UserError(
                _("ORM target contains more than %(limit)s records. Narrow the domain before execution.")
                % {"limit": limits["max_rows"]}
            )

        if preview:
            preview_rows = [{"id": item.id, "display_name": item.display_name} for item in records]
            return {
                "affected_rows": 0,
                "row_count": len(preview_rows),
                "truncated": False,
                "columns": [{"name": "id"}, {"name": "display_name"}],
                "rows": [[item["id"], item["display_name"]] for item in preview_rows],
                "message": _("ORM preview found %(count)s target record(s).") % {"count": len(records)},
                "provenance": [],
            }

        if query.operation_type == "write":
            count = len(records)
            records.write(values)
            return {
                "affected_rows": count,
                "row_count": 0,
                "truncated": False,
                "columns": [],
                "rows": [],
                "message": _("Updated %(count)s %(model)s record(s).") % {"count": count, "model": query.orm_model},
                "provenance": [
                    {
                        "model_name": query.orm_model,
                        "res_id": item.id,
                        "external_key": False,
                        "ownership_type": "updated",
                    }
                    for item in records
                ],
            }

        count = len(records)
        records.unlink()
        return {
            "affected_rows": count,
            "row_count": 0,
            "truncated": False,
            "columns": [],
            "rows": [],
            "message": _("Deleted %(count)s %(model)s record(s).") % {"count": count, "model": query.orm_model},
            "provenance": [],
        }

    @staticmethod
    def _load_json(raw_value):
        try:
            return json.loads(raw_value)
        except (TypeError, ValueError) as exc:
            raise ValidationError(_("Invalid ORM JSON: %s") % exc) from exc

    def _resolve_template(self, value, parameters):
        if isinstance(value, dict):
            if set(value) == {"$param"}:
                name = str(value["$param"])
                if name not in parameters:
                    raise ValidationError(_("Runtime parameter '%s' was not provided.") % name)
                return parameters[name]
            return {key: self._resolve_template(child, parameters) for key, child in value.items()}
        if isinstance(value, list):
            return [self._resolve_template(child, parameters) for child in value]
        return value

    @staticmethod
    def _external_key_from_values(query, values, record):
        # Core QueryOne does not guess business keys. Bridge handlers should return
        # explicit stable keys. For simple ORM Create we use an execution-local key
        # only when no application-specific key exists.
        return f"{query.code}:{record.id}"
